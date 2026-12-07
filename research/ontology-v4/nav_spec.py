# Спецификация меню (верх, низ) и блоков страниц по этапам, по глобальной онтологии V4 (маршрут «интент»). Язык вывода — английский (решение основателя 07.12.2026).
# Выход: Markdown (путь — аргумент 1), каталог данных data/site-nav/, HTML (путь — аргумент 2).
import sys, html, json, collections
sys.path.insert(0, "/home/user/max/research/ontology-v4")
from nav_calc import *
EN = json.load(open("/tmp/claude-0/-home-user-max/e19f5360-055f-58d1-90c9-77c90b587161/scratchpad/nav/src_en.json"))
OUTMD, OUTHTML = sys.argv[1], sys.argv[2]
pc = lambda x, d=1: f"{x*100:.{d}f} %"
LN = lambda l: EN["v4_leaves"][l]["name"]
FN = lambda f: EN["functions"][f]["name"]
SVN = lambda s: EN["services"][s]["name"]
TXN = lambda t: EN["tx"][t]["name"]
ST = EN["stages"]
def short(s, n=70):
    s = s.split(":")[0] if len(s) > n else s
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"

META = {
 "p1": dict(goal="Decide a direction and a route: interests, professions, how the level system works.", entry="Screening or test; profession list; 'what after this level'.", card="Profession card: content, salary, demand, entry path.", compare="Direction against direction: up to two directions with example professions and a next step.", gate="Free questionnaire (A2) leads to paid tests and reports (B).", trust="Source and date for salary and demand figures, per market (O*NET, ESCO, national labour data).", expert="Career-guidance expert; parent-and-teen session.", nxt="p2"),
 "p2": dict(goal="Build and narrow a shortlist of institutions and programmes.", entry="Search box by institution name (largest single intent), then filters: where, level, field, format.", card="Institution card, programme card, school card; list or map.", compare="Side by side for up to 5 options; ranking, statistics and reviews, each with a source.", gate="Save and subscribe (A3); catalogue limit and Club (G-3); payments to institutions stay outside the cart (G-5).", trust="Accreditation and licence status; ranking source and year; where reviews come from.", expert="Expert matching (service SV06).", nxt="p3"),
 "p3": dict(goal="Check status and eligibility before investing more effort.", entry="Requirements check against the profile: grades, scores, documents; pass mark; chances.", card="Requirement checklist per programme; pass-mark and score calculator.", compare="Own profile against the requirement, with the gaps shown.", gate="Hand-off 'Apply' (A6); a teen sends a request to the parent (A7).", trust="Official requirement source, intake year, date last checked.", expert="Admissions consultant.", nxt="p4"),
 "p4": dict(goal="Choose and book exams and prepare for them.", entry="Exam finder: structure, dates, registration, score scale; preparation plan.", card="Exam card: structure, dates, scale.", compare="Score conversion between scales; plan against exam date.", gate="Booking through the exam body or a partner; preparation sessions (B).", trust="Exam body as source, with date.", expert="Preparation tutor.", nxt="p5"),
 "p5": dict(goal="Submit applications and follow decisions.", entry="Deadline calendar; application starter; document checklist.", card="Application card with a status chain: draft, submitted, decision.", compare="Offers side by side.", gate="Application fee goes to the institution outside the cart (D1, G-5); paid packages in the cart (B).", trust="Deadline source; date the status was last checked.", expert="Application expert.", nxt="p6"),
 "p6": dict(goal="Confirm recognition of qualifications and fund the route.", entry="Recognition check; tuition and budget; scholarships and loans.", card="Scholarship card; recognition case; budget sheet.", compare="Total cost per option: tuition plus living.", gate="Financing applications; translation and certification through a partner (phase 2).", trust="Recognising authority as source; funding deadlines with date.", expert="Funding adviser.", nxt="p7"),
 "p7": dict(goal="Prepare the move: visa, right to work, housing, insurance.", entry="Visa step checklist; housing finder; insurance and health.", card="Visa checklist; housing card.", compare="Housing options side by side.", gate="Partner payments outside the cart (C); insurance.", trust="Government source and date for visa and work rules.", expert="Relocation support.", nxt="p8"),
 "p8": dict(goal="Study successfully: schedule, grades, materials, practice.", entry="Schedule; grading-scale explainer; subject materials; internship search.", card="Lesson or course card; study-material card.", compare="Grading systems converted.", gate="Paid sessions and packages managed after purchase (V36).", trust="Source of the grading rules.", expert="Tutor or mentor.", nxt="p9"),
 "p9": dict(goal="Transfer, pause, change course or complete.", entry="Rules lookup: attendance, transfer, leave, withdrawal.", card="Institution rule card.", compare="Transfer against pause against change.", gate="Operations on paid items: reschedule, pause, refund (class E).", trust="Institution's own regulation as source, with date.", expert="Student-support adviser.", nxt="p1"),
}
# --- расчёт по этапам
rows_stage = []
for s in STAGES:
    ls = [l for l in MACRO.index if STAGE[l] == s]
    top = sorted(ls, key=lambda l: -MACRO[l])[:3]
    fw = collections.Counter()
    for f, d in fstage.items():
        if fclass(f) != "shell" and s in d: fw[f] = d[s]
    tw = collections.Counter()
    for l in ls:
        for tcode in T.loc[l].tx.split(): tw[tcode] += MACRO[l]
    rows_stage.append(dict(s=s, top=top, funcs=[f for f, _ in fw.most_common(8)], tx=[t for t, _ in tw.most_common(3)], nf=len(fw)))
