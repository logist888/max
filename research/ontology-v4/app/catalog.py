# Демонстрационный каталог для прототипа: вымышленные организации и программы (подписаны «demo»), реальные только страны, города и названия профессий.
# Детерминированный: без случайных чисел. Возвращает словарь для вставки в HTML.
FIELDS = ["Engineering", "Economics", "Biology", "Design", "Law", "Computer science", "Medicine", "Psychology"]
UNIS = [("Northfield", "London", "UK"), ("Eastbridge", "Boston", "US"), ("Lakeshore", "Toronto", "CA"), ("Hartwell", "Berlin", "DE"), ("Marlowe", "Dubai", "AE"),
        ("Stonegate", "Singapore", "SG"), ("Redmont", "Sydney", "AU"), ("Valmere", "Paris", "FR"), ("Ashgrove", "Manchester", "UK"), ("Kestrel", "Munich", "DE")]
BASE = {"UK": 14000, "US": 32000, "CA": 18000, "DE": 3000, "AE": 16000, "SG": 20000, "AU": 21000, "FR": 4000}
LEVELS = ["Bachelor", "Master", "Short course"]
MONTHS = ["2027-01-15", "2027-02-01", "2027-02-15", "2027-03-01", "2027-03-15", "2027-04-01", "2027-04-15"]
def build():
    unis, progs = [], []
    for i, (n, city, cc) in enumerate(UNIS):
        pid = []
        for k in range(5):
            f = FIELDS[(i + k * 3) % 8]; lv = LEVELS[0 if k < 3 else 1 if k == 3 else 2]; j = len(progs)
            fee = int(BASE[cc] * (1.0 if lv == "Bachelor" else 1.2 if lv == "Master" else 0.15) * (0.9 + 0.02 * ((i * 7 + k * 3) % 10)) / 100) * 100
            progs.append(dict(id=f"P{j}", uni=f"U{i}", name=f"{f} {'BSc' if lv=='Bachelor' else 'MSc' if lv=='Master' else 'short course'}", field=f, level=lv, country=cc, city=city,
                              fee=fee, dl=MONTHS[(i + k * 2) % 7], dur="3 years" if lv == "Bachelor" else "1–2 years" if lv == "Master" else "6 weeks",
                              fmt=["On site", "On site", "Hybrid", "Online"][(i + k) % 4], req=["Average grade B or above (demo)", "Two subject exams and an interview (demo)", "Admission test score at the published cut-off (demo)", "Portfolio and a short essay (demo)"][(i + k) % 4]))
            pid.append(f"P{j}")
        unis.append(dict(id=f"U{i}", name=f"{n} University (demo)", short=n, city=city, country=cc, kind="University" if i % 3 else "University college", progs=pid, size=["Small", "Medium", "Large"][i % 3]))
    profs = [("Software engineer", "Computer science", "Designs, builds and tests software", ["Write and review code", "Design systems", "Fix defects"], "Bachelor in computer science or equivalent; portfolio helps", "high"),
             ("Data scientist", "Computer science", "Finds patterns in large data sets", ["Clean data", "Build models", "Explain results"], "Bachelor, often Master, in statistics or computing", "high"),
             ("Civil engineer", "Engineering", "Plans and supervises infrastructure", ["Survey sites", "Prepare designs", "Check safety"], "Bachelor in engineering; professional licence in many countries", "stable"),
             ("Economist", "Economics", "Analyses markets and policy", ["Model trends", "Write reports", "Advise decision makers"], "Bachelor or Master in economics", "medium"),
             ("Biomedical analyst", "Biology", "Analyses lab and clinical data", ["Run assays", "Record results", "Maintain quality"], "Bachelor in biology or biomedical science", "medium"),
             ("Product designer", "Design", "Designs digital products", ["Research users", "Prototype", "Test with users"], "Bachelor in design or a strong portfolio", "medium"),
             ("Lawyer", "Law", "Advises and represents clients", ["Research law", "Draft documents", "Represent clients"], "Law degree and a licensing step that varies by country", "stable"),
             ("Physician", "Medicine", "Diagnoses and treats patients", ["Examine patients", "Order tests", "Plan treatment"], "Medical degree, residency and licence; long path", "high"),
             ("Clinical psychologist", "Psychology", "Assesses and treats mental health conditions", ["Assess clients", "Plan therapy", "Keep records"], "Master or doctorate and a licence", "medium"),
             ("Mechanical engineer", "Engineering", "Designs machines and systems", ["Model parts", "Test prototypes", "Improve efficiency"], "Bachelor in engineering", "stable"),
             ("Financial analyst", "Economics", "Evaluates investments", ["Build financial models", "Review accounts", "Present findings"], "Bachelor in economics or finance", "medium"),
             ("UX researcher", "Psychology", "Studies how people use products", ["Interview users", "Run usability tests", "Report insights"], "Bachelor in psychology, design or computing", "medium")]
    experts = [dict(id="E0", name="Dr A. Reed", focus="Career guidance", markets="UK, US", langs="English", stage="p1"), dict(id="E1", name="M. Haddad", focus="Admissions", markets="AE, UK", langs="English, Arabic", stage="p3"),
               dict(id="E2", name="L. Chen", focus="Funding and scholarships", markets="SG, AU", langs="English, Mandarin", stage="p6"), dict(id="E3", name="S. Novak", focus="Exam preparation", markets="DE, FR", langs="English, German", stage="p4"),
               dict(id="E4", name="K. Osei", focus="Relocation and visas", markets="CA, UK", langs="English", stage="p7"), dict(id="E5", name="J. Martin", focus="Application review", markets="US, CA", langs="English, French", stage="p5")]
    events = [dict(id="V0", title="Open day", uni="U0", date="2027-02-12", mode="Online"), dict(id="V1", title="Campus tour", uni="U1", date="2027-02-20", mode="On site"), dict(id="V2", title="Parents' evening: study abroad", uni=None, date="2027-02-27", mode="Online"),
              dict(id="V3", title="Open day", uni="U3", date="2027-03-05", mode="On site"), dict(id="V4", title="Scholarship webinar", uni=None, date="2027-03-10", mode="Online"), dict(id="V5", title="Open day", uni="U5", date="2027-03-18", mode="Online")]
    sessions = [dict(id="S0", title="Trial class: coding for teens", when="Sat 10:00", len=60), dict(id="S1", title="Trial class: academic writing", when="Sun 12:00", len=60), dict(id="S2", title="Exam practice: maths", when="Tue 17:00", len=60), dict(id="S3", title="Trial class: design thinking", when="Wed 16:00", len=60)]
    exams = [dict(id="X0", name="Standardised admission test", struct="4 sections, 3 hours", scale="400–1600", dates=["2027-03-12", "2027-05-14"]), dict(id="X1", name="Language proficiency exam", struct="4 skills, 2 h 40", scale="0–120", dates=["2027-03-05", "2027-04-09"]),
             dict(id="X2", name="National school-leaving exam", struct="Subject papers", scale="0–100", dates=["2027-06-10"]), dict(id="X3", name="University interview round", struct="Panel interview, 45 min", scale="pass or fail", dates=["2027-03-20"])]
    schools = [dict(id="K0", name="Riverside Academy", kind="K-12 day school", ages="5–18", city="London", country="UK"), dict(id="K1", name="Oakdale Prep", kind="K-12 boarding school", ages="11–18", city="Boston", country="US"),
               dict(id="K2", name="Little Oaks", kind="Preschool", ages="2–5", city="Berlin", country="DE"), dict(id="K3", name="Harbour School", kind="K-12 day school", ages="5–18", city="Singapore", country="SG"),
               dict(id="K4", name="Desert Bloom Nursery", kind="Preschool", ages="2–5", city="Dubai", country="AE")]
    dirs = [dict(name="Technology and engineering", fields=["Engineering", "Computer science"], profs=["Software engineer", "Civil engineer"]), dict(name="Life sciences and health", fields=["Biology", "Medicine"], profs=["Biomedical analyst", "Physician"]),
            dict(name="Design and media", fields=["Design"], profs=["Product designer", "UX researcher"]), dict(name="Business and economics", fields=["Economics", "Law"], profs=["Economist", "Financial analyst"]), dict(name="People and society", fields=["Psychology", "Law"], profs=["Clinical psychologist", "Lawyer"])]
    qs = [("Which activity do you lose track of time in?", ["Building or fixing things", "Reading or writing", "Helping people", "Working with numbers", "Making or drawing"]),
          ("Pick a school subject you would never skip", ["Science", "Languages", "Biology", "Maths and computing", "Art and design"]),
          ("Your ideal weekend project", ["Make a device", "Run an event", "Study how the body works", "Analyse a data set", "Design a poster"]),
          ("You prefer to work", ["Alone", "In a small team", "With patients or clients", "With data", "On creative briefs"]),
          ("Which problem would you like to solve?", ["Infrastructure", "Society", "Health", "Technology", "Everyday objects"]),
          ("How do you handle a hard task?", ["Plan every step", "Ask for help", "Research first", "Try and adjust", "Sketch ideas"]),
          ("Which is closer to you?", ["Practical", "Social", "Caring", "Analytical", "Creative"]),
          ("What matters most in a future job?", ["Stability", "Impact", "Helping others", "Challenge", "Self-expression"])]
    qmap = [[0, 4, 1, 3, 2], [0, 4, 1, 3, 2], [0, 4, 1, 3, 2], [3, 0, 1, 3, 2], [0, 4, 1, 0, 2], [3, 4, 1, 0, 2], [0, 4, 1, 3, 2], [3, 4, 1, 0, 2]]
    return dict(qmap=qmap, unis=unis, progs=progs, profs=[dict(name=a, field=b, about=c, tasks=d, path=e, demand=f) for a, b, c, d, e, f in profs], experts=experts, events=events, sessions=sessions, exams=exams, schools=schools, dirs=dirs, qs=qs, fields=FIELDS, today="2026-12-07")
if __name__ == "__main__":
    import json; c = build(); print(len(c["unis"]), len(c["progs"]), len(c["profs"]), len(json.dumps(c)))
