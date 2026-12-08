"""Собирает research/tutor-deep/m_deep_tutor.py из блоков m_deep.py (раскладка и рендер) и данных репетиторов."""
import re
src = open("/home/user/max/research/ontology-v4/m_deep.py").read().split("\n")
helpers = "\n".join(src[39:111])        # COLS ... leaves_of
code_text = "\n".join(src[168:173])
render = "\n".join(src[173:232])
def sub(s, old, new):
    assert s.count(old) == 1, old[:60]
    return s.replace(old, new)
helpers = sub(helpers, '("Объект спроса", 138), ("Формулировка задачи", 236), ("Тема, число фраз, страны", 300)',
              '("Объект (вывод)", 138), ("Формулировка задачи (PDF)", 236), ("Тема: контексты и примеры корпуса", 300)')
# --- render: тексты шапки и подвала
i0 = render.index("    notes = ["); i1 = render.index("    foot = [")
render = render[:i0] + "    notes = NOTES\n" + render[i1:]
i0 = render.index("    sub = "); i1 = render.index("    for a, b, t, col in [")
render = render[:i0] + "    sub = SUB\n    hdr = HDR\n" + render[i1:]
render = sub(render, '"ДЕРЕВО ОНТОЛОГИИ"', '"ДЕРЕВО ОНТОЛОГИИ СПРОСА"')
render = sub(render, '"СПРОС: ЧТО ИМЕННО ИЩУТ (измерено, маршрут «интент»)"', '"СПРОС: ЧТО ИЩУТ (из PDF онтологии v1.0; построчных данных нет)"')
render = sub(render, '"ЦЕННОСТИ И РЕАЛИЗАЦИЯ В КАБИНЕТЕ (разметка автора)"', '"ЦЕННОСТИ И РЕАЛИЗАЦИЯ В КАБИНЕТЕ (разметка автора, не проверена)"')
render = sub(render, "Версия 4.0 · 07.12.2026 · глубокая карта, без сокращений текста", "Версия 1.0 · 08.12.2026 · репетиторы и персональное обучение")
render = render.replace("def render(domains, fname_svg, fname_html=None):\n", "def render(domains, fname_svg, fname_html=None):\n    global HDR\n", 1) if False else render
open("/home/user/max/research/tutor-deep/_helpers.txt", "w").write(helpers)
open("/home/user/max/research/tutor-deep/_code_text.txt", "w").write(code_text)
open("/home/user/max/research/tutor-deep/_render.txt", "w").write(render)
print(len(helpers), len(code_text), len(render))