RS = {r["s"]: r for r in rows_stage}
# --- таблица функций
FT = []
for f in sorted(fstage, key=lambda f: -sum(fstage[f].values())):
    FT.append(dict(id=f, name=FN(f), service=F[f]["service"], status=F[f]["status"], cls=fclass(f), stages=sorted(fstage[f]), w=sum(fstage[f].values())))
CLS_NAME = {"shell": "Shell (same on every stage and role)", "cross": "Cross-cutting (7–9 stages; content changes)", "recurring": "Recurring (3–6 stages)", "stage": "Stage-specific (1–2 stages)"}
proposed = lambda f: ("Proposed" in EN["functions"][f]["name"]) or F[f]["status"].startswith("Предложено") or F[f]["status"] in ("Гипотеза", "Скоро", "Лист ожидания")
# --- меню: верх
TOPSVC = [s for s in svc_tab.index if s not in ("R0", "GST", "TEEN", "EXP") and svc_tab.loc[s, "macro"] >= 0.05 and svc_tab.loc[s, "markets_ge5"] >= 6]
MORESVC = [s for s in svc_tab.index if s not in TOPSVC and s not in ("R0", "GST", "TEEN", "EXP")]
# рынки: какие разделы пройдут порог 5 % на данном рынке
MKT = []
for c in MK:
    top_sv = [s for s in WS.index if s not in ("R0", "GST", "TEEN", "EXP") and WS.loc[s, c] >= 0.05]
    top_sv = sorted(top_sv, key=lambda s: -WS.loc[s, c])
    stm = SD[c].sort_values(ascending=False)
    MKT.append(dict(c=c, obs=OBS[c], sv=top_sv, st1=stm.index[0], st1v=stm.iloc[0], st2=stm.index[1], st2v=stm.iloc[1], l1=N[c].idxmax(), l1v=N[c].max()))
SMALL = [m["c"] for m in MKT if m["obs"] < 50000]
lines = []; P = lines.append
w43 = N.loc["W04.03"]
P("# Site menus and page blocks from the global ontology V4")
P("Specification of the top bar, the bottom bar, the footer and the elements inside page blocks at each of the nine journey stages. Each element is marked as shell (same everywhere), cross-cutting, recurring or stage-specific. Built 07.12.2026 on the global intent ontology V4 (route «intent», 14 markets, 70 leaves), the journey stages of `docs/26` and `docs/32`, and the site and account canon of `docs/34`. Language: English. Web and app share one structure (founder decision, 07.12.2026).")
P("Labels: **Fact** — read directly from files; **Inference** — calculation or reasoning; **Hypothesis** — not tested; **Gap** — data absent.")
P("## 1. Goal, scope, how to read")
P("Goal. Say what must sit in the top menu, the bottom menu and each block of each stage page, and which elements stay the same and which change. Success criterion: every element has a source (data, canon or a stated design inference), a stage footprint and a variability rule.")
P("Scope. Stream 2 (self-service funnel), global: all 14 markets with equal weight. Stream 1 (premium, personal sales) is out of scope. The test names are working names, not licensed test names.")
P("Method in one line. Stage demand = share of search intents in the stage's leaves, averaged with equal weight over 14 markets (so that Russia, with 64 % of all observations, does not set the menu). Menu candidates come from the service weights per market in `country_weights.json`. Elements inside blocks come from the leaf → value → function chain of the deep map.")
P("Assumptions made. (1) The nine stages are those of the journey map (`docs/cjm-ontology/journey.yaml`); the founder confirmed. (2) Web and app are the same structure; on a narrow screen the same items collapse, they are not redesigned. (3) «Bottom menu» has two layers here: the **bottom bar** (navigation, as in the canon of `docs/34`) and the **footer** (reference links under the content). Both are specified.")
P("## 2. What the demand data says (read before the menus)")
P("### 2.1 Stage demand")
P("| Stage | Macro share | Lowest market | Highest market | Markets at 10 % or more | Share without study materials (W13) |"); P("|---|---|---|---|---|---|")
for s in STAGES:
    r = stage_tab.loc[s]; P(f"| {ST[s]} | {pc(r['macro'])} | {pc(r['min'])} | {pc(r['max'])} ({r['argmax']}) | {int(r['markets_ge10'])} of 14 | {pc(r['macro_noW13'])} |")
