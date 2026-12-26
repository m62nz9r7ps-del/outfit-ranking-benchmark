# -*- coding: utf-8 -*-
"""按 master.csv + stats.json 生成多人版回收汇总 xlsx。"""
import json, collections
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = "/Users/seraphina/Desktop/论文/output/40题_标注回收_汇总.xlsx"
m = pd.read_csv("/tmp/anno/master.csv", dtype=str, keep_default_na=False)
st = json.load(open("/tmp/anno/stats.json"))
R = [x["id"] for x in st["per"]]
NAMES = st["names"]
per = pd.DataFrame(st["per"])
pairs = pd.DataFrame(st["pairs"])
F = st["fleiss"]; F0 = st["fleiss_no_defect"]
MV = st["majority"]; UNI = st["unanimous"]; UREF = st["unanimous_ref"]
idx = m.set_index("题号")

def first(o):
    o = (o or "").strip()
    return None if o in ("", "未排") else o.split(">")[0].replace("≈", "")[0]

wb = Workbook()
thin = Side(style="thin", color="BFBFBF"); BORD = Border(left=thin, right=thin, top=thin, bottom=thin)
HFILL = PatternFill("solid", fgColor="D9E2F3"); WARN = PatternFill("solid", fgColor="FCE4D6")
def hdr(ws, row, heads, widths=None):
    for j, h in enumerate(heads, 1):
        c = ws.cell(row=row, column=j, value=h)
        c.font = Font(bold=True, size=10, name="宋体"); c.fill = HFILL
        c.border = BORD; c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    if widths:
        for j, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(j)].width = w
def put(ws, r, vals, left=(1,), size=10, wrap=False, fill=None):
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=v)
        c.font = Font(size=size, name="宋体"); c.border = BORD
        c.alignment = Alignment(horizontal="left" if j in left else "center", vertical="center", wrap_text=wrap)
        if fill: c.fill = fill

# ---------- 1 概览 ----------
ws = wb.active; ws.title = "1 概览"
ws.cell(row=1, column=1, value="40 题独立标注 · %d 人回收汇总" % len(R)).font = Font(bold=True, size=14, name="宋体")
ws.cell(row=2, column=1, value="口径：首选一致=取排序首位字母（并列取第一个）；全序一致=整串相等（≈ 视为同一档）。").font = Font(size=9, name="宋体")
r = 4
ws.cell(row=r, column=1, value="A. 每个人 vs 参考 / 模型").font = Font(bold=True, size=11, name="宋体"); r += 1
hdr(ws, r, ["标注员", "有效题", "首选=参考", "κ vs 参考", "全序=参考", "首选=模型", "全序=模型", "首选分布 A/B/C"],
    [14, 8, 12, 11, 12, 12, 12, 24]); r += 1
for _, x in per.iterrows():
    vc = pd.Series([first(v) for v in m[x["id"]]]).dropna().value_counts(normalize=True)
    dist = " / ".join("%.0f%%" % (vc.get(k, 0) * 100) for k in "ABC")
    put(ws, r, [NAMES[x["id"]], x["n"], "%d (%.1f%%)" % (x["kf"], x["kf_p"] * 100), "%.3f" % x["k"],
                "%d (%.1f%%)" % (x["ko"], x["ko_p"] * 100), "%d (%.1f%%)" % (x["km"], x["km_p"] * 100),
                "%d (%.1f%%)" % (x["om"], x["om_p"] * 100), dist]); r += 1
put(ws, r, ["参考（原标注）", 40, "—", "—", "—", "14 (35.0%)", "—", "50% / 22% / 28%"]); r += 1
put(ws, r, ["模型", 40, "14 (35.0%)", "—", "14 (35.0%)", "—", "—", "45% / 20% / 35%"]); r += 2

ws.cell(row=r, column=1, value="B. 人与人一致度（%d 组配对）" % len(pairs)).font = Font(bold=True, size=11, name="宋体"); r += 1
hdr(ws, r, ["配对", "有效题", "首选一致", "κ 首选", "加权 κ 全序", "解读"]); r += 1
def interp(k):
    return "低于随机" if k < 0 else ("slight 轻微" if k < 0.21 else ("fair 尚可" if k < 0.41 else "moderate 中等"))
for _, x in pairs.sort_values("k").iterrows():
    put(ws, r, ["%s vs %s" % (x["a"], x["b"]), x["n"], "%d (%.1f%%)" % (x["agree"], x["p"] * 100),
                "%.3f" % x["k"], "%.3f" % x["wk"], interp(x["k"])]); r += 1
put(ws, r, ["全员整体（Fleiss κ）", "%d 题" % len(m), "—", "%.3f" % F, "—", "剔除缺陷题后 %.3f" % F0]); r += 2

ws.cell(row=r, column=1, value="C. 多数票（需超过半数）").font = Font(bold=True, size=11, name="宋体"); r += 1
put(ws, r, ["有明确多数", "%d/%d" % (MV["n"], len(m)), "多数=参考 %d (%.1f%%)" % (MV["ref"], MV["ref"] / MV["n"] * 100),
            "多数=模型 %d (%.1f%%)" % (MV["model"], MV["model"] / MV["n"] * 100),
            "两边都不是 %d" % MV["neither"], ""]); r += 1
put(ws, r, ["全员一致", "%d 题 %s" % (len(UNI), "、".join(UNI)), "其中=参考 %d 题" % len(UREF),
            "其中≠参考 %d 题" % (len(UNI) - len(UREF)), "见第 4 页", ""]); r += 2
