"""Спецификация P01 только для добавки по новым выгрузкам (правила отбора четырёх стартовых семейств)."""
import specs_src as s
STUD = s.STUDENT + r"|career|caree?r|profession|профес|карьер|major|degree|job|работ"
s.SPECS["P01"] = dict(
 title="Диагностика и образовательный маршрут", branch="Q01 · J01 · R06",
 hero_sub="Диагностика интересов, выбор направления, запасной маршрут и следующий шаг.",
 families={"K001": ["Q01.02", "Диагностика интересов, склонностей и способностей", "I07"], "K002": ["Q01.05", "Связь роли с образованием и индивидуальный маршрут", "I01"],
           "K003": ["Q01.07", "Запасной маршрут после отказа или срыва плана", "I01"], "K137": ["Q01.06", "Что делать дальше в своей образовательной ситуации", "I01"]},
 rules=[
  ["K003", r"(?:plan b\b|backup plan|alternatives? (?:to|if)|what if i (?:don't|do not|didn't) get in|didn'?t get into|rejected from|what to do after (?:rejection|failing|being rejected)|не поступил|что делать если не поступил|[ée]chec parcoursup|que faire si je n'ai pas|nicht angenommen|no me admitieron|落榜怎么办|ماذا أفعل إذا لم)"],
  ["K137", r"(?:what (?:should|do) i do next|next steps? after|что делать после|что делать дальше|que faire apr[èe]s|was tun nach|qu[ée] hacer despu[ée]s|cosa fare dopo)"],
  ["K001", r"(?:(?:career|vocational|interest|aptitude|personality|strengths?|job|major) (?:test|quiz|assessment|inventory|finder|matcher|selector)|what career is right for me|career (?:matching|match)|профориентационн\w+ тест|тест на профориентацию|тест (?:на|для) выбор\w* професси\w+|test d'orientation|test (?:vocacional|de orientaci[óo]n|di orientamento)|berufstest|interessentest|eignungstest|berufsorientierung test|职业测试|职业兴趣测试|选专业测试|اختبار (?:ميول|توجيه) مهني)"],
  ["K002", r"(?:what (?:to|should i) study|what major (?:should|to)|how to choose (?:a )?(?:major|career|college major)|choose (?:a )?major|best major for|what degree (?:for|do i need)|careers? for (?:my|me|introverts)|как выбрать професси\w+|кем стать|choisir (?:ses|mes) [ée]tudes|was soll ich studieren|qu[ée] estudiar|cosa studiare|选专业|学什么专业|ماذا أدرس)"],
 ],
 seed=["K001", "K002", "K003", "K137"],
 exclude_study=r"(?i)(?:job vacanc|hiring now|jobs near me|resume template|cv template|вакансии|personality disorder|clinical|diagnos(?:is|tic) (?:of|for) (?:adhd|autism))",
 exclude=r"job vacanc|hiring now|jobs near me|resume template|cv template|вакансии|personality disorder|clinical|diagnos\w+ (?:of|for) (?:adhd|autism)",
 exclude_note="Вакансии, клинические тесты: вне границ P01",
 context=STUD, tool=r"test|quiz|assessment|finder|matcher|тест|quiz", action=r"^\s*(?:take|start|find|пройти|начать)", guide=r"^(?:how|what|when|why|which|как|когда|что|почему)\b|meaning",
 paid=r"(?:price|cost|fees?|pay|paid|counsel\w*|coach\w*|consultant|консультац\w+|стоимость|цена)", paid_clusters=["K001", "K002"],
 mx=[["C-P01-F · E10", "Диагностическая проба с открытым результатом", "«Пройти пробу»"], ["C-P01-A · R06 · E21", "Разбор маршрута с экспертом после пробы", "«Заказать разбор»"], ["C-P01-C · E20", "Прямой коммерческий вход", "«Заказать отчёт»"]],
)
s.build("P01", s.SPECS["P01"])
print("P01 spec written")