P(f"**Fact.** Stage 2 holds {pc(stage_tab.loc['p2','macro'])} of in-scope search intent and is the largest stage in every market except {', '.join(c for c in MK if SD[c].idxmax() != 'p2')}. One leaf, W04.03 «{LN('W04.03')}», alone holds {pc(MACRO['W04.03'])} (range {pc(w43.min())} to {pc(w43.max())} across markets).")
P(f"**Inference.** Stages 3, 4, 5, 7 and 9 together hold {pc(stage_tab.loc[['p3','p4','p5','p7','p9'],'macro'].sum())} of search intent. That does not mean they matter little: people inside an application or a move rarely search the open web for it; they need reminders, checklists and status. So **search demand must size the entry points (top bar, search, sections), not the in-process blocks**. Sizing stage blocks by search share would starve exactly the stages where the platform keeps people.")
P(f"**Gap.** No behavioural data from the platform yet (clicks, completion, paid conversion). The central hypothesis (screening turns parent fears into a purchase of diagnostics) is **not validated**; every element that rests on it is marked as a bet below.")
P(f"**Caution.** Italy is {pc(stage_tab.loc['p8','max'])} stage 8 because of school-subject and language-learning queries (W13); without W13 stage 8 falls from {pc(stage_tab.loc['p8','macro'])} to {pc(stage_tab.loc['p8','macro_noW13'])}. Markets under 50 000 observations ({', '.join(SMALL)}) are noisy; their shares are shown but not used for thresholds alone.")
P("### 2.2 Markets differ in stage mix, so some elements must vary by market")
P("| Market | Observations | Largest stage | Second stage | Largest leaf | Sections passing the 5 % rule |"); P("|---|---|---|---|---|---|")
for m in sorted(MKT, key=lambda m: -m["obs"]):
    P(f"| {m['c']} | {m['obs']:,} | {ST[m['st1']].split('. ',1)[1]} ({pc(m['st1v'],0)}) | {ST[m['st2']].split('. ',1)[1]} ({pc(m['st2v'],0)}) | {m['l1']} {short(LN(m['l1']),50)} ({pc(m['l1v'],0)}) | {', '.join(SVN(s) for s in m['sv']) or '—'} |".replace(",", " ") if False else f"| {m['c']} | {m['obs']:,} | {ST[m['st1']].split('. ',1)[1]} ({pc(m['st1v'],0)}) | {ST[m['st2']].split('. ',1)[1]} ({pc(m['st2v'],0)}) | {m['l1']} {short(LN(m['l1']),50)} ({pc(m['l1v'],0)}) | {', '.join(SVN(s) for s in m['sv']) or '—'} |")
