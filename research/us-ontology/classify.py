"""Разметка уникальных формулировок: одна основная конечная тема или явный исход.
Порядок: NAV -> школа K-12 (по имени) -> дошкольный уход -> ядро US01–US23 -> K-12 общие -> вне области -> сущность вуза -> контекст URL -> UNK.
Каждое назначение записывает rule (идентификатор сработавшего правила) и confidence (high / medium / low)."""
import re, sys, os
from multiprocessing import Pool
import pandas as pd
from rules_core import CORE_A, CORE_B
import rules_ext as X

C = [(leaf, re.compile(p), f"CORE:{leaf}#{i}") for i, (leaf, p) in enumerate(CORE_A)]
CB = [(leaf, re.compile(p), f"COREB:{leaf}#{i}") for i, (leaf, p) in enumerate(CORE_B)]
K12LEVEL = re.compile(r"\b(high schools?|elementary|middle schools?|junior high|charter|magnet|private schools?|public schools?|boarding|christian schools?|catholic schools?|montessori|k-?12|kindergarten|school districts?|day schools?|prep schools?|preparatory|academy|academies)\b")
K = [(leaf, re.compile(p), f"K12:{leaf}#{i}") for i, (leaf, p) in enumerate(X.K12_RULES)]
CH = [(leaf, re.compile(p), f"CHILD:{leaf}#{i}") for i, (leaf, p) in enumerate(X.CHILD_RULES)]

SCHOOLISH = re.compile(r"\b(schools?|academy|academies|district|kindergarten|elementary|middle school|high school|junior high|grade|grades|"
                       r"homeschool|home school|charter|magnet|boarding|preparatory|prep)\b")
INSTITUTION = re.compile(r"\b(university|universities|college|colleges|institute of technology|polytechnic|institute|"
                         r"school of (medicine|law|business|nursing|engineering|pharmacy|dentistry|public health|education|arts|music|design|"
                         r"theology|architecture|journalism|social work|veterinary medicine|information|management|government|public policy)|"
                         r"seminary|conservatory|state)\b")
BRANDS = re.compile(r"\b(harvard|yale|mit|stanford|caltech|cal tech|berkeley|ucla|uc davis|uc irvine|ucsd|uc san diego|ucsb|columbia|upenn|"
                    r"penn|princeton|cmu|carnegie mellon|suny|cuny|cal state|csu|cornell|brown|dartmouth|duke|northwestern|"
                    r"johns hopkins|georgetown|nyu|usc|emory|vanderbilt|rice|notre dame|purdue|umich|asu|ucf|texas a&m|"
                    r"clemson|howard|spelman|morehouse|wake forest|william and mary|tufts|boston college|bu|fsu|osu)\b")
QWORDS = re.compile(r"^(what|how|why|when|where|which|who|can|do|does|did|is|are|should|will|would|could|am|was|were)\b")

# контекст источника по URL (используется только для фраз без явного правила)
K12_URL = re.compile(r"niche\.com/k12/|greatschools\.org|schooldigger\.com|privateschoolreview\.com|boardingschoolreview\.com|"
                     r"usnews\.com/education/best-high-schools|nais\.org|edreports\.org")
COLL_URL = re.compile(r"niche\.com/colleges/|usnews\.com/best-colleges/[a-z]|collegescorecard\.ed\.gov|nces\.ed\.gov/collegenavigator|"
                      r"petersons\.com|collegeboard\.org|bigfuture|princetonreview\.com")
PLACE_URL = re.compile(r"niche\.com/places-to-live")
CHILD_URL = re.compile(r"winnie\.com|childcare\.gov|childcareaware\.org|naeyc\.org|mybrightwheel\.com")

NAV_BRAND = re.compile(r"^(niche|niche\.com|niche app|us news|usnews|u\.s\. news|us news and world report|greatschools|great schools|"
                       r"schooldigger|privateschoolreview|private school review|boardingschoolreview|naviance|college board|collegeboard|"
                       r"bigfuture|big future|collegescorecard|college scorecard|college navigator|studyusa|petersons|peterson'?s|"
                       r"princeton review|the princeton review|mastersportal|bachelorsportal|phdportal|studyportals|common app|coalition app)$")
EDU = re.compile(r"\b(school|schools|college|colleges|university|universities|degree|degrees|program|programs|major|majors|course|courses|class|classes|"
                 r"student|students|study|studying|exam|test|tests|tuition|scholarship|scholarships|admission|admissions|apply|application|campus|teacher|"
                 r"teachers|education|educational|career|careers|job|jobs|grad|graduate|graduation|academic|learn|learning|gpa|sat|act|gre|mba|phd|"
                 r"masters?|bachelors?|diploma|credit|credits|enroll\w*|academy|institute|kindergarten|preschool|daycare|curriculum|principal|"
                 r"professor|professors|faculty|alumni|dorm|dorms|semester|transcript|accredited|accreditation|financial aid|fafsa|loan|loans)\b")