ws.cell(row=r, column=1, value="趋势：%d 人时 Fleiss κ=%.3f。人数从 4 增加到 5，κ 反而从 0.190 降到 %.3f——加人不会让真值收敛，说明任务本身缺少共识标准。" % (len(R), F, F)).font = Font(size=9.5, name="宋体")

# ---------- 2 矩阵 ----------
ws2 = wb.create_sheet("2 一致性矩阵")
ws2.cell(row=1, column=1, value="κ 矩阵（首选一致；行 vs 列）").font = Font(bold=True, size=13, name="宋体")
cols = [NAMES[x] for x in R] + ["参考", "模型"]
hdr(ws2, 3, ["—"] + cols, [12] + [11] * len(cols))
KM = {}
for _, x in pairs.iterrows(): KM[(x["a"], x["b"])] = x["k"]; KM[(x["b"], x["a"])] = x["k"]
rr = 4
import itertools
def kap2(a, b):
    A = [first(x) for x in idx[a]]; B = [first(x) for x in idx[b]]
    both = [(x, y) for x, y in zip(A, B) if x and y]
    a2 = [x for x, _ in both]; b2 = [y for _, y in both]; n = len(a2)
    labs = sorted(set(a2) | set(b2))
    po = sum(1 for x, y in zip(a2, b2) if x == y) / n
    pe = sum((a2.count(l) / n) * (b2.count(l) / n) for l in labs)
    return (po - pe) / (1 - pe)
for a in [NAMES[x] for x in R] + ["参考", "模型"]:
    c = ws2.cell(row=rr, column=1, value=a); c.font = Font(bold=True, size=10, name="宋体"); c.border = BORD
    for j, b in enumerate(cols, 2):
        if a == b: v = "1.000"
        elif (a, b) in KM: v = "%.3f" % KM[(a, b)]
        else:
            ca = [k for k, vv in NAMES.items() if vv == a][0] if a in NAMES.values() else a
            cb = [k for k, vv in NAMES.items() if vv == b][0] if b in NAMES.values() else b
            v = "%.3f" % kap2(ca, cb)
        c = ws2.cell(row=rr, column=j, value=v); c.font = Font(size=10, name="宋体"); c.border = BORD
        c.alignment = Alignment(horizontal="center")
        if a != b and isinstance(v, str) and float(v) < 0.21: c.fill = WARN
    rr += 1
ws2.cell(row=rr + 1, column=1, value="橙色=κ<0.21（slight 或低于随机）。全员整体 Fleiss κ = %.3f。" % F).font = Font(size=9.5, name="宋体")

# ---------- 3 逐题 ----------
ws3 = wb.create_sheet("3 逐题对照")
ws3.cell(row=1, column=1, value="逐题对照（后续标注员继续往右加列）").font = Font(bold=True, size=13, name="宋体")
heads = ["序号", "题号", "题型", "参考", "模型"] + [NAMES[x] for x in R] + ["多数首选", "票型", "备注"]
hdr(ws3, 3, heads, [5, 7, 15, 10, 10] + [11] * len(R) + [8, 9, 22])
r = 4
for i, (_, x) in enumerate(m.iterrows(), 1):
    tags = []
    if "≈" in "".join([x[w] for w in R]): tags.append("含并列")
    if any((x[w] or "") == "未排" for w in R): tags.append("有人未排")
    fs = [first(x[w]) for w in R if first(x[w])]
    if len(set(fs)) == 1 and fs:
        tags.append("全员一致=参考" if fs[0] == first(x["参考"]) else "全员一致≠参考")
    put(ws3, r, [i, x["题号"], x["题目名"], x["参考"], x["模型"]] + [x[w] for w in R] +
        [x["多数首选"], x["票型"], "；".join(tags)], left=(3, len(heads)), size=10,
        fill=WARN if "全员一致≠参考" in tags else None)
    r += 1
ws3.freeze_panes = ws3.cell(row=4, column=1)

# ---------- 4 待复核 ----------
ws4 = wb.create_sheet("4 待复核")
ws4.cell(row=1, column=1, value="参考排序的可指认疑点：人一致、参考不认").font = Font(bold=True, size=13, name="宋体")
hdr(ws4, 3, ["题号", "题型", "参考", "模型", "全员/多数选", "票型", "模型是否站人", "说明"],
    [8, 16, 10, 10, 10, 10, 12, 36])
r = 4
cand = set(UNI) - set(UREF)
have = m[m["多数首选"] != ""]
for _, x in have.iterrows():
    if x["多数首选"] == first(x["参考"]): continue
    cand.add(x["题号"])
for q in sorted(cand, key=lambda s: (float(s.split(".")[0]), float(s.split(".")[1]))):
    x = idx.loc[q]
    pick = x["多数首选"] or ""
    note = ("模型站人、参考可疑（%d 人一致）" % len(R)) if (q in UNI and pick == first(x["模型"])) else \
           ("参考与模型同时反人（%d 人一致）" % len(R)) if q in UNI else "多数票不理参考，回看原图判断"
    put(ws4, r, [q, x["题目名"], x["参考"], x["模型"], pick + ("（全员）" if q in UNI else ""), x["票型"],
                 "是" if pick == first(x["模型"]) else "否", note], left=(2, 8), size=10,
        fill=WARN if q in UNI else None)
    r += 1
ws4.cell(row=r + 1, column=1, value="另：19.5 三个候选中 A（短袖衬衫）、B（无袖马甲）都不满足“长袖外搭”，仅 C 合格——该题 A/B 次序无信息量（详见 215题_候选违反约束筛查.xlsx 第 3 页）。").font = Font(size=9.5, name="宋体")

wb.save(OUT)
print("saved", OUT, "| 待复核", len(cand))
