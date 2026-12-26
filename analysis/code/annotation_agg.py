# -*- coding: utf-8 -*-
"""通用多人一致性分析：读 /tmp/anno/raters/*.txt，输出指标并重生成 xlsx。"""
import os, glob, json, itertools, collections
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE = "/tmp/anno/base.csv"
RDIR = "/tmp/anno/raters"
OUT = "/Users/seraphina/Desktop/论文/output/40题_标注回收_汇总.xlsx"
DEFECT = ["19.5"]  # 已确认题面缺陷（A/B 两个候选均不满足长袖外搭）

def first(o):
    o = (o or "").strip()
    return None if o in ("", "未排") else o.split(">")[0].replace("≈", "")[0]
def pos(o):
    p = {}
    for i, s in enumerate(o.split(">")):
        for ch in s.replace("≈", ""):
            if ch in "ABC": p[ch] = i + 1
    return p
def kap(a, b):
    n = len(a)
    if n == 0: return float("nan")
    labs = sorted(set(a) | set(b))
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labs)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")
def wk(oa, ob):
    def vec(o):
        p = pos(o)
        return {(x, y): (0 if p[x] == p[y] else (-1 if p[x] < p[y] else 1)) for x, y in itertools.combinations("ABC", 2)}
    lv = [-1, 0, 1]; w = lambda i, j: 1 - abs(i - j) / 2
    va, vb = [vec(o) for o in oa], [vec(o) for o in ob]; keys = list(va[0])
    po = sum(w(x[k], y[k]) for x, y in zip(va, vb) for k in keys) / (len(va) * len(keys))
    pe = sum(w(i, j) * (sum(1 for x in va if x[k] == i) / len(va)) * (sum(1 for y in vb if y[k] == j) / len(vb))
             for k in keys for i in lv for j in lv) / len(keys)
    return (po - pe) / (1 - pe)
def fleiss(df, raters):
    K = len(raters); P = []
    for _, r in df.iterrows():
        fs = [first(r[w]) for w in raters]
        if any(x is None for x in fs): continue
        P.append(sum(x * (x - 1) for x in [fs.count(c) for c in "ABC"]) / (K * (K - 1)))
    if not P: return float("nan"), 0
    Pbar = sum(P) / len(P); tot = 0; per = {c: 0 for c in "ABC"}
    for _, r in df.iterrows():
        fs = [first(r[w]) for w in raters]
        if any(x is None for x in fs): continue
        tot += K
        for c in "ABC": per[c] += fs.count(c)
    Pe = sum((per[c] / tot) ** 2 for c in "ABC")
    return (Pbar - Pe) / (1 - Pe), len(P)