NAME_STOP = re.compile(r"\b(in|for|to|at|on|with|vs|versus|near|and|or|is|are|do|does|how|what|why|classes|courses|requirements?|average|scores?|"
                       r"credits?|enrollment|dual|ap|honors|career|jobs?|students?|teachers?|graduates?|graduation|diploma|summer|programs?)\b")

EXq = r"(?:sat|act|psat|gre|gmat|lsat|mcat|toefl|ielts|ap|clep|accuplacer|asvab|ged|isee|ssat|praxis)"
_TAIL = [
    ("US02.01", r"\b(known|famous) for\b|\bhow many students (attend|go to|are at|are in|does|enroll)\b|\bnickname\b|\bwhat does [a-z&'. -]+ (stand for|mean)$"),
    ("US22.02", r"\bdiploma mills?\b|\bblacklisted\b|\b(is|are) .* (a )?(real|legit|legitimate|scam)\b"),
    ("US07.05", rf"\bwhen is (the )?({EXq})\b|\bwhen (can|do) i take (the )?({EXq})\b|\bwhen to take (the )?({EXq})\b"),
    ("US09.03", rf"\bis a? ?\d+ on (the )?({EXq})( good| bad| ok)?\b|\bis (a )?\d+ (on )?(the )?({EXq}) (good|bad|ok)\b"),
    ("US08.07", rf"\bhow to (score|get) (high|a good|higher|a perfect|well)\b.*\b({EXq})\b|\bshould you study for\b"),
    ("US07.04", rf"\bhow is the ({EXq}) (timed|scored|structured|organized)\b|\b({EXq}) (test )?length\b"),
    ("US07.01", rf"\bwhen was the ({EXq})\b|\bdifference between (the )?({EXq}) and (the )?({EXq})\b|\bwhats? the difference between (the )?({EXq}) and (the )?({EXq})\b"),
    ("US03.05", r"\b(does|do|is there|are there) .*(have|offer|has|offers) (a |an )?[a-z ]+ (school|program|major|degree)s?\b|^(phd|masters?|mba|bachelors?|associates?|doctorate) [a-z ]+( online)?$|\b(how to find|find) (a )?graduate programs?\b|\b(masters?|phd|mba|bachelors?) [a-z ]+ programs?\b"),
    ("US03.01", r"\bwhat (degrees|programs|majors) (are )?(offered|available|does)\b|\bwhat degrees\b"),
    ("US03.02", r"^[a-z ]+ major$|\bwhat field of study is\b"),
    ("US01.05", r"\b(career|job) (length|path)\b|\baverage (teaching )?career length\b"),
]
TAIL = [(l, re.compile(p), f"TAIL:{l}#{i}") for i, (l, p) in enumerate(_TAIL)]

COLL_SCHOOL = re.compile(r"\b(med|trade|technical|vocational|hair|truck|welding|medical|law|nursing|dental|pharmacy|veterinar\w+|business|graduate|doctoral|seminary|film|culinary|cosmetology|beauty|driving|flight|art|music) school\b")

CENTER_NOUN = re.compile(r"\b(day ?care|child ?care|childcare|pre-?school|learning (center|academy)|academy|nursery|montessori|kindercare|child development (center|centre)|pre-?k|children'?s (center|academy|house)|kids? (academy|club|korner|care|zone|world))\b")

def tokens(s):
    return len(s.split())

