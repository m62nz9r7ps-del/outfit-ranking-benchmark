"""Study 2 — inter-annotator agreement and three-way comparison (40 questions x 6 raters)."""
import json, itertools, os, re
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon, kendalltau, mannwhitneyu, binomtest
from statsmodels.stats.proportion import proportion_confint

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, "..", "..", "data", "source", "标注一致性结论.json")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)
RATERS = ["R1", "R2", "R3", "R4", "R5", "R6"]
SHORT = {r: r for r in RATERS}


def parse(s):
    """'A≈C>B' -> [('A','C'), ('B',)]; None if invalid."""
    if not isinstance(s, str) or "未排" in s:
        return None
    groups = []
    for part in s.replace(" ", "").split(">"):
        g = tuple(sorted(part.split("≈")))
        groups.append(g)
    flat = [c for g in groups for c in g]
    if sorted(flat) != ["A", "B", "C"]:
        return None
    return groups


def canon(s):
    return ">".join("=".join(g) for g in parse(s))


def rankvec(groups):
    """mid-ranks 1..3 for each candidate."""
    r = {}
    pos = 1
    for g in groups:
        for c in g:
            r[c] = pos + (len(g) - 1) / 2
        pos += len(g)
    return r


def pref(groups, u, v):
    r = rankvec(groups)
    d = r[u] - r[v]
    return int(np.sign(d) * -1) if d else 0  # +1 if u preferred


def cohen_kappa(x, y):
    labs = sorted(set(x) | set(y)); n = len(x)
    po = np.mean([a == b for a, b in zip(x, y)])
    pe = sum((x.count(c) / n) * (y.count(c) / n) for c in labs)
    return (po - pe) / (1 - pe) if pe < 1 else np.nan


def fleiss(mat):
    n_items, n = mat.shape
    cats = int(mat.max()) + 1
    P = [((np.bincount(row, minlength=cats) ** 2).sum() - n) / (n * (n - 1)) for row in mat]
    pj = np.bincount(mat.ravel(), minlength=cats) / (n_items * n)
    Pe = np.sum(pj ** 2)
    return (np.mean(P) - Pe) / (1 - Pe)


def weighted_kappa(pairs_a, pairs_b):
    """Linear-weighted kappa on preferences in {-1,0,1}."""
    cats = [-1, 0, 1]
    obs = np.zeros((3, 3))
    for x, y in zip(pairs_a, pairs_b):
        obs[cats.index(x), cats.index(y)] += 1
    obs /= obs.sum()
    exp = np.outer(obs.sum(1), obs.sum(0))
    w = np.array([[abs(i - j) / 2 for j in range(3)] for i in range(3)])
    return 1 - (w * obs).sum() / (w * exp).sum()


