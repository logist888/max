"""Шаг 3. Сборка единой английской семантики: перевод + флаги качества + интент-ключ (точный и по смыслу) + тематика.
Вход: work/phrases.parquet, work/tr/shard_*.tsv, work/overrides.tsv (lang,t,en), work/cluster_map.parquet (exact_key -> group_key; опц.).
Выход: out/semantics_en_full.parquet (строка = страна источника x фраза x поисковик x метрика), out/intents.parquet, out/regions_summary.csv,
       work/exact_intents.parquet (вход для cluster.py)."""
import re, sys, glob
from pathlib import Path
import duckdb
sys.path.insert(0, ".")
from protect import translit

OUT = Path("out"); OUT.mkdir(exist_ok=True)
c = duckdb.connect()
trs = sorted(glob.glob("work/tr/shard_*.tsv"))
print("shards", len(trs), flush=True)
c.execute("create table tr(lang varchar, t varchar, en varchar, model varchar)")
c.execute("insert into tr select * from read_csv($f, delim='\t', header=false, quote='', escape='', columns={'lang':'varchar','t':'varchar','en':'varchar','model':'varchar'}, auto_detect=false, strict_mode=false, null_padding=true)", {"f": trs})
fx = sorted(glob.glob("work/tr_fix/fix*.tsv"))
if fx:
    c.execute("insert into tr select * from read_csv($f, delim='\t', header=false, quote='', escape='', columns={'lang':'varchar','t':'varchar','en':'varchar','model':'varchar'}, auto_detect=false, strict_mode=false, null_padding=true)", {"f": fx})
print("glossary re-translations", len(fx), flush=True)
c.execute("create table tru as select lang,t,arg_max(en, (case model when 'names' then 2 when 'glossary' then 1 else 0 end)) en, arg_max(model, (case model when 'names' then 2 when 'glossary' then 1 else 0 end)) model from tr group by 1,2")

# ---- флаги качества перевода ----
INTERJ = {"mm-hmm", "yeah", "hey", "i'm sorry", "what", "no", "yes", "oh", "ugh", "wow", "huh", "okay", "i don't know", "i'm sorry. i don't know what to do", "yes, sir", "come on",
          "i'm gonna take a moment", "i don't know what to do", "shh", "mm-hm", "yeah, yeah", "huh-uh", "hmm", "i am", "i'm lying", "it's just a moment", "a moment", "instantly", "thank you", "stop", "nice"}
def suspect(lang, t, en):
    if en is None or en.strip() == "": return "empty"
    e = en.strip().lower().rstrip(".!?: ")
    st = t.split()
    if len(st) <= 2 and (e in INTERJ or e.startswith("i'm gonna") or e.startswith("(signed)") or e.startswith("♪") or e.startswith("- ") or e.startswith("::")): return "interjection"
    if len(st) <= 2 and en.strip().endswith((".", "!", "?")) and not t.strip().endswith((".", "!", "?")) and len(e.split()) <= 4 and lang == "ru" and len(t) <= 8: return "sentence_from_token"
    if re.search(r"\b(fuck\w*|shit\w*|bitch\w*|punk|asshole|dick)\b", e) and not re.search(r"fuck|shit|bitch", t.lower()): return "profanity"
    if len(t) <= 8 and len(en) > 4 * max(len(t), 3) + 6: return "length_ratio"
    return ""
rows = c.execute("select lang,t,en,model from tru").fetchall()
fix = []
for lang, t, en, model in rows:
    s = suspect(lang, t, en)
    if s: fix.append((lang, t, translit(t) if lang == "ru" else en, "transliterated" if lang == "ru" else "suspect_" + s, s))
print("suspect translations", len(fix), flush=True)
c.execute("create table fixes(lang varchar, t varchar, en varchar, status varchar, reason varchar)")
c.executemany("insert into fixes values (?,?,?,?,?)", fix)
ov = Path("work/overrides.tsv")
if ov.exists():
    c.execute("create table ov as select * from read_csv('work/overrides.tsv', delim='\t', header=true, quote='', escape='', all_varchar=true)")
else:
    c.execute("create table ov(lang varchar, t varchar, en varchar)")