def classify(args):
    kw, url, src = args
    if not kw:
        return ("UNK", "empty", "low")
    if re.search(r"\b[a-z0-9-]+\.(edu|com|org|gov|net)\b|\bemail$|\b(student|school|campus|university) email\b", kw): return ("NAV", "NAV_SITE", "high")
    if X.NAV_RE.search(kw):
        return ("NAV", "NAV", "high")
    if NAV_BRAND.match(kw):
        return ("NAV", "NAV_BRAND", "high")
    sm = X.SCHOOL_NAME.match(kw) and not COLL_SCHOOL.search(kw)
    school = bool(sm) and not X.COLLEGE_WORDS.search(kw) and not NAME_STOP.search(kw) and not X.CHILD_WORDS.search(kw.replace("goddard school", ""))
    if school:
        if X.OUT_SPORT.search(kw): return ("OUT.SPORT", "OUT_SPORT@school", "high")
        if X.OUT_BRAND.search(kw): return ("OUT.BRAND", "OUT_BRAND@school", "high")
        if re.search(r"\btuition\b", kw): return ("US24.09", "TUITION@school", "high")
        for leaf, rx, rid in K:
            if leaf in ("US24.04", "US24.05", "US24.07"): continue
            if rx.search(kw): return (leaf, rid + "@school", "high")
        return ("US24.01", "SCHOOL_NAME", "medium")
    if X.CHILD_WORDS.search(kw) and not X.COLLEGE_WORDS.search(kw) and not re.search(r"\b(salary|salaries|wages?|pay)\b", kw):
        for leaf, rx, rid in CH:
            if leaf == "US27.01": continue
            if rx.search(kw): return (leaf, rid, "high")
        if X.OUT_TEACH.search(kw): return ("OUT.TEACH", "OUT_TEACH@child", "medium")
        if tokens(kw) <= 6 and not QWORDS.match(kw) and CENTER_NOUN.search(kw): return ("US27.01", "CHILD_ENTITY", "medium")
        if re.search(r"\bearly childhood\b", kw): return ("OUT.TEACH", "EARLY_CHILDHOOD_CONTENT", "low")
    for leaf, rx, rid in C:
        if rx.search(kw): return (leaf, rid, "high")
    if K12LEVEL.search(kw) or (SCHOOLISH.search(kw) and K12_URL.search(url or "")):
        for leaf, rx, rid in K:
            if rx.search(kw): return (leaf, rid, "high" if K12LEVEL.search(kw) else "medium")
    for leaf, rx, rid in CB:
        if rx.search(kw): return (leaf, rid, "high")
    if SCHOOLISH.search(kw) and not COLL_SCHOOL.search(kw):
        for leaf, rx, rid in K:
            if rx.search(kw): return (leaf, rid, "medium")
    for leaf, rx, rid in CH:
        if rx.search(kw): return (leaf, rid, "high")
    if X.OUT_ADMIN.search(kw): return ("OUT.ADMIN", "OUT_ADMIN", "high")
    if X.OUT_SPORT.search(kw): return ("OUT.SPORT", "OUT_SPORT", "high")
    if X.OUT_BRAND.search(kw): return ("OUT.BRAND", "OUT_BRAND", "high")
    if X.OUT_PLACE.search(kw): return ("OUT.PLACE", "OUT_PLACE", "medium")
    if X.OUT_TEACH.search(kw): return ("OUT.TEACH", "OUT_TEACH", "medium")
    if INSTITUTION.search(kw) and tokens(kw) <= 8 and not QWORDS.match(kw): return ("US02.01", "INSTITUTION", "medium")
    if BRANDS.search(kw) and tokens(kw) <= 4: return ("US02.01", "BRAND", "medium")
    for leaf, rx, rid in TAIL:
        if rx.search(kw): return (leaf, rid, "low")
    u = url or ""
    if PLACE_URL.search(u): return ("OUT.PLACE", "URL_PLACE", "low")
    if K12_URL.search(u) and tokens(kw) <= 7 and not QWORDS.match(kw): return ("US24.01", "URL_K12", "low")
    if COLL_URL.search(u) and tokens(kw) <= 6 and not QWORDS.match(kw): return ("US02.01", "URL_COLLEGE", "low")
    if "winnie.com" in u and tokens(kw) <= 6 and not QWORDS.match(kw): return ("US27.01", "URL_WINNIE", "low")
    if re.search(r"mybrightwheel\.com/blog|naeyc\.org/(resources|our-work|sites)|childcare\.gov/consumer-education", u): return ("OUT.TEACH", "URL_PROF", "low")
    for leaf, rx, rid in TAIL:
        if rx.search(kw): return (leaf, rid, "low")
    if re.search(r"\bprograms?\b", kw) and not QWORDS.match(kw): return ("US03.05", "PROGRAM_WORD", "low")
    if not EDU.search(kw) and not BRANDS.search(kw): return ("OUT.GEN", "NO_EDU_VOCAB", "low")
    return ("UNK", "none", "low")

if __name__ == "__main__":
    work = sys.argv[1]
    df = pd.read_pickle(os.path.join(work, "corpus.pkl"))
    df = df.sort_values("volume", ascending=False, na_position="last")
    g = df.groupby("kw", sort=False)
    u = g.agg(url=("url", lambda s: next((x for x in s if x), "")), src=("src", "first"), nobs=("obs_id", "size"),
              vol=("volume", "max"), first_obs=("obs_id", "first")).reset_index()
    print("unique", len(u), flush=True)
    with Pool(min(8, os.cpu_count() or 2)) as p:
        res = p.map(classify, list(zip(u.kw, u.url, u.src)), chunksize=2000)
    u["leaf"], u["rule"], u["conf"] = zip(*res)
    u.to_pickle(os.path.join(work, "markup_unique.pkl"))
    print(u.leaf.str.slice(0, 4).value_counts().head(40))
    print("UNK share", (u.leaf == "UNK").mean())
