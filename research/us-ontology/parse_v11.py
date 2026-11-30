"""Разбор дерева вопросов v1.1 (PDF -> JSON). Использует pdftotext.
Вход: путь к PDF. Выход: JSON со списком ветвей, групп, листьев и примечаний."""
import json, re, subprocess, sys

pdf, out = sys.argv[1], sys.argv[2]
t = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout
a = t.index("US01 · Профессия")
b = t.index("4.1. Сущности")
lines = [l.strip() for l in t[a:b].splitlines()]
lines = [l for l in lines if l and not l.startswith("MainExperts /") and not re.fullmatch(r"\d{1,2}", l)]

branches, cur, grp, leaf = [], None, None, None

def finish_leaf():
    global leaf
    if not leaf:
        return
    txt = " ".join(leaf["raw"])
    m = re.search(r"\s(Примеры?)\s(.+)$", txt)
    body, ex = (txt[:m.start()], m.group(2)) if m else (txt, "")
    ex = ex.rstrip(".")
    parts = re.split(r"(?<=[.?!])\s+", body, maxsplit=1)
    leaf.update(title=parts[0].rstrip("."), spec=parts[1] if len(parts) > 1 else "",
                examples=[e.strip() for e in ex.split(", ") if e.strip()])
    del leaf["raw"]
    cur["leaves"].append(leaf)
    leaf = None

def leaf_done(raw):
    return bool(re.search(r"Пример[ы]?\s.+\.$", " ".join(raw)))

i = 0
while i < len(lines):
    l = lines[i]
    m = re.match(r"^(US\d{2}) · (.+)$", l)
    if m and (i + 1 < len(lines)):
        finish_leaf()
        cur = dict(code=m.group(1), title=m.group(2), intro=[], groups=[], leaves=[], notes=[])
        branches.append(cur); grp = None; i += 1; continue
    m = re.match(r"^• (US\d{2}\.\d{2}) (.+)$", l)
    if m:
        finish_leaf()
        leaf = dict(code=m.group(1), group=grp, raw=[m.group(2)])
        if leaf_done(leaf["raw"]):
            pass
        i += 1; continue
    if leaf and not leaf_done(leaf["raw"]):
        leaf["raw"].append(l); i += 1; continue
    finish_leaf()
    nxt = lines[i + 1] if i + 1 < len(lines) else ""
    if len(l) < 90 and not l.endswith(".") and (nxt.startswith("• US") or nxt):
        # группа: короткая строка без точки, за которой идёт пункт (возможно, после переноса)
        j = i + 1
        if nxt.startswith("• US"):
            grp = l
            cur["groups"].append(l); i += 1; continue
    # абзац: вводный или о границах
    para = [l]; i += 1
    while i < len(lines) and not lines[i].startswith("• US") and not re.match(r"^US\d{2} · ", lines[i]):
        nx = lines[i + 1] if i + 1 < len(lines) else ""
        if len(lines[i]) < 90 and not lines[i].endswith(".") and nx.startswith("• US"):
            break
        para.append(lines[i]); i += 1
    (cur["notes"] if cur["leaves"] else cur["intro"]).append(" ".join(para))
finish_leaf()
# в блоке групп: уникальный порядок
for br in branches:
    seen = []
    for g in br["groups"]:
        if g not in seen:
            seen.append(g)
    br["groups"] = seen
json.dump(branches, open(out, "w"), ensure_ascii=False, indent=1)
print(len(branches), "ветвей", sum(len(b["leaves"]) for b in branches), "листьев",
      sum(len(l["examples"]) for b in branches for l in b["leaves"]), "примеров",
      sum(len(b["groups"]) for b in branches), "групп")