c.execute("""create table p as select region, t phrase_original,
  case when lang='ru' and not regexp_matches(t,'[Ѐ-ӿ]') then 'en' else lang end lang, lang_basis,
  engine, metric volume_metric, vol volume, files, obs, market search_market, kd, cpc from read_parquet('work/phrases.parquet')""")
c.execute("""create table f as select p.*,
  case when p.lang in ('en','und') then p.phrase_original when ov.en is not null then ov.en when fixes.en is not null then fixes.en else tru.en end phrase_en0,
  case when p.lang='en' then 'original_english' when p.lang='und' then 'no_text_to_translate' when ov.en is not null then 'manual'
       when fixes.status is not null then fixes.status when tru.en is not null and tru.en<>'' then 'machine' else 'pending' end translation_status,
  case when ov.en is not null then 'manual' else tru.model end translation_model
  from p left join tru on tru.lang=p.lang and tru.t=p.phrase_original
         left join fixes on fixes.lang=p.lang and fixes.t=p.phrase_original
         left join ov on ov.lang=p.lang and ov.t=p.phrase_original""")
c.execute("alter table f add column phrase_en varchar")
c.execute("update f set phrase_en = nullif(trim(regexp_replace(lower(phrase_en0), '[.!?]+$', '')), '')")
c.execute("update f set translation_status='suspect_placeholder' where regexp_matches(phrase_en,'zorblax|quemlip|vandrux|blorvek|kintrop|glemfar|draxnol|fumprek|jandrel|wexlurp|zqa')")
c.execute("update f set phrase_en = phrase_original where phrase_en is null")
print(c.execute("select translation_status,count(*),round(sum(volume)) from f group by 1").fetchall(), flush=True)

# ---- интент-ключ ----
STOP = set("the a an of in for to and at on is are was be what how do does can i my me you your with by from about it this that or as into".split())
def lem(w):
    if len(w) > 4 and w.endswith("ies"): return w[:-3] + "y"
    if len(w) > 4 and w.endswith("es") and w[-3] in "sxz": return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss") and not w.endswith("us"): return w[:-1]
    return w
SYN = {"univ": "university", "uni": "university", "th": "", "st": "", "nd": "", "rd": ""}
def key(e):
    s = re.sub(r"[^\w\s]", " ", e.lower().replace("’", "'"))
    s = re.sub(r"\b(19|20)\d\d\b", " ", s)
    toks = [SYN.get(lem(w), lem(w)) for w in s.split() if w not in STOP]
    return " ".join(sorted({w for w in toks if w}))
TOPIC = [
 ("G3 exams and test prep", r"\b(sat|act|ap exams?|ielts|toefl|gre|gmat|lsat|mcat|psat|exams?|test prep|practice tests?|past papers?|abitur|a-levels?|a levels?|gcse|ege|oge|vpr|selectividad|baccalaur\w*|entrance tests?|mock tests?|scores?|points|results?)\b"),
 ("G5 money", r"\b(tuition|fees?|cost|costs|price|prices|scholarships?|grants?|financial aid|loans?|bursary|afford\w*|cheap|salary|salaries|stipend|funding|fafsa|how much)\b"),
 ("G6 documents and recognition", r"\b(transcripts?|certificates?|diplomas?|recognition|equivalen\w*|accredit\w*|apostille|validation|credentials?|translation)\b"),
 ("G7 visa and life abroad", r"\b(visa|immigration|housing|accommodation|dormitor\w*|residence permit|work permit|cost of living|abroad|international students?|expat)\b"),
 ("G4 admission", r"\b(admissions?|apply|application|applications|requirements?|acceptance rate|deadlines?|how to get into|enrol\w*|entry|eligibility|cut.?off|intake|waitlist|entrance|enter)\b"),
 ("G1 self-discovery and career choice", r"\b(career tests?|career quiz|aptitude|career guidance|career advice|what to study|what should i study|which profession|which career|choose a (career|major|profession)|vocational|orientation|interest test|personality test|what to become|where to go after|where to apply after|what to do after)\b"),
 ("G2 find and compare options", r"\b(best|top|rankings?|rank|list of|compare|comparison|vs|versus|near me|in the world|schools? in|colleges? in|universit\w+ in|programs? in|courses? in|majors?|degrees?|specialt\w+|which universit\w+)\b"),
 ("G8 study and transitions", r"\b(online courses?|distance learning|transfer|gap year|study tips|homework|syllabus|curriculum|semester|master'?s|bachelor|phd|mba|after school|after graduation|internship|jobs?|careers?|schedule|timetable|school holidays?|vacations?|lessons?|class)\b"),
 ("G9 live contact", r"\b(contact|phone number|email address|open day|campus tour|visit|call|counsel+or|consultation|agent|agency|login|log in|sign in|personal account|official site|official website)\b"),
]
TP = [(n, re.compile(r, re.I)) for n, r in TOPIC]
def topic(e):
    for n, r in TP:
        if r.search(e): return n
    return "unclassified (mostly names)"

