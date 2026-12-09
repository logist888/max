"""Генератор spec.json для P16–P26: семейства, лексические правила отбора и тексты из каталога services.tsv."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERV = {r["SERVICE_ID"]: r for r in csv.DictReader((ROOT.parent / "pipeline/config/services.tsv").open(encoding="utf-8"), delimiter="\t")}

STUDENT = (r"student|study|studies|studying|universit|college|school|campus|course|degree|academic|undergrad|graduate|master|bachelor|phd|semester|admission|"
           r"студент|учеб|учёб|обучен|вуз|университет|колледж|школ|поступ|étudiant|études|école|ecole|studium|studieren|hochschule|universidad|estudiante|estudios|"
           r"studente|università|大学|学生|留学|学校|大學|學生|جامع|طالب|دراس")

def alt(*parts):
    return "(?:" + "|".join(parts) + ")"

SPECS = {}

SPECS["P16"] = dict(
 title="Визовое и миграционное сопровождение", branch="Q16 · J07 · R12",
 hero_sub="Учебная виза и статус: процедура, подтверждающие документы, подача, право на работу, продление и поиск уполномоченного специалиста.",
 families={"K081": ["Q16.01a", "Применимая процедура учебной мобильности", "I01"], "K077": ["Q16.03", "Подтверждающие документы для учебной визы", "I01"],
           "K078": ["Q16.05", "Подача на учебную визу", "I15"], "K079": ["Q16.08", "Право на работу в рамках статуса", "I04"],
           "K080": ["Q16.07a", "Продление учебного статуса", "I01"], "K120": ["Q16.05", "Поиск специалиста по процедуре учебного въезда", "I09"]},
 rules=[
  ["K120", r"(?:visa|immigration|visum|visto).{0,25}(?:consultant|agency|lawyer|attorney|adviser|advisor|specialist|services?|help)|(?:консультант|агентств\w+|юрист|адвокат|помощь).{0,25}(?:виз|иммиграц)|avocat.{0,15}immigration|abogado.{0,12}extranjer|anwalt.{0,12}(?:visum|aufenthalt)|签证(?:中介|代办|咨询)|محامي (?:هجرة|تأشيرات)"],
  ["K080", r"(?:extend|extension|renew|renewal|prolong|продлить|продление|продлен|renouvel|verl[äa]nger|renovar|rinnov|续签|延期|تمديد).{0,25}(?:student visa|study permit|visa|residence permit|вид на жительство|виз|titre de s[ée]jour|aufenthalt|permiso|permesso|签证|تأشيرة)"],
  ["K079", r"(?:work|working|job|employment|part.?time|работ\w+|подработ\w+|travailler|arbeiten|trabajar|lavorare|打工|工作|العمل).{0,25}(?:student visa|study permit|while studying|international student|студенческ|во время учёб|во время обучения|[ée]tudiant|studium|estudiante|studente|留学生|学生签证)|(?:student visa|study permit|international student).{0,25}(?:work|working|employment|hours|part.?time)"],
  ["K077", r"(?:visa|виз|visum|visto|签证|簽證|تأشيرة|permit|titre de s[ée]jour).{0,45}(?:proof of funds|financial|bank statement|blocked account|documents?|requirements?|checklist|документ\w*|требован\w+|justificatif|nachweis|anforderung|documentos|requisitos|documenti|requisiti|材料|资金|وثائق)|(?:proof of funds|blocked account|sperrkonto|cas letter|i-?20 form|financial guarantee|финансов\w+ гаранти\w+|подтверждени\w+ (?:средств|доходов))"],
  ["K078", r"(?:apply|application|how to get|obtain|подать|оформить|получить|demande de|demander|beantragen|antrag|solicitar|richiesta|申请|办理|التقديم).{0,25}(?:student visa|study visa|study permit|visa|студенческ\w+ виз|виз\w+|visa [ée]tudiant|visum|visa de estudiante|visto|学生签证|留学签证)"],
  ["K081", r"(?:student visa|study visa|study permit|student route|tier 4|f-?1 visa|студенческ\w+ виз\w+|виза студента|виза для (?:учёбы|учебы|обучения)|visa [ée]tudiant|studentenvisum|studienvisum|visa de estudiante|visto (?:per|de) (?:studio|estudante)|留学签证|学生签证|تأشيرة (?:دراسية|الطالب))"],
 ],
 seed=["K077", "K078", "K079", "K080", "K081", "K120"],
 exclude_study=r"(?i)(?:tourist visa|visit visa|green card|citizenship|туристическ\w+ виз|рабочая виза|гражданств|work visa for)",
 exclude=r"tourist visa|visit visa|green card|citizenship|schengen tourist|туристическ\w+ виз|рабочая виза|гражданств|work visa for",
 exclude_note="Туристическая или рабочая виза, гражданство: вне границ точки",
 context=STUDENT + r"|f-?1|i-?20|cas letter|tier 4",
 tool=r"calculator|checker|eligib|quiz|calculat|калькулятор|проверить|tracker|status check|simulat",
 action=r"^\s*(?:apply|renew|book|check status|подать|продлить|записаться)|online portal|official form|личный кабинет|appointment",
 guide=r"^(?:how|what|when|why|which|как|когда|что|почему|comment|c[oó]mo|wie|如何)\b|requirements|список|документы",
 paid=r"(?:agency|consultant|lawyer|adviser|attorney|service|cost|price|fee|help|агентств|консульт|юрист|стоимост|цена|услуг).{0,25}(?:visa|виз|visum|签证)|(?:visa|виз|签证).{0,25}(?:agency|consultant|lawyer|cost|price|fee|агентств|консульт|юрист|стоимост|цена)",
 paid_clusters=["K120"],
 mx=[["C-P16-F · E13", "Чек-лист процедуры по стране и статусу со ссылкой на официальный миграционный орган", "«Открыть официальную процедуру»"],
     ["C-P16-O · E03", "Переход на портал подачи и запись к уполномоченному оператору", "«Перейти к подаче»"],
     ["C-P16-A · R12 · E17", "Передача авторизованному партнёру после проверки полномочий и согласия на передачу данных", "«Связаться с уполномоченным специалистом»"]],
)

SPECS["P17"] = dict(
 title="Сопровождение обучения", branch="Q17 · J08",
 hero_sub="Ход обучения: доступ к учебной среде, запись на компоненты, успеваемость, справка об обучении, задолженность и точечная академическая поддержка.",
 families={"K082": ["Q17.10", "Вход в учебную среду", "I14"], "K083": ["Q17.02b", "Запись на учебный компонент", "I15"], "K084": ["Q17.03", "Учебный прогресс и успеваемость", "I14"],
           "K085": ["Q17.07", "Справка об обучении", "I08"], "K086": ["Q17.05", "Академическая задолженность", "I04"], "P17-K87": ["Q17.08/.09", "Точечная академическая поддержка", "I09"]},
 rules=[
  ["P17-K87", r"(?:tutor(?:ing)?|academic support|study support|thesis (?:help|support)|dissertation help|homework help|репетитор\w* для студент\w+|помощь (?:студент\w+|с курсовой|с дипломом)|курсов\w+ работ\w+ на заказ|aide aux devoirs|soutien scolaire|nachhilfe|clases particulares|ripetizioni|辅导|家教|دروس خصوصية)"],
  ["K086", r"(?:retake|resit|re-sit|failed (?:exam|course|module)|academic probation|academic warning|fail(?:ing)? a class|academic debt|пересдач\w+|академическ\w+ задолженност\w+|rattrapage|redoublement|wiederholungspr[üu]fung|durchgefallen|recuperaci[óo]n|suspender|esame non superato|bocciat|补考|挂科|重修|رسوب)"],
  ["K085", r"(?:enrol(?:l)?ment (?:letter|verification|certificate|confirmation)|proof of enrol(?:l)?ment|certificate of enrol(?:l)?ment|student status (?:letter|certificate)|справка (?:об обучении|с места учёбы|с места учебы)|certificat de scolarit[ée]|immatrikulationsbescheinigung|studienbescheinigung|certificado de matr[íi]cula|certificato di iscrizione|在读证明|在学证明|شهادة قيد)"],
  ["K083", r"(?:course registration|register for (?:classes|courses|modules)|enrol(?:l)?(?:ment)? (?:in|for) (?:a )?(?:course|module|class)|module selection|choose (?:modules|electives)|add drop|запись на (?:курс|дисциплин|занят)|выбор дисциплин|inscription p[ée]dagogique|choix des (?:ue|modules)|pr[üu]fungsanmeldung|belegung|matr[íi]cula de asignaturas|iscrizione (?:agli )?esami|选课|تسجيل المواد)"],
  ["K084", r"(?:\bgpa\b|grades?\b|transcript|academic progress|timetable|class schedule|attendance|study progress|успеваемост\w+|расписание занятий|зачётная книжка|rel[ée]v[ée] de notes|emploi du temps|notenspiegel|stundenplan|calificaciones|horario de clases|orario lezioni|成绩|课表|درجات|الجدول الدراسي)"],
  ["K082", r"(?:student portal|portal login|moodle|blackboard|\blms\b|\bvle\b|student email|student account|личный кабинет студента|вход в (?:личный кабинет|lms)|электронн\w+ (?:дневник|кабинет)|espace [ée]tudiant|mein studium|aula virtual|学生系统|教务系统|بوابة الطالب)"],
 ],
 seed=["K082", "K083", "K084", "K085", "K086"],
 exclude_study=r"(?i)(?:job tutor|tutor job|become a tutor|tutor jobs|tutor salary)",
 exclude=r"job tutor|tutor job|become a tutor|tutor jobs|tutor salary",
 exclude_note="Работа репетитором или иная смежная тема",
 context=STUDENT + r"|gpa|transcript|moodle|blackboard|exam|grade",
 tool=r"calculator|checker|gpa calculator|калькулятор|tracker|planner|generator",
 action=r"^\s*(?:log ?in|sign ?in|register|enrol|apply|request|order|войти|запросить|заказать)|online portal|личный кабинет|login",
 guide=r"^(?:how|what|when|why|which|как|когда|что|почему)\b|meaning|definition",
 paid=r"(?:buy|order|hire|price|cost|paid|service|заказать|купить|цена|стоимость|услуг|prix|preis|precio|prezzo|价格|费用|سعر)",
 paid_clusters=["P17-K87"],
 mx=[["C-P17-F · E01", "Страница правил оценки, контактов и помощи учреждения", "«Открыть правила учреждения»"],
     ["C-P17-O · E03", "Официальный портал, справка об обучении или запись у учреждения", "«Перейти в кабинет учреждения»"],
     ["C-P17-A · E21", "Точечная академическая поддержка по отдельному запросу с зафиксированным результатом (гипотеза)", "«Описать задачу»"]],
)

SPECS["P18"] = dict(
 title="Организация проживания и бытовой поддержки", branch="Q18 · J07 · R13",
 hero_sub="Студенческое жильё, бронирование, страхование, адаптация и поддержка, бытовые сервисы студента.",
 families={"K087": ["Q18.01", "Варианты студенческого жилья", "I02"], "K088": ["Q18.02b", "Бронирование места проживания", "I15"], "K089": ["Q18.04a", "Страхование студента", "I04"],
           "K090": ["Q18.05", "Адаптация и доступность обучения", "I02"], "P18-K91": ["Q18.06/.07", "Бытовые сервисы студента: банк, связь, транспорт", "I02"]},
 rules=[
  ["K088", r"(?:book|booking|reserve|reservation|apply for|application for|забронировать|бронирование|подать заявку на|r[ée]server|buchen|bewerbung f[üu]r|reservar|prenotare|预订|申请).{0,25}(?:student (?:housing|accommodation|dorm|room)|dorm|halls|общежити\w+|студенческ\w+ жиль\w+|logement [ée]tudiant|wohnheim|alojamiento|alloggio|studentato|宿舍|公寓|سكن)"],
  ["K089", r"(?:student (?:health )?insurance|insurance for (?:international )?students|health insurance for students|студенческ\w+ страховк\w+|страховк\w+ (?:для студент\w+|студент\w+)|assurance (?:maladie )?[ée]tudiant|mutuelle [ée]tudiante|studentenversicherung|krankenversicherung (?:f[üu]r )?studenten|seguro (?:m[ée]dico )?(?:para )?estudiantes|assicurazione studenti|\bohic\b|\bisic\b|留学生保险|学生保险|تأمين (?:طلابي|الطلاب))"],
  ["K090", r"(?:disability support|accessibility (?:services|support)|student (?:counselling|counseling|wellbeing|well-being|mental health|support services)|international student support|buddy program|welcome week|поддержк\w+ студент\w+|адаптаци\w+ (?:студент\w+|иностран)|service handicap|accueil des [ée]tudiants|beratung f[üu]r studierende|servicio de atenci[óo]n|supporto agli studenti|学生支持|心理咨询|دعم الطلاب)"],
  ["P18-K91", r"(?:student bank account|open (?:a )?bank account (?:as|for) (?:an )?(?:international )?student|student (?:sim|phone plan|railcard|transport pass|discount card|bus pass)|студенческ\w+ (?:проездной|карт\w+|сим)|semesterticket|abono (?:joven|transporte estudiante)|abbonamento studenti|学生卡|学生优惠|بطاقة طالب)"],
  ["K087", r"(?:student (?:housing|accommodation|dorm|dormitory|residence|apartment|flat|halls)|halls of residence|university (?:housing|accommodation|dorm)|студенческ\w+ (?:общежити\w+|жильё|жилье|квартир\w+)|общежити\w+|cit[ée] universitaire|logement [ée]tudiant|r[ée]sidence universitaire|studentenwohnheim|wohnung (?:f[üu]r )?studenten|alojamiento (?:para )?estudiantes|residencia universitaria|alloggio studenti|studentato|学生公寓|学生宿舍|سكن (?:طلابي|الطلاب|جامعي))"],
 ],
 seed=["K087", "K088", "K089", "K090"],
 exclude_study=r"(?i)(?:hostel|hotel|airbnb|tourist|vacation rental|motel)",
 exclude=r"hostel|hotel|airbnb|tourist|vacation rental|motel",
 exclude_note="Туристическое или гостиничное размещение",
 context=STUDENT + r"|dorm|halls|общежит|insurance|страхов",
 tool=r"calculator|finder|search|compare|checker|map|калькулятор|поиск|подбор|сравнить",
 action=r"^\s*(?:book|reserve|apply|register|забронировать|подать)|online booking|portal",
 guide=r"^(?:how|what|when|why|which|как|когда|что|почему)\b|meaning|guide",
 paid=r"(?:housing|accommodation|apartment|room) (?:agency|agent|service|finder|platform)|rent a room|агентств\w+ по подбор|поиск жиль\w+ (?:за деньги|с агент)",
 paid_clusters=["K087", "K088"],
 mx=[["C-P18-F · E05", "Сравнение вариантов жилья и условий заселения и возврата", "«Сравнить жильё»"],
     ["C-P18-O · E03", "Переход в службу проживания учреждения или к поставщику", "«Открыть службу проживания»"],
     ["C-P18-A · R13 · E22", "Бронирование и подтверждение у проверенного партнёра с единым идентификатором условий", "«Забронировать через партнёра»"]],
)

SPECS["P19"] = dict(
 title="Построение карьерного маршрута", branch="Q19 · J09 · R06",
 hero_sub="Профессия, путь от обучения к работе, стажировка, профессиональный допуск, доход в роли и карьерная консультация.",
 families={"K091": ["Q19.01", "Содержание профессии и роли", "I01"], "K092": ["Q19.06", "Маршрут от обучения к профессии", "I01"], "K093": ["Q19.04", "Стажировка или учебно-трудовое место", "I02"],
           "K094": ["Q19.02a", "Профессиональный допуск и лицензирование", "I04"], "K136": ["Q19.03", "Доход в профессиональной роли", "I01"], "P19-K95": ["Q19.05/.07", "Карьерная консультация", "I09"]},
 rules=[
  ["P19-K95", r"(?:career (?:coach|coaching|counsell?ing|counsell?or|consultant|adviser|advisor|guidance service)|карьерн\w+ (?:консультант|консультаци\w+|коуч\w*)|conseiller (?:en )?orientation professionnelle|bilan de comp[ée]tences|berufsberatung|karriereberatung|orientaci[óo]n laboral|consulente di carriera|职业规划师|职业咨询|مستشار مهني)"],
  ["K094", r"(?:professional (?:licen[cs]e|licensing|registration|accreditation)|licen[cs]ure|become a licensed|bar exam|medical licen[cs]e|teaching (?:licen[cs]e|certificate)|\bqts\b|лицензирован\w+|допуск к профессии|lizenz|approbation|habilitaci[óo]n profesional|abilitazione (?:professionale|alla professione)|执业资格|ترخيص مهني)"],
  ["K093", r"(?:internships?|work placement|placement year|industrial placement|co-?op\b|apprenticeships?|graduate scheme|стажировк\w+|производственная практика|stage (?:en entreprise|[ée]tudiant)|alternance|praktikum|werkstudent|pr[áa]cticas (?:en empresa|curriculares)|tirocinio|实习|تدريب (?:تعاوني|عملي))"],
  ["K092", r"(?:what can i do with (?:a )?(?:\w+ )?degree|jobs? (?:after|with) (?:a )?(?:\w+ )?(?:degree|major)|career (?:path|options|prospects) (?:after|for)|graduate (?:jobs|careers|outcomes|employment)|кем работать после|работа после (?:университета|вуза|колледжа)|d[ée]bouch[ée]s|que faire avec|berufsaussichten|karriere nach (?:dem )?studium|salidas profesionales|sbocchi (?:lavorativi|professionali)|就业前景|毕业后|فرص العمل بعد)"],
  ["K136", r"(?:salary|average pay|how much (?:does|do) .{0,40}(?:earn|make)|earnings|зарплат\w+|сколько зарабатывает|salaire|gehalt|salario|stipendio|薪资|工资|راتب)"],
  ["K091", r"(?:job description|day in the life of|career (?:as|in|path)|what does (?:a|an) \w+(?: \w+)? do|кем работать|описание профессии|fiche m[ée]tier|m[ée]tier d|berufsbild|salida laboral|职业规划|职业发展|مسار وظيفي)"],
 ],
 seed=["K091", "K092", "K093", "K094", "K136"],
 exclude_study=r"(?i)(?:job vacanc|hiring now|jobs near me|resume template|cv template|cover letter template|вакансии)",
 exclude=r"job vacanc|hiring now|jobs near me|resume template|cv template|cover letter template|вакансии|apply for jobs? at",
 exclude_note="Поиск вакансии или шаблон резюме: смежный рынок труда",
 context=STUDENT + r"|career|profession|graduate|major|degree|карьер|профессия|выпускник|salary|зарплат|internship|стажировк|licen",
 tool=r"calculator|quiz|test|finder|checker|calculat|калькулятор|тест|подбор|simulator",
 action=r"^\s*(?:apply|book|register|find|подать|записаться)|online|portal",
 guide=r"^(?:how|what|when|why|which|как|когда|что|почему)\b|meaning",
 paid=r"(?:price|cost|fees?|hire|pay|pricing|session|book|how much|цена|стоимость|сколько стоит|услуг\w+|записаться|prix|preis|precio|prezzo|价格|费用)",
 paid_clusters=["P19-K95"],
 mx=[["C-P19-F · E10", "Сопоставление ролей, программ и навыков по результатам диагностики", "«Построить маршрут»"],
     ["C-P19-O · E03", "Официальные профили профессий, реестры допуска и каталоги стажировок", "«Открыть источник»"],
     ["C-P19-A · R06 · E21", "Ограниченная экспертная сессия с планом перехода (после диагностики)", "«Записаться на разбор маршрута»"]],
)

SPECS["P20"] = dict(
 title="Подготовка и обучение", branch="Q20 · J04 · R08",
 hero_sub="Подготовка к экзаменам: курсы и репетиторы, прошлые варианты, пробные тесты, план подготовки и учебные материалы.",
 families={"K095": ["Q20.04", "Подготовительный курс или репетитор", "I02"], "K096": ["Q20.02b", "Демонстрационные задания и прошлые варианты", "I08"], "K097": ["Q20.03", "Тренажёр и пробный тест", "I07"],
           "K098": ["Q20.05", "План подготовки к экзамену", "I08"], "K099": ["Q20.01", "Учебный материал для конкретной задачи", "I08"]},
 rules=[
  ["K095", r"(?:prep(?:aration)? course|test prep|exam prep|prep classes|(?:sat|act|gre|gmat|ielts|toefl|ucat|lsat|mcat|ege|oge|gaokao|bac|abitur|a-?level|gcse|hsk)\s*(?:prep(?:aration)?|course|tutor(?:ing)?|classes|coaching)|курс\w* подготовки|подготовк\w+ к (?:егэ|огэ|ielts|toefl|экзамен\w+)|репетитор\w* (?:по|для)|cours de pr[ée]paration|pr[ée]pa\b|pr[üu]fungsvorbereitung|vorbereitungskurs|curso de preparaci[óo]n|preparazione (?:al )?(?:test|esame)|备考|培训班|دورة تحضيرية)"],
  ["K096", r"(?:past papers?|sample (?:papers?|questions|tests?)|practice (?:papers|questions)|previous year (?:papers|questions)|mark scheme|answer key|specimen papers?|демо\w* (?:вариант\w*|версия)|прошлых лет|варианты (?:егэ|огэ)|кодификатор|annales|sujets? (?:du )?(?:bac|concours)|probeklausur|altklausuren|ex[áa]menes anteriores|simulacro|prove (?:degli anni )?precedenti|真题|模拟题|نماذج امتحانات)"],
  ["K097", r"(?:practice test|mock (?:test|exam)|test simulator|пробн\w+ (?:тест|экзамен|егэ)|тренаж[её]р (?:егэ|огэ|онлайн|тест\w*|для (?:егэ|огэ))|simulateur|test blanc|[üu]bungstest|test de pr[áa]ctica|test di simulazione|模考|اختبار تجريبي)"],
  ["K098", r"(?:study (?:plan|schedule|timetable)|how to prepare for|how to study for|revision (?:plan|timetable|schedule)|preparation plan|план подготовки|как подготовиться|как готовиться|график подготовки|plan de r[ée]vision|comment pr[ée]parer|lernplan|c[óo]mo prepararse|piano di studio|come prepararsi|复习计划|备考计划|خطة (?:المذاكرة|دراسة))"],
  ["K099", r"(?:study (?:guide|notes|materials?)|revision (?:notes|guide)|lecture notes|cheat sheet|flashcards|учебник\w*|конспект\w*|шпаргалк\w*|учебные материалы|fiches de r[ée]vision|lernmaterial|apuntes|libros de texto|dispense|appunti|复习资料|教材|ملخصات)"],
 ],
 seed=["K095", "K096", "K097", "K098", "K099"],
 exclude_study=r"(?i)(?:tutor job|become a tutor|tutor salary|jobs? for tutors)",
 exclude=r"tutor job|become a tutor|tutor salary|jobs? for tutors",
 exclude_note="Работа репетитором: смежная тема",
 context=r"exam|test|prep|ege|oge|егэ|огэ|\bsat\b|\bact\b|ielts|toefl|gre|gmat|a-?level|gcse|\bbac\b|abitur|gaokao|экзамен|подготов|revision|entrance|admission|студент|ucat|lsat|mcat|course|concours|esame|试|考试|اختبار|" + STUDENT,
 tool=r"practice test|mock (?:test|exam)|simulator|quiz|online test|тренажёр|тренажер|пробный|тест онлайн|simulateur|test blanc",
 action=r"^\s*(?:register|book|enrol|buy|sign up|записаться|купить)|online course",
 guide=r"^(?:how|what|when|why|which|как|когда|что|почему)\b|meaning",
 paid=r"(?:tutor|prep course|coaching|online course|private lessons).{0,20}(?:price|cost|fees?|near me|hire|book)|(?:price|cost|fees?|hire|book).{0,20}(?:tutor|prep course|coaching)|репетитор\w* (?:цена|стоимость)|курсы (?:цена|стоимость)|стоимость курсов",
 paid_clusters=["K095"],
 mx=[["C-P20-F · E09", "Пробное задание и официальные открытые материалы по выбранному экзамену", "«Пройти пробное задание»"],
     ["C-P20-O · E03", "Переход к официальным материалам и демонстрационным вариантам", "«Открыть официальные материалы»"],
     ["C-P20-A · R08 · E20", "Партнёрская программа подготовки с публикуемым объёмом проверки заданий и правилами возврата", "«Выбрать программу подготовки»"]],
)

SPECS["P21"] = dict(
 title="Экспертные консультации", branch="Q21 · J01 · R06",
 hero_sub="Контакты приёма, дни открытых дверей, пробные занятия, независимые консультанты и запись на знакомство с образовательным предложением.",
 families={"K100": ["Q21.01", "Официальный приёмный контакт", "I12"], "K101": ["Q21.02", "День открытых дверей", "I02"], "K102": ["Q21.03", "Пробное занятие", "I02"],
           "K103": ["Q21.04", "Независимый консультант до выбора", "I09"], "K134": ["Q21.05a", "Запись на день знакомства с образовательным предложением", "I15"]},
 rules=[
  ["K134", r"(?:book (?:an? )?(?:open day|campus (?:visit|tour)|visit|tour)|register for (?:an? )?open day|регистрация на день открытых|запись на день открытых|r[ée]server (?:une )?(?:visite|jpo)|anmeldung (?:zum )?tag der offenen|reservar visita|prenota(?:re)? (?:open day|visita)|预约参观|预约开放日)"],
  ["K103", r"(?:education(?:al)? (?:consultant|consultancy|agency|agent|adviser|advisor|counsel+or)|study abroad (?:agency|agent|consultant)|admissions? consult(?:ant|ing)|college (?:counsel+or|consultant|admissions consult)|консультант по (?:образован|поступлен)|образовательн\w+ (?:консультант|агентств\w+)|агентств\w+ по (?:обучени\w+ за рубежом|поступлени\w+)|conseiller d'orientation|agence (?:d'[ée]tudes|[ée]tudes [àa] l'[ée]tranger)|bildungsberater|agentur f[üu]r auslandsstudium|asesor educativo|agencia (?:de estudios|para estudiar)|consulente (?:dello studio|educativo)|agenzia studi all'estero|留学中介|留学咨询|مستشار تعليمي|استشارات (?:تعليمية|دراسية))"],
  ["K102", r"(?:trial (?:lesson|class)|taster (?:day|session|lecture|course)|sample (?:class|lecture)|пробн\w+ (?:занят\w+|урок\w*)|открыт\w+ урок|cours d'essai|s[ée]ance d[ée]couverte|probestudium|schnupper(?:tag|vorlesung)|clase de prueba|lezione di prova|试听课|体验课|حصة تجريبية)"],
  ["K101", r"(?:open days?|open house|campus visit|virtual tour|visit day|день открытых дверей|дни открытых дверей|journ[ée]e portes ouvertes|tag der offenen t[üu]r|jornada de puertas abiertas|giornata (?:di )?orientamento|开放日|校园开放日|يوم مفتوح)"],
  ["K100", r"(?:admissions? (?:office|contact|email|phone|team|enquir\w+|number|telephone)|contact (?:the )?admissions|приёмная комиссия|приемная комиссия|контакты приёмной|телефон приёмной комиссии|service des admissions|contact (?:scolarit[ée]|admission)|zulassungsstelle|oficina de admisiones|segreteria studenti|招生办|招生办公室|مكتب القبول)"],
 ],
 seed=["K100", "K101", "K102", "K103", "K134"],
 exclude_study=r"(?i)(?:open source|open banking|dentist|clinic|hospital|hotel)",
 exclude=r"open source|open banking|dentist|clinic|hospital|hotel",
 exclude_note="Смежная тема вне образовательных контактов",
 context=STUDENT + r"|admission|консульт|приём|приём",
 tool=r"calculator|finder|search|quiz|checker|virtual tour|калькулятор|поиск",
 action=r"^\s*(?:book|register|apply|contact|sign up|записаться|зарегистрироваться)|online booking|booking form",
 guide=r"^(?:how|what|when|why|which|как|когда|что|почему)\b|meaning",
 paid=r"price|cost|fees?|hire|pay|pricing|cheap|how much|цена|стоимость|сколько стоит|услуг\w+|tarif|prix|preis|kosten|precio|prezzo|价格|费用|سعر|تكلفة",
 paid_clusters=["K103"],
 mx=[["C-P21-F · E01", "Проверка материалов и формулировка вопроса к приёмной комиссии", "«Сформулировать вопрос»"],
     ["C-P21-O · E18", "Запись на день открытых дверей и контакт официальной приёмной", "«Записаться на знакомство»"],
     ["C-P21-A · R06 · E21", "Фиксированная консультация с письменным итогом и объёмом работ", "«Заказать консультацию»"]],
)

SPECS["P22"] = dict(
 title="Сопровождение перевода и смены программы", branch="Q22 · J09 · R14",
 hero_sub="Перевод между вузами, смена формата, перерыв, восстановление, перезачёт кредитов, прекращение обучения и требования к завершению.",
 families={"K104": ["Q22.01a", "Межвузовский перевод", "I01"], "K105": ["Q22.02", "Смена формата обучения", "I04"], "K106": ["Q22.03", "Перерыв в обучении", "I04"],
           "K107": ["Q22.10", "Восстановление обучения", "I04"], "K108": ["Q22.12", "Перенос кредитов при переводе", "I04"], "K109": ["Q22.16", "Прекращение обучения по заявлению", "I15"],
           "K110": ["Q22.05a", "Требования завершения программы", "I04"]},
 rules=[
  ["K108", r"(?:credit transfer|transfer (?:of )?credits?|transferring credits|ects (?:transfer|conversion)|credit (?:recognition|equivalen\w+)|advanced standing|recognition of prior learning|перезач[её]т\w*|перезачесть|зач[её]т дисциплин|reconnaissance des cr[ée]dits|[ée]quivalence des cr[ée]dits|anrechnung (?:von )?(?:studienleistungen|leistungen|credits)|convalidaci[óo]n (?:de asignaturas|de cr[ée]ditos)|riconoscimento (?:dei )?crediti|学分转换|学分互认|نقل (?:الساعات|الاعتمادات))"],
  ["K109", r"(?:withdraw(?:al)? (?:from|my) (?:university|college|course|program|programme|studies|enrol(?:l)?ment)|drop out|dropping out|quit (?:university|college)|leave university|отчислени\w+ по собственному|отчислиться|академическ\w+ отчислени\w+|abandonner (?:ses )?[ée]tudes|se d[ée]sinscrire|exmatrikulation|studienabbruch|abandono de estudios|baja (?:voluntaria|en la universidad)|ritiro dagli studi|rinuncia agli studi|退学|办理退学|انسحاب من الجامعة)"],
  ["K107", r"(?:reinstat(?:e|ement)|readmission|re-?enrol(?:l)?|return to (?:university|college|school) after|go back to (?:university|college)|восстановление (?:в вузе|в университете|на учёбу|студента)|восстановиться (?:в|на)|r[ée]int[ée]gration|r[ée]inscription apr[èe]s|wiedereinschreibung|wiederaufnahme des studiums|reincorporaci[óo]n|reingreso|riammissione|ripresa degli studi|复学|恢复学籍|إعادة قيد)"],
  ["K106", r"(?:leave of absence|deferr?(?:al|ing|ed) (?:admission|enrol(?:l)?ment|entry|offer|my place)|defer (?:a |my )?(?:place|offer)|suspend (?:my )?studies|take a break from (?:university|college|studies)|academic leave|академическ\w+ отпуск|годичный перерыв|cong[ée] (?:d'[ée]tudes|sabbatique [ée]tudiant)|ann[ée]e de c[ée]sure|urlaubssemester|beurlaubung|reserva de matr[íi]cula|licencia (?:estudiantil|acad[ée]mica)|aplazamiento|aspettativa|sospensione degli studi|休学|保留学籍|إجازة (?:دراسية|أكاديمية)|تأجيل (?:القبول|الدراسة))"],
  ["K110", r"(?:graduation (?:requirements|checklist|audit|application|deadline)|degree requirements|requirements to graduate|credits to graduate|completion requirements|требования к выпускник\w+|допуск к (?:защите|госэкзамен\w+)|conditions d'obtention du dipl[ôo]me|cr[ée]dits pour valider|abschlussvoraussetzungen|voraussetzungen f[üu]r den abschluss|requisitos de graduaci[óo]n|requisiti di laurea|毕业要求|毕业条件|شروط التخرج)"],
  ["K105", r"(?:change (?:of )?(?:study )?(?:mode|format|major|course|programme|program)|switch(?:ing)? (?:to )?(?:part-?time|full-?time|online|major)|part-?time to full-?time|смен\w+ (?:формы обучения|направления|специальности|факультета)|перевод на (?:заочн|очн|дистанц)|changement de fili[èe]re|r[ée]orientation|studiengangwechsel|fachwechsel|cambio de (?:carrera|grado|titulaci[óo]n)|cambio di (?:corso|facolt[àa])|转专业|换专业|تغيير (?:التخصص|الكلية))"],
  ["K104", r"(?:transfer (?:to|between|from)? ?(?:another |a different )?(?:university|college|uni)\b|transfer (?:student|admission|application)|transferring (?:universities|colleges|schools)|university transfer|перевод (?:в другой|из|между) (?:вуз|университет|колледж)|перевестись (?:в|на)|перевод студент\w+|transfert (?:universitaire|d'universit[ée])|universit[äa]tswechsel|hochschulwechsel|traslado (?:de universidad|universitario)|cambio de universidad|trasferimento (?:universitario|ad altra universit[àa])|转学|转校|转入|انتقال (?:جامعي|بين الجامعات))"],
 ],
 seed=["K104", "K105", "K106", "K107", "K108", "K109", "K110"],
 exclude_study=r"(?i)(?:bank transfer|wire transfer|money transfer|airport transfer|transfer window|football|ownership transfer)",
 exclude=r"bank transfer|wire transfer|money transfer|airport transfer|transfer window|football|ownership transfer",
 exclude_note="Денежный перевод или иной перевод вне образования",
 context=STUDENT,
 tool=r"calculator|checker|equivalen|converter|calculat|калькулятор|проверить|simulat",
 action=r"^\s*(?:apply|request|submit|withdraw|подать|запросить)|online form|portal",
 guide=r"^(?:how|what|when|why|which|как|когда|что|почему)\b|meaning|requirements",
 paid="",
 paid_clusters=[],
 mx=[["C-P22-F · E13", "Чек-лист переноса: академическая выписка, правила принимающей стороны, вопросы к приёмной", "«Подготовить перевод»"],
     ["C-P22-O · E03", "Регламент координатора перевода у принимающего учреждения", "«Открыть регламент»"],
     ["C-P22-A · R14 · E21", "Матрица сопоставления дисциплин и ручная сверка планов (волна 2, решение принимает учреждение)", "«Заказать сверку программ»"]],
)

SPECS["P23"] = dict(
 title="Проверка авторского эссе, мотивационного письма или портфолио", branch="Q11 · J05 · R04",
 hero_sub="Эссе, мотивационные письма и портфолио для заявки: подготовка текста, его проверка и обратная связь.",
 families={"K049": ["Q11.04", "Письмо, эссе или портфолио для заявки", "I08"], "K118": ["Q11.04", "Проверка или обратная связь по авторским материалам", "I09"]},
 rules=[
  ["K118", r"(?:(?:personal statement|statement of purpose|motivation(?:al)? letter|admission essay|college essay|application essay|common app|supplemental essay|мотивационн\w+ письм\w+|эссе|lettre de motivation|motivationsschreiben|carta de motivaci[óo]n|lettera motivazionale|个人陈述|文书|portfolio).{0,30}(?:review|proofread|edit(?:ing|or)?|feedback|critique|check|improve|correct|рецензи\w+|проверк\w+|редактур\w+|вычитк\w+|исправ\w+|relecture|correction|korrektur|lektorat|revisi[óo]n|correzione|revisione|修改|润色|审阅|مراجعة|تدقيق)|(?:review|proofread|edit(?:ing|or)?|feedback|critique|check|improve|correct|рецензи\w+|проверк\w+|редактур\w+|вычитк\w+|relecture|korrektur|lektorat|revisi[óo]n|correzione|修改|润色|审阅|مراجعة|تدقيق).{0,30}(?:personal statement|statement of purpose|motivation(?:al)? letter|admission essay|college essay|application essay|common app|supplemental essay|мотивационн\w+ письм\w+|эссе|lettre de motivation|motivationsschreiben|carta de motivaci[óo]n|lettera motivazionale|个人陈述|文书|portfolio))"],
  ["K049", r"(?:personal statement|statement of purpose|motivation(?:al)? letter|letter of motivation|admission essay|college essay|application essay|common app essay|supplemental essay|ucas personal statement|портфолио для поступлен\w+|мотивационн\w+ письм\w+|эссе (?:для поступлен\w+|в вуз)|lettre de motivation|projet motiv[ée]|motivationsschreiben|carta de motivaci[óo]n|lettera motivazionale|个人陈述|动机信|文书|خطاب الدافع|بيان شخصي)"],
 ],
 seed=["K049", "K118"],
 exclude_study=r"(?i)(?:resume|\bcv\b|job application|cover letter for (?:a )?job|scholarship|грант|стипенд|visa|виза)",
 exclude=r"resume|\bcv\b|job application|cover letter for (?:a )?job|scholarship|грант|стипенд|visa|виза",
 exclude_note="Резюме, стипендиальное эссе, визовое письмо: вне границ точки",
 context=STUDENT + r"|essay|statement|motivation|эссе|мотивац|portfolio|портфолио|common app",
 tool=r"checker|grader|ai (?:review|checker|feedback)|online (?:review|checker)|free (?:review|checker)|проверить онлайн|онлайн проверк\w+",
 action=r"^\s*(?:write|submit|upload|order|написать|заказать)|online submission",
 guide=r"^(?:how|what|when|why|which|как|когда|что|почему)\b|example|sample|template|пример|образец|шаблон",
 paid=r"service|services|pay|paid|price|cost|hire|professional|expert|buy|order|заказать|услуг\w+|цена|стоимость|prix|preis|precio|prezzo|付费|价格|多少钱",
 paid_clusters=["K118"],
 mx=[["C-P23-F · E13", "Критерии, формат и чек-лист структуры для авторского черновика", "«Проверить структуру»"],
     ["C-P23-O · E01", "Правила приёмной организации к авторскому тексту и допустимой помощи", "«Открыть правила»"],
     ["C-P23-A · R04 · E12", "Загрузка черновика после оплаты, один раунд проверки с нормой объёма и списком приоритетных исправлений", "«Загрузить черновик на проверку»"]],
)

SPECS["P24"] = dict(
 title="Проверка заявки на финансирование", branch="Q15 · J04 · R11",
 hero_sub="Заявка на стипендию, грант или помощь: подача, оформление, чек-лист и платная проверка пакета под один фонд.",
 families={"K075": ["Q15.04", "Заявка на финансирование и её проверка", "I08"], "K119": ["Q15.04", "Помощь с оформлением заявки на финансирование", "I09"]},
 rules=[
  ["K119", r"(?:scholarship (?:application|essay|proposal) (?:review|help|service|consult\w+|editing|coach\w*)|(?:review|help|check|edit\w*|proofread) (?:my |with )?(?:scholarship|grant|funding) (?:application|essay|proposal)|помощь (?:с|в) (?:заявк\w+ на (?:грант|стипенд\w+)|оформлени\w+ грант\w+)|проверк\w+ (?:заявк\w+|грантов\w+)|aide (?:pour )?(?:dossier|demande) de bourse|hilfe (?:bei|beim) stipendienantrag|ayuda (?:con )?(?:solicitud de )?beca|aiuto domanda borsa|奖学金文书修改|مساعدة (?:في )?منحة)"],
  ["K075", r"(?:scholarship application|apply for (?:a )?(?:scholarship|grant|bursary|funding|financial aid)|fafsa application|css profile|funding application|grant application (?:form|process)|как подать заявку на (?:стипенд|грант)|заявка на (?:стипенд|грант)|demande de bourse|dossier de bourse|stipendienantrag|bewerbung (?:um|f[üu]r) (?:ein )?stipendium|solicitud de beca|domanda di borsa|奖学金申请|申请奖学金|طلب منحة)"],
 ],
 seed=["K075", "K119"],
 exclude_study=r"(?i)(?:small business|home improvement|nonprofit|non-profit|research grant|mortgage|loan application)",
 exclude=r"small business|home improvement|nonprofit|non-profit|research grant|mortgage|loan application",
 exclude_note="Бизнес-гранты и иные неучебные заявки",
 context=r"student|study|college|university|school|education|scholarship|tuition|bursary|стипенд|студент|вуз|обуч|учеб|bourse|[ée]tudiant|stipendium|studium|beca|estudi|borsa|studen|奖学金|学生|منحة|طالب|fafsa|css profile",
 tool=r"checklist|checker|eligibility checker|calculator|чек-лист|калькулятор|проверить онлайн",
 action=r"^\s*(?:apply|submit|open|fill|подать|оформить|отправить)|online portal|application portal|form online",
 guide=r"^(?:how|what|when|why|which|как|когда|что|почему|comment|c[oó]mo|wie)\b|meaning|example|sample",
 paid=r"(?:service|services|consult\w+|coach\w*|editing|review|paid|price|cost|hire|помощь|услуг\w+|цена|стоимость)",
 paid_clusters=["K119"],
 mx=[["C-P24-F · E13", "Чек-лист заявки под конкретный фонд по официальным инструкциям", "«Проверить готовность заявки»"],
     ["C-P24-O · E03", "Официальная страница подачи у фонда или стипендиального офиса", "«Открыть официальную заявку»"],
     ["C-P24-A · R11 · E12", "Структурная проверка пакета под один фонд, эксперт сверяет доказательства и спорные правила", "«Загрузить пакет на проверку»"]],
)

SPECS["P25"] = dict(
 title="Перевод, заверение и доставка документов", branch="Q11/Q13 · J05 · R09",
 hero_sub="Заверение документов, переводы для подачи, заверенный перевод с легализацией квалификации и доставка пакета.",
 families={"K051": ["Q11.13", "Заверение документа для подачи", "I08"], "K052": ["Q11.14", "Перевод документа для подачи", "I08"], "K141": ["Q13.16", "Заверенный перевод и легализация квалификации", "I08"],
           "P25-K142": ["Q11.12", "Доставка документов в учреждение", "I02"]},
 rules=[
  ["K141", r"(?:translation.{0,25}(?:and|&|with).{0,12}(?:apostille|legali[sz]ation|notar\w+)|(?:apostille|legali[sz]ation|notar\w+).{0,25}(?:and|&|with).{0,12}translation|перевод (?:с|и) (?:нотариальн\w+|апостил\w+|легализаци\w+)|нотариальн\w+ перевод|apostille et traduction|traduction l[ée]galis[ée]e|beglaubigte [üu]bersetzung mit apostille|traducci[óo]n apostillada|traduzione apostillata|翻译公证|翻译认证|ترجمة موثقة)"],
  ["K052", r"(?:certified translation|sworn translation|official translation|translation of (?:documents?|diploma|transcripts?|certificates?)|translate (?:my )?(?:diploma|degree|transcript|documents?)|translated (?:diploma|transcript)|перевод (?:диплом\w*|документ\w+|аттестат\w*|справк\w+|транскрипт\w*)|заверенный перевод|traduction (?:assermenté[e]?|certifi[ée]e|jur[ée]e|de dipl[ôo]me|de documents)|beglaubigte [üu]bersetzung|[üu]bersetzung (?:von )?(?:zeugnis|diplom|dokumenten)|traducci[óo]n (?:jurada|oficial|certificada|de (?:t[íi]tulo|diploma|documentos))|traduzione (?:giurata|asseverata|certificata|di (?:diploma|documenti))|证件翻译|学历翻译|成绩单翻译|ترجمة (?:معتمدة|شهادة|وثائق))"],
  ["P25-K142", r"(?:send (?:documents?|transcripts?|diploma) (?:to|by) (?:university|post|courier|mail)|courier(?: service)? for (?:documents|application)|ship (?:transcripts|documents)|transcript delivery|отправить документы (?:в вуз|почтой|курьером)|доставка документов|envoyer (?:ses )?documents (?:[àa]|par)|dokumente (?:per post )?senden|enviar documentos (?:a la universidad|por correo)|inviare (?:i )?documenti (?:all'universit[àa]|per posta)|寄送材料|邮寄材料|شحن (?:الوثائق|المستندات))"],
  ["K051", r"(?:apostille|notariz(?:e|ed|ation)|notary|legali[sz]ation|certified copy|attestation of (?:documents?|diploma)|authenticat(?:e|ion) (?:of )?(?:documents?|diploma|degree)|attested (?:copy|degree)|нотариальн\w+|апостил\w+|легализаци\w+|заверени\w+ (?:документ\w+|копи\w+|диплом\w*)|l[ée]galisation|copie certifi[ée]e conforme|beglaubigung|beglaubigte kopie|apostilla|legalizaci[óo]n|compulsa|legalizzazione|copia conforme|公证|认证|海牙认证|توثيق|تصديق|أبوستيل)"],
 ],
 seed=["K051", "K052", "K141"],
 exclude_study=r"(?i)(?:photovolt|instalaci|недвижим|перепланиров|оружи|birth certificate|marriage|power of attorney|real estate|business registration|свидетельство о (?:рождении|браке)|доверенност)",
 exclude=r"photovolt|instalaci|недвижим|перепланиров|оружи|birth certificate|marriage|power of attorney|real estate|business registration|свидетельство о (?:рождении|браке)|доверенност",
 exclude_note="Документы вне образовательной подачи (семейные, имущественные, корпоративные)",
 context=STUDENT + r"|diploma|degree|transcript|certificate|document|диплом|аттестат|документ|справк|dipl[ôo]me|zeugnis|t[íi]tulo|学历|毕业证|شهادة|ucas|common app",
 tool=r"calculator|checker|quote|instant quote|калькулятор|расчёт стоимости|расчет стоимости",
 action=r"^\s*(?:order|get|request|book|send|заказать|получить|отправить)|online order|upload",
 guide=r"^(?:how|what|when|why|which|who|как|когда|что|почему|кто)\b|requirements|meaning",
 paid=r"price|cost|how much|fee|order|service|agency|bureau|online|near me|цена|стоимость|сколько стоит|заказать|бюро|услуг\w+|prix|tarif|preis|kosten|precio|prezzo|多少钱|价格|费用|سعر|تكلفة",
 paid_clusters=["K051", "K052", "K141", "P25-K142"],
 mx=[["C-P25-F · E01", "Кто вправе подготовить допустимый документ у принимающего учреждения: перечень исполнителей и требований", "«Узнать, какой документ нужен»"],
     ["C-P25-O · E03", "Официальный перечень переводчиков и органов заверения у учреждения", "«Открыть перечень исполнителей»"],
     ["C-P25-A · R09 · E22", "Бронирование у партнёра с согласием на передачу данных и отслеживанием у партнёра", "«Заказать перевод у партнёра»"]],
)

SPECS["P26"] = dict(
 title="Контроль обязательных действий по нескольким заявкам", branch="Q11 · J05 · R05",
 hero_sub="Статус и сроки по нескольким заявкам: трекеры, календари, отслеживание решений и обязательных действий.",
 families={"K053": ["Q11.07a", "Статус подачи по нескольким заявлениям", "I14"], "K121": ["Q11.02", "Отслеживание действий и сроков по нескольким заявкам", "I13"]},
 rules=[
  ["K121", r"(?:application (?:deadlines?|calendar|tracker spreadsheet|checklist|planner|timeline)|college application (?:tracker|spreadsheet|planner)|multiple applications|apply to multiple|сроки подачи документов (?:в несколько|по вузам)|календарь поступления|таблица поступления|отслеживание (?:заявок|поступлени\w+)|calendrier (?:des candidatures|parcoursup)|dates (?:limites )?(?:de )?candidature|bewerbungsfristen (?:[üu]bersicht|kalender)|calendario de (?:admisi[óo]n|solicitudes)|fechas l[íi]mite (?:de )?(?:admisi[óo]n|solicitud)|scadenze (?:iscrizioni|domande)|申请时间表|申请截止日期|مواعيد التقديم)"],
  ["K053", r"(?:application status|check (?:my )?application|track (?:my )?application|application (?:tracker|portal|login|decision)|ucas track|where is my application|статус заявлени\w+|статус подачи|проверить статус|мои заявлени\w+|suivi (?:de )?(?:ma )?(?:candidature|dossier)|statut de (?:ma )?candidature|bewerbungsstatus|stand (?:der|meiner) bewerbung|estado de (?:mi )?solicitud|stato (?:della )?(?:mia )?(?:domanda|candidatura)|申请状态|查询申请|حالة (?:الطلب|التقديم))"],
 ],
 seed=["K053", "K121"],
 exclude_study=r"(?i)(?:job application|visa application|loan application|passport|credit card|mortgage|insurance claim|vacancy|вакансия|виза)",
 exclude=r"job application|visa application|loan application|passport|credit card|mortgage|insurance claim|vacancy|вакансия|виза",
 exclude_note="Работа, виза, кредит и иные заявки вне образовательной подачи",
 context=STUDENT + r"|ucas|common app|parcoursup|поступлен|admission|applicant",
 tool=r"tracker|planner|calendar|spreadsheet|template|checklist|трекер|таблица|календарь|шаблон",
 action=r"^\s*(?:check|track|log ?in|view|проверить|войти)|portal|login|личный кабинет",
 guide=r"^(?:how|what|when|why|which|как|когда|что|почему)\b|meaning",
 paid="",
 paid_clusters=[],
 mx=[["C-P26-F · E13", "Календарь и задачи по каждой заявке с источником срока и версией", "«Собрать календарь заявок»"],
     ["C-P26-O · E15", "Уведомления о сроках и изменении статусов по подписке", "«Включить напоминания»"],
     ["C-P26-A · E23", "Сезонная доска с источниками, версиями и эскалациями (сезонный пилот после ручной проверки источников)", "«Открыть сезонную доску»"]],
)

def build(code, s):
    sv = SERV[code]
    cfg = {
        "code": code, "title": s["title"], "date": "30 ноября 2026 года", "iso_date": "2026-11-30", "branch": s["branch"], "hero_sub": s["hero_sub"],
        "families": s["families"], "seed_families": s["seed"], "rules": s["rules"],
        "exclude_study": s["exclude_study"], "exclude": s["exclude"], "exclude_note": s["exclude_note"], "context": s["context"],
        "tool": s["tool"], "action": s["action"], "guide": s["guide"], "paid": s["paid"], "paid_clusters": s["paid_clusters"],
        "scope": (f"{code} · {sv['SERVICE_NAME']}. Оценка гипотезы в каталоге v4: {sv['ASSESSMENT']}. Самостоятельный путь пользователя: {sv['SELF_SERVICE']}. "
                  f"Триггер делегирования: {sv['DELEGATION_TRIGGER']}. Платный результат по гипотезе: {sv['PAID_VALUE']}. Конкурент из бесплатных: {sv['FREE_COMPETITOR']}."),
        "recommendation": (f"Строить бесплатный вход и официальный переход ({sv['SELF_SERVICE'].lower()}), а платное предложение показывать только после полезного результата и при наличии триггера: {sv['DELEGATION_TRIGGER'].lower()}. "
                           f"Гипотеза каталога: {sv['PAID_VALUE'].lower()}; исполнение — {sv['FULFILMENT'].lower()}."),
        "method_note": ("Разметка v4 (query_labels) при пересборке базы из первоисточников не воспроизведена: закрытые правила классификатора недоступны. Отбор выполнен лексическими правилами точки (spec.json) "
                        "и пошаговой адъюдикацией; число кандидатов может отличаться от прежнего среза и оценивается как нижняя граница по языкам, для которых правила составлены. "
                        "Публичные страницы прочитаны автоматически (первый экран, без входа, форм и оплаты); многошаговые сценарии и независимая ручная проверка не проводились."),
        "levels_note": ("D1 означает справку о задаче. D2 означает запрос на инструмент или переход к действию. D3 присваивается только явному запросу платной помощи или специалиста. "
                        "Объявленная цена, наблюдавшееся оформление, покупка и прибыльность — самостоятельные факты."),
        "caveats": [f"Риск из каталога v4: {sv['RISK']}.",
                    "Поисковый спрос на справку не равен готовности платить; D3 в корпусе редок и требует отдельной проверки по каждому проекту.",
                    "Часть сайтов не открылась автоматическому браузеру: статус «ограничен доступ» не означает отсутствие сервиса."],
        "mx_routes": s["mx"],
        "free_value": sv["SELF_SERVICE"] + ".",
        "paid_value": f"{sv['PAID_VALUE']}. Для эксперимента учитывать отдельно показ предложения, открытие оформления, оплаченный заказ и время исполнителя.",
        "review_ontology": "Онтологическая проверка разделила классы задач: справка, инструмент, официальное действие и платная помощь. Исключающие правила убирают смежные предметы (см. exclude в spec.json).",
        "review_commercial": f"Коммерческая проверка: бесплатный конкурент — {sv['FREE_COMPETITOR'].lower()}. Спрос на справку не приравнивается к готовности платить. Цена на витрине и факт оплаты установлены не были.",
        "failures": [f"Бесплатные официальные и открытые сервисы закрывают задачу полностью ({sv['FREE_COMPETITOR'].lower()}).",
                     f"Ответственность и риск: {sv['RISK'].lower()}.",
                     f"Стоимость исполнения ({sv['FULFILMENT'].lower()}) при органическом трафике может превысить готовность платить."],
    }
    d = ROOT / code
    d.mkdir(exist_ok=True)
    (d / "spec.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")

if __name__ == "__main__":
    import re
    for code, s in SPECS.items():
        for _, pat in s["rules"]:
            re.compile(pat.replace(r"\p{L}", "x"))  # проверка синтаксиса (Python-диалект)
        build(code, s)
        print(code, "ok", len(s["rules"]), "rules")
