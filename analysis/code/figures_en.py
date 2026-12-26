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
    "font.serif": ["STIXGeneral", "DejaVu Serif"],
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
    a.plot(x, d.rec_pop, "-o", color=RED, ms=3.4, lw=1.4, label="Recommended items")
    a.plot(x, d.profile_pop, "-s", color=BLUE, ms=3.2, lw=1.4, label="User profile")
    a.set_xlabel("User group (ordered by profile popularity)")
    a.set_ylabel("Mean item popularity")
    a.set_xticks(x)
    a.set_xticklabels([f"G{i}" for i in x], fontsize=7.5, rotation=0)
    a.set_ylim(0, 0.46)
    a.legend(loc="upper left", fontsize=7.6, handlelength=1.6)
    a.text(0.97, 0.06, "Shaded area: amplification", transform=a.transAxes,
           ha="right", fontsize=7.2, color=GREY)
    a.set_title("(a) Profile and list popularity", fontsize=9, loc="left", pad=6)

    b = ax[1]
    b.axhline(0, color=GREY, lw=0.7, ls=(0, (3, 2)))
    b.errorbar(x, d.pl, yerr=[d.pl - d.pl_ci_lo, d.pl_ci_hi - d.pl],
               fmt="-o", color=RED, ms=3.4, lw=1.4, capsize=2, elinewidth=0.8,
               label="PL (95% bootstrap CI)")
    b.axhline(1.0, color=BLUE, lw=0.8, ls=":")
    b.text(1.05, 1.06, "PL = 1", color=BLUE, fontsize=7, ha="left")
    for i, v in enumerate(d.pl):
        if i in (0, 9):
            b.annotate(f"{v:.2f}", (x[i], v), textcoords="offset points",
                       xytext=(0, 9 if i == 0 else -14), ha="center", fontsize=7.5)
    b.set_xlabel("User group")
    b.set_ylabel("Popularity lift (PL)")
    b.set_xticks(x)
    b.set_xticklabels([f"G{i}" for i in x], fontsize=7.5)
    b.set_ylim(-0.05, 1.95)
    b.set_title("(b) Popularity lift by group", fontsize=9, loc="left", pad=6)
    fig.tight_layout(w_pad=2.0)
    fig.savefig(f"{FIG}/fig2_deciles_en.pdf", bbox_inches="tight")
    fig.savefig(f"{FIG}/fig2_deciles_en.png", bbox_inches="tight")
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
    a.set_xlabel("User group")
    a.set_ylabel("Popularity lift (PL)")
    a.set_title("(a) Decile curves, nine settings", fontsize=9, loc="left", pad=6)
    a.text(1.15, -0.86, "Dashed: normalised-prediction scoring\nflips the sign but keeps G1 > G10",
           fontsize=7, color=RED, va="bottom")
    a.set_ylim(-1.0, 2.1)

    b = ax[1]
    labels, g1, g10 = [], [], []
    for row in s:
        lab = {"rating": "rating", "binary": "binary", "norm": "normalised"}[row["scoring"]]
        labels.append(f"k={row['k']}, {lab}, s{row['seed'] % 100}")
        g1.append(row["pl_g1"]); g10.append(row["pl_g10"])
    y = np.arange(len(labels))[::-1]
    for yy, a1, b1 in zip(y, g1, g10):
        b.plot([b1, a1], [yy, yy], color=LIGHT, lw=2.4, solid_capstyle="round", zorder=1)
    b.scatter(g10, y, s=22, color=BLUE, zorder=3, label="G10 (most popular)")
    b.scatter(g1, y, s=22, color=RED, zorder=3, label="G1 (least popular)")
    b.axvline(0, color=GREY, lw=0.7, ls=(0, (3, 2)))
    b.set_yticks(y); b.set_yticklabels(labels, fontsize=6.8)
    b.set_xlabel("PL")
    b.set_title("(b) G1 and G10 by setting", fontsize=9, loc="left", pad=6)
    b.legend(loc="lower left", fontsize=7, handletextpad=0.3)
    b.set_xlim(-1.45, 2.3)
    fig.tight_layout(w_pad=1.6)
    fig.savefig(f"{FIG}/fig3_sensitivity_en.pdf", bbox_inches="tight")
    fig.savefig(f"{FIG}/fig3_sensitivity_en.png", bbox_inches="tight")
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
    a.set_title("(a) Pairwise nominal Cohen's $\\kappa$", fontsize=9, loc="left", pad=6)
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
    b.set_xticklabels(["6", "5", "4", "$\\leq$3"], fontsize=8)
    b.set_xlabel("Votes for the top candidate")
    b.set_ylabel("Items")
    b.set_ylim(0, 23)
    b.set_title("(b) Distribution of consensus", fontsize=9, loc="left", pad=6)
    b.text(3.42, 18.6, "17 items with $\\leq$3 votes;\n16 have no majority", fontsize=6.9, color=RED,
           ha="right", va="bottom")
    fig.tight_layout(w_pad=1.4)
    fig.savefig(f"{FIG}/fig4_agreement_en.pdf", bbox_inches="tight")
    fig.savefig(f"{FIG}/fig4_agreement_en.png", bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------- figure 4
def fig_threeway(s2):
    import json as _j
    from scipy.stats import kendalltau as _kt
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
    a.set_yticks([1, 0]); a.set_yticklabels(["Reference", "Model"], fontsize=8)
    a.set_xlabel("Agreement with majority (%)", fontsize=8.5)
    a.set_xlim(28, 92); a.set_ylim(-0.75, 1.55)
    a.set_title("(a) 24 items with a majority", fontsize=9, loc="left", pad=6)
    a.text(0.5, 0.06, "McNemar exact $p$ = 0.51", transform=a.transAxes,
           ha="center", fontsize=7.2, color=GREY)

    b = ax[1]
    hp = pd.read_csv(f"{OUT}/human_pairs_tau.csv").tau.values
    x = np.sort(hp)
    b.step(x, np.arange(1, len(x) + 1) / len(x), where="post", color=BLUE, lw=1.3,
           label=f"Human pairs (n = {len(x)})")
    xr = np.sort(dd.tau_refmodel.values)
    b.step(xr, np.arange(1, len(xr) + 1) / len(xr), where="post", color=RED, lw=1.3,
           ls=(0, (4, 2)), label="Reference vs. model (n = 40)")
    b.set_xlabel("Kendall $\\tau$ (full ranking of 3 candidates)", fontsize=8.5)
    b.set_ylabel("Cumulative proportion", fontsize=8.5)
    b.set_xlim(-1.05, 1.05); b.set_ylim(0, 1.04)
    b.legend(loc="upper left", fontsize=6.9, handlelength=1.7, borderaxespad=0.3)
    b.set_title("(b) Reference–model distance vs. human pairs", fontsize=9, loc="left", pad=6)
    b.text(0.98, 0.30, f"Mean percentile = {s2['dispersion']['pct_rank']:.3f}",
           transform=b.transAxes, fontsize=7.2, color=GREY, ha="right")
    fig.tight_layout(w_pad=1.6)
    fig.savefig(f"{FIG}/fig5_threeway_en.pdf", bbox_inches="tight")
    fig.savefig(f"{FIG}/fig5_threeway_en.png", bbox_inches="tight")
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

    box(0.12, 2.95, 4.62, 1.95, "Study 1  Behavioural baseline",
        "MovieLens 1M, 6,040 users, ItemKNN top-10\ndecile profiles, PL per group, nine settings\ntest: is the direction / magnitude stable?", BLUE)
    box(5.26, 2.95, 4.62, 1.95, "Study 2  Judgement baseline",
        "215 outfit triples, 40 balanced items, 6 annotators\nFleiss $\\kappa$, majority vote, three-way comparison\ntest: can one reference stand for human judgement?", RED)

    ax.add_patch(FancyBboxPatch((0.55, 0.25), 8.9, 1.95,
                                boxstyle="round,pad=0.04,rounding_size=0.10",
                                facecolor="#F5F2EB", edgecolor=OCHRE, lw=1.0))
    ax.text(5.0, 1.98, "Three-layer reporting order for deviation metrics", ha="center", fontsize=8.6,
            color=OCHRE, fontweight="bold")
    steps = ["(i) Baseline reliability\ninter-annotator agreement", "(ii) Direction\nacross settings", "(iii) Magnitude\nbound to implementation"]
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
    fig.savefig(f"{FIG}/fig1_framework_en.pdf", bbox_inches="tight")
    fig.savefig(f"{FIG}/fig1_framework_en.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    s1, s2 = load()
    fig_framework()
    fig_deciles(s1)
    fig_sensitivity(s1)
    fig_agreement(s2)
    fig_threeway(s2)
    print("done")