P("## 3. Top bar")
P("The top bar is the shell: it is present on every page, stage and role. Rule used for sections: a service gets a first-level slot when its global (equal-market) weight is at least 5 % **and** it reaches 5 % in at least 6 of 14 markets. These thresholds are an **inference** made for this specification; change them and the list changes (the full ranking is in 3.2).")
P("### 3.1 Elements")
nav_share = MACRO[["W04.03", "W05.07", "W04.10"]].sum()
TB = [
 ("TB01", "Logo and «← Home» to the root", "Shell", "Canon (`docs/34`: first panel item leads to root)", "Same on every page. Never changes."),
 ("TB02", "Global search: institution, programme, profession", "Shell", f"**Fact.** Name look-ups (W04.03, W05.07, W04.10) hold {pc(nav_share)} of in-scope intent; W04.03 is the single largest leaf.", "Same box everywhere; scope hint and suggestions change by stage and market (e.g. exams on stage 4)."),
 ("TB03", "First-level sections (see 3.2)", "Cross-cutting, varies by market", "**Fact + inference.** Service weights per market from `country_weights.json`; 5 % / 6-market rule.", f"Six sections on the global default: {', '.join(SVN(s) for s in TOPSVC)}. A market may show fewer or add one (table 2.2)."),
 ("TB04", "Market, language and currency switch", "Shell", "**Fact.** Stage mix differs by market (section 2.2); prices and rules are market-bound.", "Same control; its value drives every market-bound element (footer legal, sources, prices, sections)."),
 ("TB05", "Cart (paid MainExperts items only)", "Shell, role-dependent", "Canon (G-1, G-5 of `docs/34`): guest may add; payment requires sign-in; institution fees stay outside.", "Same icon. For a teen it reads «Wishes» and sends a request to the parent (G-2, A7)."),
 ("TB06", "Activity (cases, bookings, sessions, history)", "Shell, role-dependent", "Canon (root nav of `docs/34`).", "Same entry; content is the user's own and grows with the stage reached. Hidden for a guest with no activity."),
 ("TB07", "Avatar → profile: family, documents, tariff, points, payments", "Shell, role-dependent", "Canon: profile enters through the avatar in the header, not through the bottom bar.", "Same position; the menu behind it differs by role (parent, teen, expert)."),
 ("TB08", "Sign in / join (guest only)", "Role-dependent", "Canon (G-1): registration is forced only before payment.", "Replaces the avatar for a guest; disappears after sign-in."),
 ("TB09", "Journey tracker: nine stages, current one highlighted, next step", "Cross-cutting", "**Hypothesis.** Not in the canon of `docs/34`; drawn from the journey map (`docs/26`). Tests whether people use stage navigation beyond search.", "Same strip on every stage page; the highlighted stage and the next-step text change."),
]
P("| ID | Element | Variability class | Basis | What stays and what changes |"); P("|---|---|---|---|---|")
for r in TB: P("| " + " | ".join(r) + " |")
P("**Not in the top bar on purpose.** Notifications bell (no source in the canon; **gap**, decide separately), service-level tabs (they live in the bottom bar panel, section 4), tariffs (footer and profile).")
P("### 3.2 Section ranking (global default)")
P("| Service | Name | Weight (equal-market mean) | Lowest market | Highest market | Markets at 5 % or more | Placement |"); P("|---|---|---|---|---|---|---|")
for s, r in svc_tab.iterrows():
    if s in ("GST", "TEEN", "EXP"): continue
    pl = "Root (Home tiles, always present)" if s == "R0" else ("First-level section" if s in TOPSVC else "Home tile and contextual links only")
    nm = SVN(s)
    P(f"| {s} | {nm} | {pc(r['macro'])} | {pc(r['min'])} | {pc(r['max'])} | {int(r['markets_ge5'])} of 14 | {pl} |")
P(f"**Inference.** Services {', '.join(MORESVC)} fall below the rule. Exams (SV04) carries real intent ({pc(stage_tab.loc['p4','macro'])} of stage demand) but its service weight is not computed in the source (**gap**: `ws` in `country_weights.json` covers only {', '.join(svc_tab.index)}; the other services have no weight), so it is placed under Home tiles until measured. Cost of a wrong cut: a section hidden in a market where it matters (Sessions SV05 reaches {pc(svc_tab.loc['SV05','max'])} in its top market).")
noIT = WS.drop(columns=["IT"]).mean(axis=1)
P(f"**Inference.** The rank of Sessions (SV05; source name «Занятия», classes and lessons) leans on Italy: its mean is {pc(svc_tab.loc['SV05','macro'])} with Italy and {pc(noIT['SV05'])} without it ({pc(svc_tab.loc['SV05','max'])} in Italy, driven by study-material and language queries, W13). Keep it as a first-level section only if study materials stay in scope (risk 7).")
P("**Responsive rule (inference).** On a narrow screen the first-level sections move out of the bar into the Home tiles; the bar keeps logo, search, cart, activity and avatar. Same items, same order, no new ones.")
P("## 4. Bottom bar (navigation)")
P("Canon of `docs/34`, kept: the bottom bar has two states. At the root: **Home, Activity, Cart**. Inside a service: the **service panel**, which does not change while the user moves between its tabs. Rules (**Fact**, canon): a panel item never leads to another service; links between services live in screen content; Cart appears only in services with purchases; the heart (save) button exists only in «Find and compare»; the first item «← Home» returns to the root; profile is reached from the avatar, not from the bar.")
P("| Service | Panel items (static inside the service) | Class |"); P("|---|---|---|")
P("| Root | Home · Activity · Cart | Shell |")
for s in D["services"]:
    sid = s["id"]
    if sid in ("R0", "GST", "TEEN", "EXP") or not s.get("nav_items"): continue
    items = " · ".join(EN["services"][sid]["nav_items"])
    P(f"| {sid} {SVN(sid)} | ← Home · {items} | Static within service; differs between services |")
