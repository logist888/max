"""Автоматическое чтение публичных посадочных и снимки первого экрана.

Вход: рабочий каталог точки (data/reader-queue.json, data/top_urls_pending.csv, review_labels.csv).
Выход: data/web_audit.json, auto_shots.csv, europe/supplement/commercial/extra.json, highlights.json,
shots/*.jpg.

Это автоматическое чтение первого экрана без регистрации, отправки форм и оплаты. Многошаговые
сценарии в нём не проходятся. Строки маршрутов помечены verification=automated_first_screen.
"""
import argparse
import asyncio
import csv
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from playwright.async_api import async_playwright

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("workspace", type=Path)
p.add_argument("--prefix", required=True, help="Префикс идентификаторов маршрутов, например P15")
p.add_argument("--concurrency", type=int, default=5)
p.add_argument("--timeout", type=int, default=25000)
p.add_argument("--max-routes", type=int, default=140)
a = p.parse_args()
W = a.workspace.resolve()
D = W / "data"
SHOTS = W / "shots"
SHOTS.mkdir(exist_ok=True)
CHROMIUM = "/opt/pw-browsers/chromium"

PRICE = re.compile(r"(?:[£$€₽¥]\s?\d[\d\s.,]{0,9}\d|\d[\d\s.,]{0,9}\d\s?(?:₽|руб\w*|€|EUR|GBP|USD|AED|CAD|AUD|CHF|元|RMB))", re.I)
BUY = re.compile(r"\b(?:buy|add to cart|checkout|purchase|order now|subscribe|pay now|get (?:the )?report|купить|оплатить|заказать|в корзину|acheter|commander|kaufen|comprar|acquista|购买|購買)\b", re.I)
APPLY = re.compile(r"\b(?:apply(?: now| online)?|start (?:your )?application|submit (?:an )?application|fafsa|postuler|demande|solicitar|bewerben|antrag|candidarsi|domanda|подать заявк\w*|申请|申請)\b", re.I)
LEAD = re.compile(r"\b(?:contact us|get in touch|book (?:a )?(?:call|consultation|appointment)|enquir\w+|request (?:a )?(?:call|quote|callback)|talk to|свяжитесь|записаться|оставить заявк\w*|получить консультацию|contactez|kontakt|contáct\w+|contatt\w+)\b", re.I)
LOGIN = re.compile(r"\b(?:log ?in|sign ?in|sign up|register|create (?:an )?account|войти|регистрац\w+|se connecter|anmelden|iniciar sesión|accedi)\b", re.I)
TOOL = re.compile(r"\b(?:calculator|search|finder|quiz|tool|check eligibility|калькулятор|поиск|подбор|simulat\w+|comparat\w+)\b", re.I)
WALL = re.compile(r"access denied|forbidden|captcha|verify you are human|just a moment|unusual traffic|доступ ограничен", re.I)

EXTRACT = """() => {
  const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const text = document.body ? document.body.innerText : '';
  const ctas = [...document.querySelectorAll('a,button,[role=button],input[type=submit]')]
    .filter(vis).map(e => (e.innerText || e.value || e.getAttribute('aria-label') || '').trim().replace(/\\s+/g, ' '))
    .filter(t => t.length >= 3 && t.length <= 60);
  const meta = document.querySelector('meta[name=description],meta[property="og:description"]');
  const h1 = document.querySelector('h1');
  return {text: text.slice(0, 60000), ctas: [...new Set(ctas)].slice(0, 80),
          h1: h1 ? h1.innerText.trim().replace(/\\s+/g, ' ') : '',
          description: meta ? (meta.content || '').trim() : '',
          forms: document.querySelectorAll('form').length,
          inputs: document.querySelectorAll('input:not([type=hidden]),select,textarea').length,
          lang: document.documentElement.lang || ''};
}"""


