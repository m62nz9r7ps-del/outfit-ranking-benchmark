# Analysis Scripts — Reproduction Notes

## Environment

- Python 3.10+; install dependencies: `pip install -r requirements.txt`.
- All agreement statistics are computed locally from the archived rankings; no
  model API call is required.

## Layout

```
analysis/
├── code/
│   ├── study2.py              # Inter-annotator agreement + three-way comparison
│   ├── 03_threshold.py       # Majority-threshold robustness
│   ├── annotation_agg.py      # Aggregate rater inputs into master table + stats
│   ├── annotation_report.py   # Build the per-question summary workbook
│   ├── figures.py             # Agreement figures (CN labels)
│   └── figures_en.py          # Agreement figures (EN labels)
├── outputs/                   # Archived result tables (committed)
└── ../data/source/            # Input snapshots used by the scripts
```

## Scripts

| Script | Purpose | Reads | Writes |
|---|---|---|---|
| `study2.py` | Per-rater stats, pairwise κ/weighted κ, Fleiss' κ, majority hits, pairwise τ dispersion | `data/source/标注一致性结论.json` | `outputs/per_rater.csv`, `pairwise.csv`, `majority.csv`, `human_pairs_tau.csv`, `dispersion.csv`, `study2_summary.json` |
| `03_threshold.py` | Majority-threshold sensitivity (half / two-thirds / five-sixths / unanimity) | `outputs/majority.csv` | `outputs/threshold_sensitivity.csv` |
| `annotation_agg.py` | Parse rater inputs into a master table and agreement stats | intermediate rater text (`/tmp/anno/`) | `master.csv`, `stats.json` |
| `annotation_report.py` | Render the per-question summary workbook | `master.csv`, `stats.json` | summary `.xlsx` |
| `figures.py` / `figures_en.py` | Agreement panels: pairwise κ, majority hits, τ dispersion | `outputs/*.csv`, `study2_summary.json` | figure files |

## Input snapshots (`data/source/`)

- `标注一致性结论.json` — authoritative per-question record: reference/model
  orders, six rater orders, votes, majority, flags.
- `标注回收_六人明细.csv` — flat four-column-per-rater snapshot of the same.
- `穿搭标注_215题三方错配数据表.csv` — review master table: request texts,
  reference and model orders, candidate rationales.

## Reproduction steps

1. Install dependencies.
2. From `analysis/`, run: `python3 code/study2.py` (regenerates the `outputs/`
   agreement tables from the archived JSON).
3. Run `python3 code/03_threshold.py` for the threshold sensitivity table.
4. Figure scripts read the committed `outputs/` tables.

## Notes

- `study2.py` inputs are resolved relative to `data/source/` in this archive.
- `annotation_agg.py` / `annotation_report.py` were adapted from an interim
  pipeline: they read staged rater text from a scratch directory and write the
  summary workbook to a local path; adjust the `BASE`/`RDIR`/`OUT` constants at
  the top of each script before re-running the workbook step.
- `figures.py` also renders a popularity-decile panel from a separate
  behavioural-data study; those inputs are not part of this outfit-ranking
  archive. The agreement panels depend only on the committed `outputs/` tables.
- Sampling and resampling seeds are listed in `docs/data_dictionary.md` §6.

## Archived outputs

`outputs/` contains: `per_rater.csv`, `pairwise.csv`, `majority.csv`,
`human_pairs_tau.csv`, `dispersion.csv`, `study2_summary.json`,
`threshold_sensitivity.csv`.