P("**Inference.** The panel is the strongest cross-stage element: it is identical on every screen of a service, so it carries orientation while the block content changes. Cost of breaking it (items added or reordered per screen): users lose the sense of where they are, and the app and web diverge.")
P("## 5. Footer (reference links)")
P("The footer is below the content, same on every page and stage. Columns, basis and what varies by market:")
FT_ROWS = [
 ("Method and sources", "How matching works; data sources with dates; how rankings are built; reviews policy", "**Inference + canon rule 5.** Every premium fact carries source, date and link; W04.07 (ranking) is {} of intent and W04.05 (reviews) {}.".format(pc(MACRO['W04.07']), pc(MACRO['W04.05'])), "List of sources is market-bound"),
 ("Trust and independence", "Independence statement: no ties to listed institutions; working test names; limits of AI advice", "**Inference.** Licence for the named personality tests is absent, so only working names appear; the AI-report trust is an open constraint.", "Same text; wording legal-reviewed per market"),
 ("Legal and data", "Privacy and minors' data, parental consent, terms, cookies, refund", "**Fact (canon `docs/05`):** minors' data and psychodiagnostic rules are a regulator risk path. **Gap:** per-market legal texts not yet drafted.", "Changes by market (law differs)"),
 ("Help and contact", "Help centre, contact, find an expert (W14.01 is only {} of intent: a support entry, not a section)".format(pc(MACRO['W14.01'])), "**Fact.** Consultant intent is small globally; **inference:** keep as footer link plus contextual help block.", "Hours and channels by market"),
 ("Plans and Club", "Plans (Start, Club, Family, Private), Club card, points", "Canon (`docs/34` tariffs).", "Price and currency by market (**gap:** non-UK prices not set)"),
 ("For partners", "List an institution, become an expert, partner programme", "Canon (partner network `docs/14`).", "Eligibility by market"),
 ("Market and language", "Market, language, currency; app download", "Duplicates TB04 by design (reachable from the bottom of any page).", "—"),
]
P("| Column | Links | Basis | Variability |"); P("|---|---|---|---|")
for r in FT_ROWS: P("| " + " | ".join(r) + " |")
P("## 6. Page blocks across the nine stages")
P("Every stage page is built from the same nine block types. The table says what is invariant, what varies and by what; section 6.2 fills each block for each stage.")
P("### 6.1 Block types")
BT = [
 ("B1 Stage header", "Stage name, one-line goal, journey tracker (TB09)", "Goal text and next-step link", "Stage"),
 ("B2 Task entry", "Placement at top of content; one primary input", "The input itself: screening, search, eligibility check, exam finder, application starter, budget, checklist, schedule, rules lookup", "Stage; market (default leaf and examples)"),
 ("B3 Results", "Card grid or list pattern, sort and filter bar, empty and loading states", "Card type: profession, institution, programme, requirement, exam, application, scholarship, visa step, lesson, rule", "Stage; object type"),
 ("B4 Detail and compare", "Compare tray and detail page pattern, source-and-date line", "What is compared and which fields", "Stage"),
 ("B5 Actions and gates", "Gate rules G-1 to G-5; one primary button per screen; payment never inside the institution flow", "Which action and which transaction class", "Stage; role (teen sends request A7); tariff"),
 ("B6 Save and next step", "Heart and shortlist (in Find and compare), reminders, «next stage» bar", "Next-stage text and what carries over", "Stage"),
 ("B7 Trust and source", "Source, date, status label on every fact", "Which authority is the source", "Stage; market"),
 ("B8 Help and expert", "Entry to expert matching and help, same position", "Which expert type", "Stage"),
 ("B9 Role variant", "Same screen for all roles", "Teen sees «Wish» instead of «Pay»; guest sees sign-in at the gate; expert sees own views", "Role"),
]
P("| Block | Invariant part (cross-cutting) | Variable part | Varies by |"); P("|---|---|---|---|")
for r in BT: P("| " + " | ".join(r) + " |")
P("### 6.2 Stage by stage")
for s in STAGES:
    m = META[s]; r = RS[s]; sr = stage_tab.loc[s]
    P(f"#### {ST[s]}")
    P(f"Demand: {pc(sr['macro'])} of in-scope intent (range {pc(sr['min'])} to {pc(sr['max'])}). Next stage: {ST[m['nxt']]}. Content in the blocks below is **inference** drawn from the stage's leaves and functions; the leaf and function lists are **fact** from the deep map.")
    P("| Block | Content at this stage | Class |"); P("|---|---|---|")
    P(f"| B1 Stage header | {m['goal']} | Pattern shared; text changes |")
    top = "; ".join(f"{l} {short(LN(l),55)} ({pc(MACRO[l])})" for l in r["top"])
    P(f"| B2 Task entry | {m['entry']} Entry intents by weight: {top}. | Stage-specific |")
    P(f"| B3 Results | {m['card']} | Pattern shared; card type changes |")
    P(f"| B4 Detail and compare | {m['compare']} | Pattern shared; fields change |")
    txs = "; ".join(f"{t} {TXN(t)}" for t in r["tx"])
    P(f"| B5 Actions and gates | {m['gate']} Transactions most tied to this stage's leaves: {txs}. | Gate rules shared; actions change |")
    P(f"| B6 Save and next step | Reminders and handover to {ST[m['nxt']].split('. ',1)[1]}. | Shared |")
    P(f"| B7 Trust and source | {m['trust']} | Pattern shared; source changes |")
    P(f"| B8 Help and expert | {m['expert']} | Shared position; expert type changes |")
    fl = "; ".join(f"{f} {short(FN(f),48)}" + (" (proposed)" if proposed(f) else "") for f in r["funcs"])
    P(f"| Account functions reached | {fl or '—'}. {r['nf']} non-shell functions reach this stage in total. | See 7 |")
