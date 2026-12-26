"""Publication figures for the manuscript."""
import json, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "outputs")
FIG = os.path.join(HERE, "..", "figs")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Noto Serif CJK SC", "Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 9,
    "axes.linewidth": 0.7,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "legend.frameon": False,
    "savefig.dpi": 400,
    "pdf.fonttype": 42,
    "figure.dpi": 150,
})

BLUE = "#2C5F8A"
RED = "#B04A3F"
GREEN = "#4A7C59"
OCHRE = "#9A7B3F"
GREY = "#6E6E6E"
LIGHT = "#C9D6E2"


def load():
    s1 = json.load(open(f"{OUT}/study1_summary.json"))
    s2 = json.load(open(f"{OUT}/study2_summary.json"))
    return s1, s2


# ----------------------------------------------------------- figure 1
def fig_deciles(s1):
    d = pd.read_csv(f"{OUT}/pl_deciles.csv")
    x = np.arange(1, 11)
    fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.55))

    a = ax[0]
    a.fill_between(x, d.profile_pop, d.rec_pop, color=LIGHT, alpha=0.55, lw=0)
    a.plot(x, d.rec_pop, "-o", color=RED, ms=3.4, lw=1.4, label="推荐列表平均热度")
    a.plot(x, d.profile_pop, "-s", color=BLUE, ms=3.2, lw=1.4, label="用户画像平均热度")
    a.set_xlabel("用户组（按画像平均热度升序）")
    a.set_ylabel("平均物品热度")
    a.set_xticks(x)
    a.set_xticklabels([f"G{i}" for i in x], fontsize=7.5, rotation=0)
    a.set_ylim(0, 0.46)
    a.legend(loc="upper left", fontsize=7.6, handlelength=1.6)
    a.text(0.97, 0.06, "阴影：被放大的部分", transform=a.transAxes,
           ha="right", fontsize=7.2, color=GREY)
    a.set_title("(a) 画像侧与推荐侧的热度", fontsize=9, loc="left", pad=6)

    b = ax[1]
    b.axhline(0, color=GREY, lw=0.7, ls=(0, (3, 2)))
    b.errorbar(x, d.pl, yerr=[d.pl - d.pl_ci_lo, d.pl_ci_hi - d.pl],
               fmt="-o", color=RED, ms=3.4, lw=1.4, capsize=2, elinewidth=0.8,
               label="PL（95% bootstrap CI）")
    b.axhline(1.0, color=BLUE, lw=0.8, ls=":")
    b.text(1.05, 1.06, "PL = 1", color=BLUE, fontsize=7, ha="left")
    for i, v in enumerate(d.pl):
        if i in (0, 9):
            b.annotate(f"{v:.2f}", (x[i], v), textcoords="offset points",
                       xytext=(0, 9 if i == 0 else -14), ha="center", fontsize=7.5)
    b.set_xlabel("用户组")
    b.set_ylabel("流行度放大 PL")
    b.set_xticks(x)
    b.set_xticklabels([f"G{i}" for i in x], fontsize=7.5)
    b.set_ylim(-0.05, 1.95)
    b.set_title("(b) 流行度放大随组别单调下降", fontsize=9, loc="left", pad=6)
    fig.tight_layout(w_pad=2.0)
    fig.savefig(f"{FIG}/fig2_deciles.pdf", bbox_inches="tight")
    fig.savefig(f"{FIG}/fig2_deciles.png", bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------- figure 2
def fig_sensitivity(s1):
    s = s1["sensitivity"]
    fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.7),
                           gridspec_kw={"width_ratios": [1.05, 1]})
    a = ax[0]
    x = np.arange(1, 11)
    for row in s:
        is_norm = row["scoring"] == "norm"
        a.plot(x, row["curve"], "-" if not is_norm else "--",
               color=RED if is_norm else BLUE,
               lw=1.5 if is_norm else 0.9,
               alpha=1.0 if is_norm else 0.45, zorder=2 if is_norm else 1)
    a.axhline(0, color=GREY, lw=0.7, ls=(0, (3, 2)))
    a.set_xticks(x); a.set_xticklabels([f"G{i}" for i in x], fontsize=7)
    a.set_xlabel("用户组")
    a.set_ylabel("流行度放大 PL")
    a.set_title("(a) 九组设置下的十组 PL 曲线", fontsize=9, loc="left", pad=6)
    a.text(1.15, -0.86, "红色虚线：归一化预测分下整条曲线转负，\n但组间方向仍保持 G1 > G10",
           fontsize=7, color=RED, va="bottom")
    a.set_ylim(-1.0, 2.1)

    b = ax[1]
    labels, g1, g10 = [], [], []
    for row in s:
        lab = {"rating": "评分加权", "binary": "是否评过", "norm": "归一化预测分"}[row["scoring"]]
        labels.append(f"k={row['k']}, {lab}, s{row['seed'] % 100}")
        g1.append(row["pl_g1"]); g10.append(row["pl_g10"])
    y = np.arange(len(labels))[::-1]
    for yy, a1, b1 in zip(y, g1, g10):
        b.plot([b1, a1], [yy, yy], color=LIGHT, lw=2.4, solid_capstyle="round", zorder=1)
    b.scatter(g10, y, s=22, color=BLUE, zorder=3, label="G10（最热门组）")
    b.scatter(g1, y, s=22, color=RED, zorder=3, label="G1（最冷门组）")
    b.axvline(0, color=GREY, lw=0.7, ls=(0, (3, 2)))
    b.set_yticks(y); b.set_yticklabels(labels, fontsize=6.8)
    b.set_xlabel("PL")
    b.set_title("(b) 每组设置下的 G1 与 G10", fontsize=9, loc="left", pad=6)
    b.legend(loc="lower left", fontsize=7, handletextpad=0.3)
    b.set_xlim(-1.45, 2.3)
    fig.tight_layout(w_pad=1.6)
    fig.savefig(f"{FIG}/fig3_sensitivity.pdf", bbox_inches="tight")
    fig.savefig(f"{FIG}/fig3_sensitivity.png", bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------- figure 3
def fig_agreement(s2):
    p = pd.read_csv(f"{OUT}/pairwise.csv")
    names = ["R1", "R2", "R3", "R4", "R5", "R6"]
    M = np.full((6, 6), np.nan)
    for _, r in p.iterrows():
        i, j = names.index(r.a), names.index(r.b)
        M[i, j] = M[j, i] = r.kappa
    np.fill_diagonal(M, 1.0)

    fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.75),
                           gridspec_kw={"width_ratios": [1.02, 1]})
    a = ax[0]
    im = a.imshow(M, cmap="RdBu_r", vmin=-0.4, vmax=0.6)
    a.set_xticks(range(6)); a.set_xticklabels(names, fontsize=7.5)
    a.set_yticks(range(6)); a.set_yticklabels(names, fontsize=7.5)
    for i in range(6):
        for j in range(6):
            if i == j:
                a.text(j, i, "—", ha="center", va="center", color="white", fontsize=7)
            else:
                v = M[i, j]
                a.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=6.6,
                       color="white" if abs(v) > 0.33 else "#222222")
    a.set_title("(a) 两两名义 Cohen $\\kappa$", fontsize=9, loc="left", pad=6)
    for sp in a.spines.values():
        sp.set_visible(False)
    a.tick_params(length=0)
    cb = fig.colorbar(im, ax=a, fraction=0.046, pad=0.03)
    cb.ax.tick_params(labelsize=6.5, length=2)
    cb.outline.set_visible(False)

    b = ax[1]
    md = pd.read_csv(f"{OUT}/majority.csv")
    mx = md[["vA", "vB", "vC"]].max(axis=1)
    tiers = [mx == 6, mx == 5, mx == 4, mx <= 3]
    vals = [int(t.sum()) for t in tiers]
    cols = [BLUE, "#6C93B5", "#A9C0D4", RED]
    bars = b.bar(range(4), vals, color=cols, width=0.62, edgecolor="white", linewidth=0.6)
    for i, (bar, v) in enumerate(zip(bars, vals)):
        b.text(bar.get_x() + bar.get_width() / 2, v + 0.4, str(v),
               ha="center", fontsize=8)
    b.set_xticks(range(4))
    b.set_xticklabels(["6 票", "5 票", "4 票", "≤3 票"], fontsize=8)
    b.set_xlabel("首选候选在同一题上获得的票数")
    b.set_ylabel("题数")
    b.set_ylim(0, 23)
    b.set_title("(b) 六人共识强度的分布", fontsize=9, loc="left", pad=6)
    b.text(3.42, 18.6, "3 票及以下 17 题\n其中 16 题无过半多数", fontsize=6.9, color=RED,
           ha="right", va="bottom")
    fig.tight_layout(w_pad=1.4)
    fig.savefig(f"{FIG}/fig4_agreement.pdf", bbox_inches="tight")
    fig.savefig(f"{FIG}/fig4_agreement.png", bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------- figure 4
def fig_threeway(s2):
    import json as _j
    from scipy.stats import kendalltau as _kt
    d = _j.load(open(os.path.join(os.path.dirname(IN_JSON), "..", "input", "标注一致性结论.json"))) if False else None
    dd = pd.read_csv(f"{OUT}/dispersion.csv")

    fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.6),
                           gridspec_kw={"width_ratios": [0.8, 1.2]})

    a = ax[0]
    m = s2["majority"]
    for yy, rate, ci, col in [(1, m["ref_rate"], m["ref_ci"], BLUE),
                              (0, m["model_rate"], m["model_ci"], RED)]:
        a.plot([ci[0] * 100, ci[1] * 100], [yy, yy], color=col, lw=2.6, alpha=0.35,
               solid_capstyle="round")
        a.plot(rate * 100, yy, "o", color=col, ms=5.5)
        a.text(rate * 100, yy + 0.30, f"{rate*100:.1f}%", ha="center", fontsize=8, color=col)
    a.set_yticks([1, 0]); a.set_yticklabels(["参考标注", "推荐模型"], fontsize=8)
    a.set_xlabel("与多数票首选一致的比例（%）", fontsize=8.5)
    a.set_xlim(28, 92); a.set_ylim(-0.75, 1.55)
    a.set_title("(a) 24 道有多数票的题", fontsize=9, loc="left", pad=6)
    a.text(0.5, 0.06, "McNemar 精确检验 $p$ = 0.51", transform=a.transAxes,
           ha="center", fontsize=7.2, color=GREY)

    b = ax[1]
    hp = pd.read_csv(f"{OUT}/human_pairs_tau.csv").tau.values
    x = np.sort(hp)
    b.step(x, np.arange(1, len(x) + 1) / len(x), where="post", color=BLUE, lw=1.3,
           label=f"人类两两之间（{len(x)} 对）")
    xr = np.sort(dd.tau_refmodel.values)
    b.step(xr, np.arange(1, len(xr) + 1) / len(xr), where="post", color=RED, lw=1.3,
           ls=(0, (4, 2)), label="参考与模型之间（40 题）")
    b.set_xlabel("Kendall τ（三候选完整排序）", fontsize=8.5)
    b.set_ylabel("累积比例", fontsize=8.5)
    b.set_xlim(-1.05, 1.05); b.set_ylim(0, 1.04)
    b.legend(loc="upper left", fontsize=6.9, handlelength=1.7, borderaxespad=0.3)
    b.set_title("(b) 参考—模型的排序距离处于人类分布的中央", fontsize=9, loc="left", pad=6)
    b.text(0.98, 0.30, f"平均百分位 = {s2['dispersion']['pct_rank']:.3f}",
           transform=b.transAxes, fontsize=7.2, color=GREY, ha="right")
    fig.tight_layout(w_pad=1.6)
    fig.savefig(f"{FIG}/fig5_threeway.pdf", bbox_inches="tight")
    fig.savefig(f"{FIG}/fig5_threeway.png", bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------- figure 0
def fig_framework():
    fig, ax = plt.subplots(figsize=(6.6, 2.55))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.0); ax.axis("off")

    def box(x, y, w, h, title, body, col):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.10",
                                    facecolor="white", edgecolor=col, lw=1.0))
        ax.text(x + 0.18, y + h - 0.20, title, ha="left", va="top", fontsize=8.6,
                color=col, fontweight="bold")
        ax.text(x + w / 2, y + h - 0.78, body, ha="center", va="top", fontsize=7.2,
                color="#333333", linespacing=1.6)

    box(0.12, 2.95, 4.62, 1.95, "研究一　行为数据中的基线",
        "MovieLens 1M，6 040 名用户，ItemKNN top-10\n十等分画像逐组计算 PL，九组实现设置重跑\n看组间方向是否稳定、数值量级是否可迁移", BLUE)
    box(5.26, 2.95, 4.62, 1.95, "研究二　主观判断中的基线",
        "215 道穿搭三选一，配平抽样 40 题，6 人盲标\nFleiss κ、多数票、参考与模型三方对照\n看单一参考能否代表群体的人类判断", RED)

    ax.add_patch(FancyBboxPatch((0.55, 0.25), 8.9, 1.95,
                                boxstyle="round,pad=0.04,rounding_size=0.10",
                                facecolor="#F5F2EB", edgecolor=OCHRE, lw=1.0))
    ax.text(5.0, 1.98, "偏差度量的三层报告顺序", ha="center", fontsize=8.6,
            color=OCHRE, fontweight="bold")
    steps = ["① 基线可靠性\n多人一致性", "② 方向\n跨设置是否成立", "③ 量值\n与实现设置绑定"]
    for i, s in enumerate(steps):
        ax.text(1.95 + i * 3.05, 1.05, s, ha="center", va="center", fontsize=7.3,
                color="#333333", linespacing=1.4)
        if i < 2:
            ax.annotate("", xy=(1.05 + (i + 1) * 3.05, 1.05), xytext=(0.62 + (i + 1) * 3.05, 1.05),
                        arrowprops=dict(arrowstyle="-|>", color=GREY, lw=0.8,
                                        mutation_scale=7))
    ax.annotate("", xy=(3.10, 2.24), xytext=(2.10, 2.92),
                arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=0.9, mutation_scale=8))
    ax.annotate("", xy=(6.90, 2.24), xytext=(7.90, 2.92),
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=0.9, mutation_scale=8))
    fig.savefig(f"{FIG}/fig1_framework.pdf", bbox_inches="tight")
    fig.savefig(f"{FIG}/fig1_framework.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    s1, s2 = load()
    fig_framework()
    fig_deciles(s1)
    fig_sensitivity(s1)
    fig_agreement(s2)
    fig_threeway(s2)
    print("done")
