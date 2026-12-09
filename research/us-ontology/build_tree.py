"""Сборка единого дерева v2.0: ветви v1.1 (US01–US23, без изменений) + новые ветви US24–US28."""
import json, sys
from tree_new import NEW_BRANCHES, OUT_OUTCOMES

def build(v11_path):
    old = json.load(open(v11_path, encoding="utf-8"))
    tree = []
    for b in old:
        groups = []
        for g in b["groups"]:
            groups.append(dict(title=g, leaves=[l["code"] for l in b["leaves"] if l["group"] == g]))
        tree.append(dict(code=b["code"], title=b["title"], origin="v1.1", intro=b["intro"], notes=b["notes"],
                         groups=groups, leaves={l["code"]: dict(title=l["title"], spec=l["spec"], v11_examples=l["examples"]) for l in b["leaves"]}))
    for b in NEW_BRANCHES:
        tree.append(dict(code=b["code"], title=b["title"], origin="v2.0", intro=b["intro"], notes=b["notes"],
                         groups=[dict(title=t, leaves=ls) for t, ls in b["groups"]],
                         leaves={k: dict(title=v[0], spec=v[1], v11_examples=[]) for k, v in b["leaves"].items()}))
    return dict(version="2.0", branches=tree, outcomes=[dict(code=c, title=t, definition=d, result=r) for c, t, d, r in OUT_OUTCOMES])

if __name__ == "__main__":
    t = build(sys.argv[1])
    json.dump(t, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = sum(len(b["leaves"]) for b in t["branches"])
    print(len(t["branches"]), "ветвей", n, "листьев")