P("## 7. Elements by variability class")
P("Account functions (`docs/site-lk/ontology.json`) are placed by how many of the nine stages the leaf → value → function chain reaches. **Fact:** counts. **Inference:** the class thresholds (7–9 stages cross-cutting, 3–6 recurring, 1–2 stage-specific); shell is set by the function's group and service in the canon.")
cnt = collections.Counter(x["cls"] for x in FT)
P("| Class | Functions reached | Meaning for the page |"); P("|---|---|---|")
for k in ["shell", "cross", "recurring", "stage"]: P(f"| {CLS_NAME[k]} | {cnt[k]} | " + {"shell": "Lives in the top bar, bottom bar, profile or role views.", "cross": "Same component on most stage pages; text, data and source change.", "recurring": "Appears on some stages; build once, mount where needed.", "stage": "Built for a single moment of the journey."}[k] + " |")
P(f"Functions in the catalogue: {len(F)}. Reached through leaves: {len(fstage)}. Not reached: {len(F)-len(fstage)}; **inference:** these belong to the expert account, the guest and teen views, the Club and the root, which are role and shell concerns rather than stage content.")
P("| Function | Name | Service | Status in canon | Class | Stages reached |"); P("|---|---|---|---|---|---|")
for x in FT:
    stn = " ".join(s[1] for s in x["stages"])
    P(f"| {x['id']} | {short(x['name'],80)} | {x['service']} | {'Working' if x['status'].startswith('Работает') else 'Proposed or not live'} | {x['cls']} | {stn} |")
