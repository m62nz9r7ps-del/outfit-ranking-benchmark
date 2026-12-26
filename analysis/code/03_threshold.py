"""多数票门槛敏感性（表 11 / Table thresh）。

输入：outputs/majority.csv（每题的 max_share 与多数是否等于参考/模型）
输出：outputs/threshold_sensitivity.csv

用法：python3 code/03_threshold.py
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
src = ROOT / "outputs" / "majority.csv"
out = ROOT / "outputs" / "threshold_sensitivity.csv"

m = pd.read_csv(src)
N = len(m)

RULES = [
    (0.5, ">1/2（本文采用）", "gt"),
    (2 / 3, ">=2/3", "ge"),
    (5 / 6, ">=5/6", "ge"),
    (1.0, "全票一致", "ge"),
]

rows = []
for thr, label, op in RULES:
    has = m.max_share.gt(thr + 1e-9) if op == "gt" else m.max_share.ge(thr - 1e-9)
    s = m[has]
    rows.append({
        "threshold": label,
        "n_items_with_majority": len(s),
        "share_no_majority": round((N - len(s)) / N, 3),
        "ref_hit_rate": round(s.ref_hit.mean(), 3) if len(s) else None,
        "model_hit_rate": round(s.mod_hit.mean(), 3) if len(s) else None,
        "n_majority_eq_ref": int(s.ref_hit.sum()) if len(s) else 0,
        "n_majority_eq_model": int(s.mod_hit.sum()) if len(s) else 0,
    })

df = pd.DataFrame(rows)
df.to_csv(out, index=False, encoding="utf-8-sig")

print(df.to_string(index=False))
print("\nmax_share 分布：", m.max_share.round(3).value_counts().sort_index().to_dict())
print("注：ref_hit/model_hit 只在有多数的题上有定义，勿对全样本取均值。")