async def visit(browser, url, shot_path):
    result = {"url": url, "current_url": "", "title": "", "lines": 0, "status": "reader_failed", "error": ""}
    ctx = await browser.new_context(viewport={"width": 1366, "height": 900}, locale="en-US",
                                    user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36")
    page = await ctx.new_page()
    try:
        response = await page.goto(url, timeout=a.timeout, wait_until="domcontentloaded")
        await page.wait_for_timeout(1800)
        for label in ("Accept all", "Accept All", "I agree", "Accept", "Принять", "Согласен", "Tout accepter", "Alle akzeptieren", "Aceptar todo", "Accetta tutto"):
            try:
                await page.get_by_role("button", name=label, exact=False).first.click(timeout=600)
                await page.wait_for_timeout(500)
                break
            except Exception:
                pass
        data = await page.evaluate(EXTRACT)
        result["current_url"] = page.url
        result["title"] = (await page.title()).strip()
        result["http"] = response.status if response else None
        lines = [x for x in data["text"].splitlines() if x.strip()]
        result["lines"] = len(lines)
        result["data"] = data
        blocked = bool(WALL.search(result["title"] + " " + data["text"][:1500])) or (response and response.status >= 400)
        result["status"] = "access_limited" if blocked else ("reader_ok" if lines else "reader_empty")
        if shot_path is not None:
            await page.screenshot(path=str(shot_path), type="jpeg", quality=72)
            result["shot"] = str(shot_path.relative_to(W))
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {str(exc).splitlines()[0][:200]}"
    finally:
        await ctx.close()
    return result


def host_of(url):
    try:
        return (urlsplit(url).hostname or "").lower().removeprefix("www.")
    except ValueError:
        return ""


async def main():
    queue = json.loads((D / "reader-queue.json").read_text(encoding="utf-8"))
    ranked = {}
    with (D / "top_urls_pending.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ranked.setdefault(r["target_url"], int(r["candidates"]))
    first_per_host = {}
    for url in sorted(queue, key=lambda u: -ranked.get(u, 0)):
        first_per_host.setdefault(host_of(url), url)
    shoot = set(sorted(first_per_host.values(), key=lambda u: -ranked.get(u, 0))[: a.max_routes])
    sem = asyncio.Semaphore(a.concurrency)
    results = {}
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=CHROMIUM, args=["--no-sandbox", "--disable-http2"])

        async def job(i, url):
            async with sem:
                path = SHOTS / f"{a.prefix.lower()}-{i:03d}.jpg" if url in shoot else None
                results[url] = await visit(browser, url, path)
                if len(results) % 25 == 0:
                    print(f"{len(results)}/{len(queue)}", flush=True)

        await asyncio.gather(*(job(i, u) for i, u in enumerate(queue)))
        await browser.close()

    audit = []
    for url in queue:
        r = results[url]
        audit.append({"url": url, "current_url": r["current_url"], "title": r["title"], "lines": r["lines"],
                      "status": r["status"], "error": r["error"]})
    (D / "web_audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=1), encoding="utf-8")

    labels = {}
    with (W / "review_labels.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            labels[r["query_id"]] = r
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    routes, shots_rows = [], []
    for n, url in enumerate(sorted(shoot, key=lambda u: -ranked.get(u, 0)), 1):
        r = results[url]
        host = host_of(r["current_url"] or url) or host_of(url)
        rid = f"{a.prefix}-AUTO-{n:03d}"
        d = r.get("data") or {}
        text = d.get("text", "")
        ctas = d.get("ctas", [])
        prices = list(dict.fromkeys(m.strip() for m in PRICE.findall(text)))[:6]
        buy = [c for c in ctas if BUY.search(c)]
        apply_ = [c for c in ctas if APPLY.search(c)]
        lead = [c for c in ctas if LEAD.search(c)]
        login = [c for c in ctas if LOGIN.search(c)]
        tool = [c for c in ctas if TOOL.search(c)]
        official = bool(re.search(r"\.(?:gov|gouv|edu)(?:\.|/|$)|\.gc\.ca|\.ac\.|daad\.de|campusfrance|universitaly", host))
        if r["status"] in ("access_limited", "reader_failed", "reader_empty"):
            ptype, verification, cta = "not_verified", "reader_unreachable", ""
        elif buy and prices:
            ptype, verification, cta = "priced_listed", "automated_first_screen", buy[0]
        elif buy:
            ptype, verification, cta = "purchase_path", "automated_first_screen", buy[0]
        elif apply_:
            ptype, verification, cta = ("official_application" if official else "partner_lead"), "automated_first_screen", apply_[0]
        elif lead:
            ptype, verification, cta = "public_lead", "automated_first_screen", lead[0]
        elif tool:
            ptype, verification, cta = "free_result_observed" if official else "public_answer", "automated_first_screen", tool[0]
        else:
            ptype, verification, cta = "public_answer", "automated_first_screen", (ctas[0] if ctas else "")
        free = (d.get("h1") or r["title"] or "")[:160]
        limits = ("Только первый экран; регистрация, формы и оплата не проходились. "
                  + ("Видны элементы входа или регистрации: " + "; ".join(login[:3]) + ". " if login else "")
                  + (f"Форм на экране: {d.get('forms')}. " if d.get("forms") else "")
                  + (r["error"] if r["error"] else ""))
        routes.append({
            "id": rid, "project": host, "host": host, "market": "", "entry": url, "next_url": r["current_url"],
            "cta": cta, "cta_ru": "", "free": free if verification != "reader_unreachable" else "",
            "paid": ("; ".join(buy[:2]) if buy else ""), "price": "; ".join(prices) if (buy and prices) else "",
            "payment_type": ptype, "verification": verification, "limits": limits.strip(), "recipient": "",
            "sources": [url], "clusters": [],
            "steps": [{"url": r["current_url"] or url, "element": "Первый экран",
                       "cta": cta, "outcome": (d.get("description") or free)[:240], "status": verification}],
        })
        if r.get("shot"):
            shots_rows.append({"route_id": rid, "path": r["shot"], "url": r["current_url"] or url,
                               "captured_at": now, "language": d.get("lang", ""), "device": "Chromium 1366×900",
                               "proof": "Первый экран публичной страницы без входа и отправки данных"})
    (W / "extra.json").write_text(json.dumps(routes, ensure_ascii=False, indent=1), encoding="utf-8")
    for name in ("europe", "supplement", "commercial"):
        (W / f"{name}.json").write_text("[]", encoding="utf-8")
    with (W / "auto_shots.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["route_id", "path", "url", "captured_at", "language", "device", "proof"])
        w.writeheader()
        w.writerows(shots_rows)
    best = [r for r in routes if r["verification"] != "reader_unreachable" and r["payment_type"] in ("priced_listed", "official_application", "free_result_observed") and not re.search(r"unsupported|javascript|access denied|error|not found", r["free"], re.I)][:3]
    (W / "highlights.json").write_text(json.dumps([
        {"route": r["id"], "title": r["free"][:80] or r["project"], "provider": r["project"],
         "body": f"Первый экран: {r['cta'] or 'без явного CTA'}. {r['limits'][:140]}"} for r in best], ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print(Counter(r["status"] for r in results.values()), Counter(r["payment_type"] for r in routes))


asyncio.run(main())
