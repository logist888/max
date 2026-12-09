# Общие данные для спецификации меню и блоков по глобальной онтологии V4 (маршрут «интент»).
import json, pandas as pd, collections
ROOT = "/home/user/max"
STAGE = {}
def _put(st, ls):
    for l in ls: STAGE[l] = st
_put("p1", [f"W01.0{i}" for i in range(1, 5)] + [f"W02.0{i}" for i in range(1, 5)])
_put("p2", [f"W03.0{i}" for i in range(1, 6)] + [f"W04.{i:02d}" for i in range(1, 12)] + [f"W05.0{i}" for i in range(1, 8)])
_put("p3", ["W04.09", "W06.01", "W06.02", "W06.03", "W06.07"])
_put("p4", [f"W07.0{i}" for i in range(1, 5)])
_put("p5", ["W06.04", "W06.05", "W06.06", "W06.08"])
_put("p6", [f"W08.0{i}" for i in range(1, 4)] + [f"W09.0{i}" for i in range(1, 6)])
_put("p7", [f"W10.0{i}" for i in range(1, 4)] + [f"W11.0{i}" for i in range(1, 4)])
_put("p8", ["W01.05"] + [f"W12.0{i}" for i in (1, 2, 4)] + [f"W13.0{i}" for i in range(1, 7)])
_put("p9", ["W12.03"])
_put("X", ["W14.01", "W14.02"])
STAGES = ["p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8", "p9"]
SHELL_GROUPS = {"Клуб и аккаунт", "Главная", "Профиль", "Активность", "Гость и вход в клуб", "Приложение подростка", "Аккаунт эксперта"}
SHELL_SERVICES = {"R0", "GST", "TEEN", "EXP"}
def load():
    D = json.load(open(f"{ROOT}/docs/site-lk/ontology.json"))
    SC = json.load(open(f"{ROOT}/data/ontology-v4/ontology_v4_schema.json"))
    CW = json.load(open(f"{ROOT}/data/ontology-v4/country_weights.json"))
    dem = pd.read_csv(f"{ROOT}/data/ontology-v4/leaf_by_country_share.csv").set_index("leaf")
    obs = pd.read_csv(f"{ROOT}/data/ontology-v4/leaf_by_country_obs.csv") if False else None
    t = pd.read_csv(f"{ROOT}/data/ontology-v4/leaf_value_cabinet_tx.csv").set_index("leaf")
    return D, SC, CW, dem, t
