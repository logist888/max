"""Классификатор-расширение: обучение на правилах (высокая уверенность) и разметке агентов; прогноз для остальных."""
import sys, re, glob, json, numpy as np, pandas as pd, torch, torch.nn as nn
sys.path.insert(0, "..")
STOP = set("the a an of in for to and at on is are was be what how do does can i my me you your with by from about it this that or as into".split())
def lem(w):
    if len(w) > 4 and w.endswith("ies"): return w[:-3] + "y"
    if len(w) > 4 and w.endswith("es") and w[-3] in "sxz": return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss") and not w.endswith("us"): return w[:-1]
    return w
SYN = {"univ": "university", "uni": "university", "th": "", "st": "", "nd": "", "rd": ""}
def key(e):
    s = re.sub(r"[^\w\s]", " ", e.lower().replace("’", "'")); s = re.sub(r"\b(19|20)\d\d\b", " ", s)
    toks = [SYN.get(lem(w), lem(w)) for w in s.split() if w not in STOP]
    return " ".join(sorted({w for w in toks if w}))
pm = json.load(open("us2leaf.json"))
d = pd.read_parquet("step2.parquet")
ex = pd.read_parquet("../work/exact_order.parquet"); kidx = {k: i for i, k in enumerate(ex.exact_key)}
E = np.load("../work/emb.npy", mmap_mode="r")
d["ek"] = [key(x) or x.lower().strip() for x in d.kw]; d["ei"] = d.ek.map(kidx)
print("no emb", d.ei.isna().mean(), flush=True)
# метки агентов
lab = {}
for f in sorted(glob.glob("lab/out_[0-9]*.tsv")+glob.glob("lab/out_b*.tsv")):
    for l in open(f, encoding="utf-8"):
        p = l.rstrip("\n").split("\t")
        if len(p) >= 2: lab[p[0]] = (p[1], p[2] if len(p) > 2 else "")
print("agent labels", len(lab))
AUD=set(pd.read_parquet("audit_sample.parquet").kw)
d["alab"] = d.kw.map(lambda k: lab.get(k, (None,))[0])
d = d[~d.kw.isin(AUD)] if False else d
train_a = d[d.alab.notna() & ~d.kw.isin(AUD) & ~d.alab.isin(["UNK"]) & d.ei.notna()]
tr_r = d[(~d.gap) & (d.conf == "high") & d.ei.notna() & ~d.kw.isin(AUD)]
tr_r = tr_r.sample(min(len(tr_r), 300000), random_state=1)
tr_r = tr_r.assign(y=tr_r.leaf); train_a = train_a.assign(y=train_a.alab.str.replace(r"^NEW:.*", "UNK", regex=True))
tr = pd.concat([tr_r, train_a, train_a, train_a])
cls = sorted(tr.y.unique()); ci = {c: i for i, c in enumerate(cls)}
X = torch.tensor(np.asarray(E[tr.ei.astype(int).values], dtype=np.float32)); y = torch.tensor([ci[v] for v in tr.y])
net = nn.Sequential(nn.Linear(384, 512), nn.ReLU(), nn.Dropout(0.2), nn.Linear(512, len(cls)))
opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-4)
for ep in range(8):
    net.train(); perm = torch.randperm(len(X)); tot = 0
    for b in range(0, len(X), 1024):
        i = perm[b:b + 1024]; opt.zero_grad(); l = nn.functional.cross_entropy(net(X[i]), y[i]); l.backward(); opt.step(); tot += l.item() * len(i)
    print(ep, tot / len(X), flush=True)
net.eval(); pred = np.empty(len(d), dtype=object); prob = np.zeros(len(d), np.float32)
ok = d.ei.notna().values; idx = np.where(ok)[0]
with torch.no_grad():
    for b in range(0, len(idx), 50000):
        ii = idx[b:b + 50000]; Xb = torch.tensor(np.asarray(E[d.ei.values[ii].astype(int)], dtype=np.float32))
        p = torch.softmax(net(Xb), 1); m, a = p.max(1); prob[ii] = m.numpy(); pred[ii] = [cls[j] for j in a.numpy()]
d["ml_leaf"] = pred; d["ml_p"] = prob
d.drop(columns=["ek"]).to_parquet("step3b.parquet"); print("saved", flush=True)