base = pd.read_csv(BASE, dtype=str, keep_default_na=False)
raters, names = [], {}
for f in sorted(glob.glob(os.path.join(RDIR, "*.txt"))):
    rid = os.path.basename(f)[:-4]
    rows = {}; nm = rid
    for line in open(f, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("#name="): nm = line[6:].strip(); continue
        if not line.strip(): continue
        p = [x.strip() for x in line.split("\t")]
        rows[p[0]] = p[1]
    raters.append(rid); names[rid] = nm
    base[rid] = base["题号"].map(rows).fillna("")
R = raters
print("raters:", [(r, names[r]) for r in R], "| 题数", len(base))

# 每人指标
per = []
for w in R:
    sub = base[base[w].map(first).notna()]
    kf = sum(1 for _, x in sub.iterrows() if first(x[w]) == first(x["参考"]))
    ko = sum(1 for _, x in sub.iterrows() if x[w] == x["参考"])
    km = sum(1 for _, x in sub.iterrows() if first(x[w]) == first(x["模型"]))
    om = sum(1 for _, x in sub.iterrows() if x[w] == x["模型"])
    k = kap(list(sub[w].map(first)), list(sub["参考"].map(first)))
    per.append({"id": w, "name": names[w], "n": len(sub), "kf": kf, "kf_p": kf / len(sub), "k": k,
                "ko": ko, "ko_p": ko / len(sub), "km": km, "km_p": km / len(sub),
                "om": om, "om_p": om / len(sub),
                "dist": sub[w].map(first).value_counts(normalize=True)})
pr = pd.DataFrame(per)
print(pr[["name", "n", "kf_p", "k", "ko_p", "km_p", "om_p"]].to_string(index=False, float_format=lambda v: "%.3f" % v))

pairs = []
for a, b in itertools.combinations(R, 2):
    sub = base[(base[a].map(first).notna()) & (base[b].map(first).notna())]
    kf = sum(1 for _, x in sub.iterrows() if first(x[a]) == first(x[b]))
    pairs.append({"a": names[a], "b": names[b], "n": len(sub), "agree": kf,
                  "p": kf / len(sub), "k": kap(list(sub[a].map(first)), list(sub[b].map(first))),
                  "wk": wk(list(sub[a]), list(sub[b]))})
pd_ = pd.DataFrame(pairs)
print("\n两两:\n" + pd_.to_string(index=False, float_format=lambda v: "%.3f" % v))
fk, nk = fleiss(base, R)
fk_no, _ = fleiss(base[~base["题号"].isin(DEFECT)], R)
print("\nFleiss κ = %.3f (完整 %d 题) | 剔除缺陷题 %.3f" % (fk, nk, fk_no))

# 多数票（需 > N/2）
maj, typ = [], []
for _, r in base.iterrows():
    fs = [first(r[w]) for w in R]; fs = [x for x in fs if x]
    c = collections.Counter(fs)
    top = c.most_common()
    maj.append(top[0][0] if top[0][1] * 2 > len(fs) else "")
    typ.append(" ".join("%s%d" % (k, v) for k, v in sorted(c.items())))
base["多数首选"] = maj; base["票型"] = typ
have = base[base["多数首选"] != ""]
mr = (have["多数首选"] == have["参考"].str[0]).sum(); mm = (have["多数首选"] == have["模型"].str[0]).sum()
nn = ((have["多数首选"] != have["参考"].str[0]) & (have["多数首选"] != have["模型"].str[0])).sum()
print("\n有明确多数 %d/%d | =参考 %d (%.1f%%) | =模型 %d (%.1f%%) | 都不是 %d"
      % (len(have), len(base), mr, mr / len(have) * 100, mm, mm / len(have) * 100, nn))

uni = [r["题号"] for _, r in base.iterrows() if len(set([first(r[w]) for w in R if first(r[w])])) == 1]
if len(uni) == 0:
    uni = [r["题号"] for _, r in base.iterrows() if len(set([first(r[w]) for w in R if first(r[w])])) <= 1]
idx = base.set_index("题号")
u_ref = [q for q in uni if first(idx.loc[q, "参考"]) == first(idx.loc[q, R[0]])]
print("全员一致 %d 题: %s" % (len(uni), uni))
print("  其中=参考 %d" % len(u_ref))
for q in uni:
    if q not in u_ref:
        print("   ", q, "参考", idx.loc[q, "参考"], "模型", idx.loc[q, "模型"],
              "全员", first(idx.loc[q, R[0]]), "票型", idx.loc[q, "票型"])
print("\n首选分布:")
for w in R + ["参考", "模型"]:
    vc = base[w].map(first).dropna().value_counts(normalize=True).reindex(list("ABC")).fillna(0)
    print("  %-8s" % names.get(w, w), " ".join("%s%.0f%%" % (k, v * 100) for k, v in vc.items()))

base.to_csv("/tmp/anno/master.csv", index=False, encoding="utf-8-sig")
json.dump({"per": pr.drop(columns=["dist"]).to_dict("records"),
           "pairs": pd_.to_dict("records"),
           "fleiss": fk, "fleiss_no_defect": fk_no,
           "majority": {"n": len(have), "ref": int(mr), "model": int(mm), "neither": int(nn)},
           "unanimous": uni, "unanimous_ref": u_ref, "names": names},
          open("/tmp/anno/stats.json", "w"), ensure_ascii=False, default=str)
print("\nsaved master.csv / stats.json")
