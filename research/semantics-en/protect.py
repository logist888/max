"""Защита имён и аббревиатур от машинного перевода: глоссарий + транслитерация неизвестных кириллических токенов.
prepare(lang, text) -> строка для модели. Известные термины заменяются английской формой, незнакомые русские аббревиатуры
и бренды транслитерируются латиницей (модель копирует латиницу, а не придумывает слово)."""
import re

RU = {
 # экзамены и ведомства
 "егэ": "EGE", "огэ": "OGE", "гиа": "GIA", "впр": "VPR", "фипи": "FIPI", "всош": "All-Russian School Olympiad", "гвэ": "GVE", "цт": "CT",
 "мвд": "MVD", "фссп": "FSSP", "госуслуги": "Gosuslugi", "пфр": "Pension Fund", "фнс": "Federal Tax Service",
 # платформы
 "учи ру": "Uchi.ru", "учи.ру": "Uchi.ru", "якласс": "YaKlass", "решу егэ": "Reshu EGE", "решу огэ": "Reshu OGE", "решу впр": "Reshu VPR",
 "школково": "Shkolkovo", "фоксфорд": "Foxford", "вузопедия": "Vuzopedia", "яндекс учебник": "Yandex Uchebnik", "сириус": "Sirius",
 "синергия": "Synergy University", "нетология": "Netology", "скиллбокс": "Skillbox", "хэдхантер": "HeadHunter", "умскул": "Umschool",
 "стобалльный репетитор": "100-point tutor", "рэш": "RESH", "мэш": "MESH", "эжд": "EZhD", "дневник ру": "Dnevnik.ru", "сдам гиа": "Sdam GIA",
 "инфоурок": "Infourok", "учеба ру": "Ucheba.ru", "поступи онлайн": "Postupi Online", "поступи онлайн": "Postupi Online", "онлайн поступи": "Postupi Online",
 "профи ру": "Profi.ru", "авито": "Avito", "ютуб": "YouTube", "яндекс": "Yandex", "вконтакте": "VKontakte",
 # вузы
 "мгу": "MSU", "спбгу": "SPbU", "мгимо": "MGIMO", "мфти": "MIPT", "мифи": "MEPhI", "ниу мифи": "MEPhI", "вшэ": "HSE", "ниу вшэ": "HSE University",
 "вышка": "HSE", "рудн": "RUDN University", "ранхигс": "RANEPA", "ранепа": "RANEPA", "мисис": "MISIS", "миэт": "MIET", "мирэа": "MIREA",
 "мэи": "MPEI", "маи": "MAI", "итмо": "ITMO", "бауманка": "Bauman University", "мгту": "Bauman MSTU", "мгту им баумана": "Bauman MSTU",
 "урфу": "UrFU", "кфу": "KFU", "сфу": "SibFU", "ннгу": "UNN", "нгу": "NSU", "тгу": "TSU", "тпу": "TPU", "нгму": "NSMU", "мгюа": "Kutafin MSAL",
 "рггу": "RSUH", "ргсу": "RGSU", "мпгу": "MPGU", "мгсу": "MGSU", "мфюа": "MFUA", "мгпу": "MCU", "спбпу": "SPbPU", "политех": "Polytech",
 "плеханова": "Plekhanov", "герцена": "Herzen", "лесгафта": "Lesgaft", "станкин": "Stankin", "губкина": "Gubkin", "бгу": "BSU", "кубгту": "KubSTU",
 "дгту": "DSTU", "спбгэу": "UNECON", "рэу": "REU", "мгпу им шолохова": "Sholokhov MGGU", "пгу": "PGU", "кубгу": "KubSU", "ргпу": "RSPU",
 "гуап": "GUAP", "гитис": "GITIS", "вгик": "VGIK", "росноу": "ROSNOU", "военмех": "Voenmeh", "мади": "MADI", "мгри": "MGRI", "мти": "MTI",
 "сгму": "SSMU", "кгму": "KSMU", "рнимо": "RNIMU", "ргму": "RNRMU", "пирогова": "Pirogov", "сеченова": "Sechenov", "первый мед": "Sechenov University",
 "нгпу": "NSPU", "угму": "USMU", "спбгму": "SPbSMU", "мгпу": "MCU", "мглу": "MSLU", "рггу": "RSUH", "мгппу": "MSUPE", "спбгпму": "SPbSPMU",
}
FR = {"parcoursup": "Parcoursup", "parcours sup": "Parcoursup", "monmaster": "Mon Master", "mon master": "Mon Master",
 "onisep": "Onisep", "visale": "Visale", "brevet": "Brevet", "crous": "CROUS", "cpge": "CPGE", "cned": "CNED", "afpa": "AFPA", "bts": "BTS", "dut": "DUT",
 "pole emploi": "Pôle Emploi", "pôle emploi": "Pôle Emploi", "france travail": "France Travail", "service civique": "Service Civique", "caf": "CAF",
 "l'etudiant": "L'Etudiant", "letudiant": "L'Etudiant", "diplomeo": "Diplomeo", "studyrama": "Studyrama"}
