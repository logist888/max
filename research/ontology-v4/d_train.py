"""Классификатор по эмбеддингам: обучение на разметке агентов (14 000 фраз), прогноз для всех точных интентов; top-3."""
import glob, json, numpy as np, pandas as pd, torch, torch.nn as nn
tree = json.load(open("tree_v1.json")); codes = [l["id"] for l in tree["leaves"]] + [c for c, _ in tree["extra"]]
S = pd.read_parquet("sample_t.parquet"); lab = {}
for f in sorted(glob.glob("lab/pout_t*.tsv")):
    for l in open(f, encoding="utf-8"):
        p = l.rstrip("\n").split("\t")
        if len(p) >= 4: lab[p[0]] = p
S["main"] = S.id.map(lambda i: lab.get(i, [None, None])[1]); S = S[S.main.notna()].copy()
S["main"] = S.main.map(lambda x: "UNK" if x.startswith("NEW:") else x); S = S[S.main.isin(codes)]
print("размечено", len(S), S.main.value_counts().head(8).to_dict())
t = pd.read_parquet("exact_region.parquet"); E = np.load("../work/emb.npy", mmap_mode="r")
cls = sorted(S.main.unique()); ci = {c: i for i, c in enumerate(cls)}
rng = np.random.default_rng(1); S = S.sample(frac=1, random_state=2); ho = S.iloc[:1500]; tr = S.iloc[1500:]
def X(rows): return torch.tensor(np.asarray(E[t.ei.values[rows]], dtype=np.float32))
def fit(tr, ep=40):
    x = X(tr.row.values); y = torch.tensor([ci[v] for v in tr.main])
    net = nn.Sequential(nn.Linear(384, 512), nn.ReLU(), nn.Dropout(0.3), nn.Linear(512, len(cls)))
    opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-3)
    for e in range(ep):
        net.train(); perm = torch.randperm(len(x))
        for b in range(0, len(x), 256):
            i = perm[b:b + 256]; opt.zero_grad(); nn.functional.cross_entropy(net(x[i]), y[i], label_smoothing=0.05).backward(); opt.step()
    return net.eval()
net = fit(tr)
with torch.no_grad(): p = torch.softmax(net(X(ho.row.values)), 1).numpy()
pred = np.array(cls)[p.argmax(1)]; print("отложенная выборка: точность", (pred == ho.main.values).mean(), "ветвь", (pd.Series(pred).str[:3].values == ho.main.str[:3].values).mean(), flush=True)
net = fit(S)
out = np.empty((len(t), 3), dtype=object); pr = np.zeros((len(t), 3), np.float32)
with torch.no_grad():
    for b in range(0, len(t), 100000):
        pp = torch.softmax(net(X(np.arange(b, min(b + 100000, len(t))))), 1).numpy(); top = np.argsort(-pp, 1)[:, :3]
        out[b:b + len(top)] = np.array(cls)[top]; pr[b:b + len(top)] = np.take_along_axis(pp, top, 1)
r = pd.DataFrame({"ei": t.ei.values, "l1": out[:, 0], "l2": out[:, 1], "l3": out[:, 2], "p1": pr[:, 0], "p2": pr[:, 1], "p3": pr[:, 2]}); r.to_parquet("ml_pred.parquet")
json.dump(cls, open("ml_classes.json", "w")); print("готово")