P("## 8. Cross-stage rules the blocks must obey")
P("- One primary action per screen; a payment to an institution or partner never shares the cart with MainExperts items (G-5).")
P("- Registration is forced only before payment (G-1); the cart survives sign-in.")
P("- A teen cannot pay or apply; the same button becomes a request to the parent (G-2, A7).")
P("- Twenty programmes are free; the rest need the Club (G-3). Subscription is its own screen, not a cart line (G-4).")
P("- Every fact on a page carries source, date and a link (project data rule). Sources are market-bound: O*NET and ESCO for professions, hh.ru for the Russian labour market; MENA sources are fragmented and paywalled (**gap**).")
P("## 9. Risks, weak points, what to verify")
P("1. **Search intent is not site behaviour.** All weights are what people type into search engines, not what visitors of this platform do. Cost of error: a menu built for searchers, not users. Verify with the first analytics from the funnel.")
P(f"2. **Stage 2 dominates the data.** Equal-market averaging helps but does not remove it; the top bar will look search-led. This is intended; the in-process stages are sized by design, not by demand (section 2.1).")
P(f"3. **Noisy markets.** {', '.join(SMALL)} have under 50 000 observations; their stage mix and section eligibility are indicative only.")
P("4. **Leaf → value → function links are the author's markup**, not independently verified. The element footprints in section 7 stand on them. Verify with a blind expert sample (as proposed for the deep map).")
P("5. **Block contents in 6.2 are design inference.** Leaves and functions are facts; the card types, trust sources and gates are proposals that need product and legal review.")
P("6. **Thresholds are mine** (5 % and 6 markets; stage-spread classes). A different cut changes the section list; the ranking table lets the founder move it.")
P("7. **Study materials (W13)** skew Italy and stage 8; whether they belong in the product scope is a founder decision (recommendation: keep them outside the first-level menu until scope is decided).")
P("8. **Exams (SV04) and several services have no computed weight**; a measurement gap, not evidence of low demand.")
P("9. **Footer legal and prices by market are not drafted** (gap); the structure is ready, the content needs the lawyer and a price table.")
P("## 10. Sources and files")
P("- Data: `data/ontology-v4/leaf_by_country_share.csv`, `country_weights.json`, `leaf_value_links.json`, `leaf_value_cabinet_tx.csv`, `ontology_v4_schema.json`; canon `docs/site-lk/ontology.json`, `docs/34-karta-sajt-lk.md`; journey `docs/cjm-ontology/journey.yaml`, `docs/26`, `docs/32`; deep map `docs/38` §13.4 and `docs/39`.")
P("- Output data: `data/site-nav/stage_demand.csv`, `service_ranking.csv`, `market_variants.csv`, `function_classes.csv`. Code: `research/ontology-v4/nav_common.py`, `nav_calc.py`, `nav_spec.py`.")
out = []; prev = False
for ln in lines:
    tab = ln.startswith("|"); out.append(ln if (tab and prev) else ("\n" + ln if out else ln)); prev = tab
open(OUTMD, "w").write("\n".join(out) + "\n")
# --- данные
import os; os.makedirs("/home/user/max/data/site-nav", exist_ok=True)
st = stage_tab.copy(); st.insert(0, "stage", [ST.get(s, "Cross-stage help (W14)") for s in st.index]); st.to_csv("/home/user/max/data/site-nav/stage_demand.csv", index_label="stage_id", float_format="%.5f")
sv = svc_tab.copy(); sv.insert(0, "name", [SVN(s) if s in EN["services"] else s for s in sv.index]); sv["placement"] = ["root" if s == "R0" else "first-level" if s in TOPSVC else "home tiles" for s in sv.index]; sv.to_csv("/home/user/max/data/site-nav/service_ranking.csv", index_label="service", float_format="%.5f")
pd.DataFrame([dict(market=m["c"], observations=m["obs"], stage1=m["st1"], stage1_share=round(m["st1v"], 4), stage2=m["st2"], stage2_share=round(m["st2v"], 4), top_leaf=m["l1"], top_leaf_share=round(m["l1v"], 4), sections=" ".join(m["sv"])) for m in MKT]).to_csv("/home/user/max/data/site-nav/market_variants.csv", index=False)
pd.DataFrame([dict(function=x["id"], name=x["name"], service=x["service"], status=x["status"], cls=x["cls"], stages=" ".join(x["stages"]), weight=round(x["w"], 5)) for x in FT]).to_csv("/home/user/max/data/site-nav/function_classes.csv", index=False)
json.dump(dict(TB=TB, TOPSVC=TOPSVC, META=META, RS={k: dict(top=v["top"], funcs=v["funcs"], tx=v["tx"]) for k, v in RS.items()}, FT_ROWS=FT_ROWS, BT=BT), open("/tmp/claude-0/-home-user-max/e19f5360-055f-58d1-90c9-77c90b587161/scratchpad/nav/spec.json", "w"), ensure_ascii=False)
print("md", len(lines), "TOPSVC", TOPSVC, "classes", dict(cnt))