IT = {"miur": "MIUR", "universitaly": "Universitaly", "maturità": "Maturità", "maturita": "Maturità", "invalsi": "INVALSI", "isee": "ISEE", "skuola.net": "Skuola.net",
 "studenti.it": "Studenti.it", "unibo": "UniBo", "sapienza": "Sapienza", "bocconi": "Bocconi", "università bocconi": "Bocconi University", "tfa": "TFA", "inps": "INPS", "naspi": "NASpI"}
ES = {"selectividad": "Selectividad", "ebau": "EBAU", "evau": "EvAU", "pau": "PAU", "sepe": "SEPE", "ipasen": "iPASEN", "ilerna": "Ilerna", "uned": "UNED",
 "séneca": "Séneca", "seneca": "Séneca", "notas de corte": "cut-off marks", "agencia tributaria": "Tax Agency", "sae": "SAE", "junta de andalucia": "Junta de Andalucía"}
DE = {"abitur": "Abitur", "bafög": "BAföG", "bafoeg": "BAföG", "daad": "DAAD", "uni assist": "uni-assist", "uni-assist": "uni-assist", "zvs": "ZVS", "dosb": "DOSB"}
GLOSS = {"ru": RU, "fr": FR, "it": IT, "es": ES, "de": DE}

TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя", ["a","b","v","g","d","e","e","zh","z","i","y","k","l","m","n","o","p","r","s","t","u","f","kh","ts","ch","sh","shch","","y","","e","yu","ya"]))
CYR = re.compile(r"[Ѐ-ӿ]")
WORD = re.compile(r"[\w.\-']+", re.UNICODE)
KEEP = {"вуз", "вузы", "вузов", "вуза", "ссуз", "ссузы", "ип", "ооо"}
_m = None
def morph():
    global _m
    if _m is None:
        import pymorphy3; _m = pymorphy3.MorphAnalyzer()
    return _m
def translit(w): return "".join(TR.get(ch, ch) for ch in w.lower())

PH = ["Zorblax", "Quemlip", "Vandrux", "Blorvek", "Kintrop", "Glemfar", "Draxnol", "Fumprek", "Jandrel", "Wexlurp"]
def _ph(i): return PH[i % len(PH)]

def _gloss_sub(text, g, subs):
    for k in sorted(g, key=len, reverse=True):
        if k in text:
            def rep(m, k=k):
                ph = _ph(len(subs)); subs.append((ph, g[k])); return ph
            text = re.sub(r"(?<![\w])" + re.escape(k) + r"(?![\w])", rep, text)
    return text

def finalize(out, subs):
    """Вернуть английские формы на место плейсхолдеров; допускается искажение 1-2 букв (нечёткое совпадение)."""
    import difflib
    toks = re.split(r"(\s+)", out)
    used = set()
    for ph, en in subs:
        best, bi = 0.0, -1
        for i, tk in enumerate(toks):
            if i in used or not tk.strip(): continue
            core = tk.strip(".,;:!?()\"'")
            r = difflib.SequenceMatcher(None, core.lower(), ph.lower()).ratio()
            if r > best: best, bi = r, i
        if best >= 0.72:
            toks[bi] = toks[bi].replace(toks[bi].strip(".,;:!?()\"'"), en); used.add(bi)
    return "".join(toks)

def missing(out, subs):
    return any(not re.search(re.escape(ph), out, re.I) for ph, _ in subs)

def prepare(lang, text):
    """-> (текст для модели, список подстановок [(плейсхолдер, английская форма)])"""
    t = text.lower(); subs = []
    if lang == "fr" and t.strip() == "but":
        return _ph(0), [(_ph(0), "BUT (bachelor of technology)")]
    g = GLOSS.get(lang)
    if g: t = _gloss_sub(t, g, subs)
    if lang != "ru" or not CYR.search(t): return t, subs
    m = morph(); out = []
    for tok in re.split(r"(\s+)", t):
        if not tok.strip() or not CYR.search(tok) or tok in KEEP: out.append(tok); continue
        core = tok.strip(".,;:!?()\"«»")
        if not core or re.search(r"\d", core): out.append(tok); continue
        if re.search(r"[A-Za-z]", core): out.append(tok); continue
        p = m.parse(core)[0]
        protect = (not m.word_is_known(core)) or "Abbr" in p.tag or "Orgn" in p.tag or "UNKN" in p.tag
        if protect: out.append(tok.replace(core, translit(core)))
        elif re.fullmatch(r"[а-яё\-]+", core) and {"Name", "Surn", "Patr", "Geox"} & set(p.tag.grammemes) and p.score >= 0.3: out.append(tok.replace(core, core.capitalize()))
        else: out.append(tok)
    return "".join(out), subs
