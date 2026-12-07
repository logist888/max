# Расчёт для спецификации меню и блоков: спрос по этапам и рынкам, ранг сервисов, матрица функция × этап.
import sys; sys.path.insert(0, "/home/user/max/research/ontology-v4")
from nav_common import *
D, SC, CW, dem, T = load()
LK = json.load(open(f"{ROOT}/data/ontology-v4/leaf_value_links.json"))
MK = list(dem.columns)
LEAVES = {l["id"]: l for l in SC["leaves"]}
inscope = [i for i in dem.index if i in STAGE]
N = dem.loc[inscope] / dem.loc[inscope].sum()          # внутри рынка, только тематические листья
MACRO = N.mean(axis=1)                                  # простое среднее по 14 рынкам
OBS = {c: CW[c]["obs"] for c in MK}
# 1. этапы
SD = N.groupby([STAGE[i] for i in N.index]).sum()
stage_tab = pd.DataFrame({"macro": SD.mean(axis=1), "min": SD.min(axis=1), "max": SD.max(axis=1),
                          "markets_ge10": (SD >= 0.10).sum(axis=1), "argmax": SD.idxmax(axis=1)})
# без W13 (учебные материалы)
N2 = dem.loc[[i for i in inscope if not i.startswith("W13")]]; N2 = N2 / N2.sum()
SD2 = N2.groupby([STAGE[i] for i in N2.index]).sum()
stage_tab["macro_noW13"] = SD2.mean(axis=1)
# 2. сервисы
WS = pd.DataFrame({c: CW[c]["ws"] for c in MK})
svc_tab = pd.DataFrame({"macro": WS.mean(axis=1), "min": WS.min(axis=1), "max": WS.max(axis=1), "markets_ge5": (WS >= 0.05).sum(axis=1)}).fillna(0).sort_values("macro", ascending=False)
# 3. функции по этапам (все функции ценности, не только top-2)
F = {f["id"]: f for f in D["functions"]}
VF = collections.defaultdict(list)
for v, f, w in LK["value_function"]: VF[v].append((f, w))
fstage = collections.defaultdict(lambda: collections.defaultdict(float))
for l, vs in LK["leaf_values"].items():
    if l not in STAGE or STAGE[l] == "X": continue
    for v in vs:
        for f, w in VF[v]: fstage[f][STAGE[l]] += MACRO[l] * w
def fclass(f):
    fn = F[f]
    if fn["group"] in SHELL_GROUPS or fn["service"] in SHELL_SERVICES: return "shell"
    k = len(fstage[f]); return "cross" if k >= 7 else "recurring" if k >= 3 else "stage"
if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(stage_tab.round(3)); print(svc_tab.round(3).head(20))
    print(collections.Counter(fclass(f) for f in fstage), len(fstage))
    print("nav intent: W04.03", round(MACRO["W04.03"], 3), "W04.03+W05.07+W04.10", round(MACRO[["W04.03", "W05.07", "W04.10"]].sum(), 3))
    print(MACRO.sort_values(ascending=False).head(10).round(3).to_dict())