def main():
    d = json.load(open(IN))
    qs = d["per_question"]; ids = [q["id"] for q in qs]
    O = {r: [parse(q["rater_orders"].get(r)) for q in qs] for r in RATERS}
    ref = [parse(q["reference_order"]) for q in qs]
    mod = [parse(q["model_order"]) for q in qs]

    # ---------- per rater ----------
    per = []
    for r in RATERS:
        vi = [i for i in range(len(qs)) if O[r][i]]
        fc = [O[r][i][0][0] for i in vi]
        refc = [ref[i][0][0] for i in vi]; modc = [mod[i][0][0] for i in vi]
        cref = [canon(qs[i]["rater_orders"][r]) == canon(qs[i]["reference_order"]) for i in vi]
        cmod = [canon(qs[i]["rater_orders"][r]) == canon(qs[i]["model_order"]) for i in vi]
        per.append(dict(rater=SHORT[r], valid=len(vi),
                        fc_ref=int(sum(a == b for a, b in zip(fc, refc))),
                        fc_ref_pct=100 * np.mean([a == b for a, b in zip(fc, refc)]),
                        kappa_ref=cohen_kappa(fc, refc),
                        full_ref=int(sum(cref)), full_ref_pct=100 * np.mean(cref),
                        fc_mod=int(sum(a == b for a, b in zip(fc, modc))),
                        full_mod=int(sum(cmod)), full_mod_pct=100 * np.mean(cmod),
                        pA=100 * fc.count("A") / len(fc), pB=100 * fc.count("B") / len(fc),
                        pC=100 * fc.count("C") / len(fc)))
    pdf = pd.DataFrame(per)
    print(pdf.round(2).to_string(index=False))
    pdf.to_csv(f"{OUT}/per_rater.csv", index=False)

    # ---------- pairwise ----------
    pair = []
    for a, b in itertools.combinations(RATERS, 2):
        idx = [i for i in range(len(qs)) if O[a][i] and O[b][i]]
        fa = [O[a][i][0][0] for i in idx]; fb = [O[b][i][0][0] for i in idx]
        xa, xb = [], []
        for i in idx:
            for u, v in itertools.combinations("ABC", 2):
                xa.append(pref(O[a][i], u, v)); xb.append(pref(O[b][i], u, v))
        pair.append(dict(a=SHORT[a], b=SHORT[b], n=len(idx),
                         agree=int(sum(x == y for x, y in zip(fa, fb))),
                         agree_pct=100 * np.mean([x == y for x, y in zip(fa, fb)]),
                         kappa=cohen_kappa(fa, fb), wkappa=weighted_kappa(xa, xb)))
    prd = pd.DataFrame(pair).sort_values("kappa", ascending=False)
    print(prd.round(3).to_string(index=False))
    prd.to_csv(f"{OUT}/pairwise.csv", index=False)

    # ---------- overall ----------
    vi = [i for i in range(len(qs)) if all(O[r][i] for r in RATERS)]
    def build(idx, raters):
        return np.array([["ABC".index(O[r][i][0][0]) for r in raters] for i in idx])
    M = build(vi, RATERS); k6 = fleiss(M)
    rng = np.random.default_rng(7)
    boots = [fleiss(M[rng.choice(len(vi), len(vi), True)]) for _ in range(5000)]
    ci = np.percentile(boots, [2.5, 97.5])
    vi2 = [i for i in vi if ids[i] != "19.5"]
    k5 = fleiss(build(vi2, RATERS))
    print(f"Fleiss k n={len(vi)}: {k6:.4f} CI [{ci[0]:.3f},{ci[1]:.3f}]; excl 19.5 n={len(vi2)}: {k5:.4f}")

    conv = []
    for size in [3, 4, 5, 6]:
        vals = [fleiss(build(vi, r)) for r in itertools.combinations(RATERS, size)]
        conv.append(dict(size=size, mean=float(np.mean(vals)), lo=float(np.min(vals)),
                         hi=float(np.max(vals)), n_subsets=len(vals)))
    print(pd.DataFrame(conv).round(3).to_string(index=False))

    # ---------- majority ----------
    rows = []
    for i in range(len(qs)):
        v = {"A": 0, "B": 0, "C": 0}; nv = 0
        for r in RATERS:
            if O[r][i]:
                v[O[r][i][0][0]] += 1; nv += 1
        top = max(v, key=v.get); has = v[top] > nv / 2
        rows.append(dict(id=ids[i], has=has, majority=top if has else None, **{f"v{k}": v[k] for k in "ABC"},
                         n_valid=nv, max_share=max(v.values()) / nv,
                         ref_hit=bool(has and ref[i][0][0] == top),
                         mod_hit=bool(has and mod[i][0][0] == top),
                         ref_model_agree=ref[i][0][0] == mod[i][0][0]))
    md = pd.DataFrame(rows); nm = md[md.has]
    rh, mh = int(nm.ref_hit.sum()), int(nm.mod_hit.sum())
    neither = int(((~nm.ref_hit) & (~nm.mod_hit)).sum())
    b = int(((~nm.ref_hit) & nm.mod_hit).sum()); c = int((nm.ref_hit & (~nm.mod_hit)).sum())
    mp = binomtest(min(b, c), b + c, 0.5).pvalue if b + c else 1.0
    rci = proportion_confint(rh, len(nm), method="wilson"); mci = proportion_confint(mh, len(nm), method="wilson")
    print(f"majority {len(nm)}/{len(md)}; ref {rh} ({100*rh/len(nm):.1f}%) {rci}; "
          f"model {mh} ({100*mh/len(nm):.1f}%) {mci}; neither {neither}; McNemar p={mp:.3f}")
    nci = proportion_confint(neither, len(nm), method="wilson")

    hc = md[md.max_share >= 5 / 6]
    both_miss = list(hc[(~hc.ref_hit) & (~hc.mod_hit)].id)
    print(f"high consensus {len(hc)}: ref {hc.ref_hit.sum()} model {hc.mod_hit.sum()} both-miss {both_miss}")

    # ---------- dispersion ----------
    disp = []
    for i in range(len(qs)):
        hs = []
        for a, b_ in itertools.combinations(RATERS, 2):
            if O[a][i] and O[b_][i]:
                ra = rankvec(O[a][i]); rb = rankvec(O[b_][i])
                hs.append(kendalltau([ra[c] for c in "ABC"], [rb[c] for c in "ABC"]).statistic)
        rr = rankvec(ref[i]); rm = rankvec(mod[i])
        disp.append(dict(id=ids[i], tau_human=float(np.mean(hs)),
                         human_sd=float(np.std(hs)),
                         tau_refmodel=float(kendalltau([rr[c] for c in "ABC"],
                                                       [rm[c] for c in "ABC"]).statistic),
                         max_share=md.loc[i, "max_share"],
                         stratum="agree" if md.loc[i, "ref_model_agree"] else "disagree"))
    dd = pd.DataFrame(disp)
    # percentile of the reference-model tau within the 15 human pairs, per question
    pct = []
    for i in range(len(qs)):
        hs = []
        for a, b_ in itertools.combinations(RATERS, 2):
            if O[a][i] and O[b_][i]:
                ra = rankvec(O[a][i]); rb = rankvec(O[b_][i])
                hs.append(kendalltau([ra[c] for c in "ABC"], [rb[c] for c in "ABC"]).statistic)
        pct.append(float(np.mean([h < dd.loc[i, "tau_refmodel"] for h in hs]) +
                         0.5 * np.mean([h == dd.loc[i, "tau_refmodel"] for h in hs])))
    dd["pct_rank"] = pct
    print(dd.groupby("stratum")[["tau_human", "max_share", "tau_refmodel"]].mean().round(3))
    w = wilcoxon(dd.tau_human, dd.tau_refmodel)
    a1 = dd[dd.stratum == "agree"].max_share; a2 = dd[dd.stratum == "disagree"].max_share
    mwu = mannwhitneyu(a1, a2)
    print(f"tau human {dd.tau_human.mean():.3f} vs ref-model {dd.tau_refmodel.mean():.3f}; Wilcoxon p={w.pvalue:.3f}")
    print(f"max_share agree {a1.mean():.3f} vs disagree {a2.mean():.3f}; MWU p={mwu.pvalue:.3f}")
    print(f"human sd of tau: {dd.human_sd.mean():.3f}")
    print(f"ref-model tau percentile within human pairs: {dd.pct_rank.mean():.3f}")
    print("tau_human by stratum MWU p=", mannwhitneyu(dd[dd.stratum=='agree'].tau_human,
                                                      dd[dd.stratum=='disagree'].tau_human).pvalue)

    summary = dict(
        fleiss_k=float(k6), fleiss_ci=[float(ci[0]), float(ci[1])], n_items=len(vi),
        fleiss_excl=float(k5),
        mean_pairwise=float(prd.kappa.mean()),
        pairwise_range=[float(prd.kappa.min()), float(prd.kappa.max())],
        wkappa_range=[float(prd.wkappa.min()), float(prd.wkappa.max())],
        convergence=conv,
        majority=dict(n=len(nm), total=len(md), ref=rh, ref_rate=rh / len(nm), ref_ci=[float(x) for x in rci],
                      model=mh, model_rate=mh / len(nm), model_ci=[float(x) for x in mci],
                      neither=neither, neither_ci=[float(x) for x in nci], mcnemar_p=float(mp),
                      ref_only=c, model_only=b),
        high_consensus=dict(n=len(hc), ref=int(hc.ref_hit.sum()), model=int(hc.mod_hit.sum()),
                            both_miss=both_miss, ids=list(hc.id)),
        dispersion=dict(tau_human=float(dd.tau_human.mean()), tau_refmodel=float(dd.tau_refmodel.mean()),
                        human_sd=float(dd.human_sd.mean()), wilcoxon_p=float(w.pvalue),
                        share_agree=float(a1.mean()), share_disagree=float(a2.mean()),
                        mwu_p=float(mwu.pvalue), pct_rank=float(dd.pct_rank.mean())))
    json.dump(summary, open(f"{OUT}/study2_summary.json", "w"), ensure_ascii=False, indent=1)
    dd.to_csv(f"{OUT}/dispersion.csv", index=False); md.to_csv(f"{OUT}/majority.csv", index=False)
    # all individual human pair taus, for the ECDF figure
    rows_p = []
    for i in range(len(qs)):
        for a, b_ in itertools.combinations(RATERS, 2):
            if O[a][i] and O[b_][i]:
                ra = rankvec(O[a][i]); rb = rankvec(O[b_][i])
                rows_p.append(dict(qid=ids[i], tau=kendalltau([ra[c] for c in "ABC"],
                                                              [rb[c] for c in "ABC"]).statistic))
    pd.DataFrame(rows_p).to_csv(f"{OUT}/human_pairs_tau.csv", index=False)


if __name__ == "__main__":
    main()