u = c.execute("select distinct phrase_en from f where phrase_en is not null").df()
print("unique english texts", len(u), flush=True)
u["intent_key"] = [key(x) or x.lower().strip() for x in u.phrase_en]
u["topic"] = [topic(x) for x in u.phrase_en]
c.register("ukey", u)
c.execute("create table g as select f.*, ukey.intent_key exact_key, ukey.topic from f left join ukey using(phrase_en)")
c.execute("""create table ex as select exact_key, arg_max(phrase_en, sv) title, mode(topic) topic, sum(sv) score, count(*) n from
  (select exact_key, phrase_en, topic, sum(volume) sv from g where exact_key is not null and exact_key<>'' group by 1,2,3) group by 1""")
c.execute("copy (select * from ex order by score desc) to 'work/exact_intents.parquet' (format parquet)")
cm = Path("work/cluster_map.parquet")
if cm.exists():
    c.execute("create table cmap as select * from read_parquet('work/cluster_map.parquet')")
    print("cluster map applied:", c.execute("select count(*), count(distinct group_key) from cmap").fetchone(), flush=True)
else:
    c.execute("create table cmap(exact_key varchar, group_key varchar)")
c.execute("create table g3 as select g.*, coalesce(cmap.group_key, g.exact_key) intent_key from g left join cmap using(exact_key)")
c.execute("""create table title as select intent_key, arg_max(phrase_en, sv) title from
  (select intent_key, phrase_en, sum(volume) sv from g3 where intent_key is not null and intent_key<>'' group by 1,2) group by 1""")
c.execute("create table ids as select intent_key, row_number() over (order by intent_key) intent_id from title")
c.execute("""create table fl as select ids.intent_id, title.title intent_title, g.topic, g.phrase_en, g.phrase_original, g.lang, g.lang_basis,
  g.region source_region, g.search_market, g.engine, g.volume_metric, g.volume, g.files, g.obs, g.kd, g.cpc,
  g.translation_status, g.translation_model
  from g3 g left join ids using(intent_key) left join title using(intent_key)""")
c.execute("copy (select * from fl order by volume desc nulls last) to 'out/semantics_en_full.parquet' (format parquet, compression zstd, row_group_size 200000)")
c.execute("""create table intents as select intent_id, any_value(intent_title) title, mode(topic) topic, count(*) rows, count(distinct phrase_original) phrases,
  count(distinct lang) langs, list(distinct source_region order by source_region) regions, list(distinct lang order by lang) languages,
  sum(case when volume_metric='ahrefs_volume' then volume end) vol_ahrefs_google,
  sum(case when volume_metric='keys_exact' and engine='Google' then volume end) vol_keys_google,
  sum(case when volume_metric='keys_exact' and engine='Yandex' then volume end) vol_keys_yandex
  from fl where intent_id is not null group by 1""")
c.execute("copy intents to 'out/intents.parquet' (format parquet, compression zstd)")
c.execute("""copy (select source_region, count(*) rows, count(distinct phrase_original) phrases, count(distinct intent_id) intents,
  sum(case when translation_status='pending' then 1 else 0 end) pending
  from fl group by 1 order by 2 desc) to 'out/regions_summary.csv' (header)""")
print(c.execute("select count(*), count(distinct intent_id) from fl").fetchall())
print(c.execute("select translation_status,count(*) from fl group by 1").fetchall())
