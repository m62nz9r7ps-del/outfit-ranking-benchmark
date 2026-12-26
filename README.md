# Outfit-Ranking Benchmark for Digital Wardrobes — Archived Dataset and Analysis Scripts

**Paper:** *Outfit-Ranking Evaluation for Digital Wardrobes: Benchmark Construction
and Agreement Analysis of Reference Labels*

**Author:** E Qiqige, School of Fashion Management, Beijing Institute of Fashion
Technology, Beijing, China.

## Overview

This repository archives the benchmark and analysis materials supporting the
paper. It contains item-level reference and model rankings, request texts, the
six annotators' independent rankings, all annotation fields, and the analysis
scripts used to compute agreement and ranking-agreement metrics.

- **82 cases**, **410 items**, three candidate outfits (A/B/C) per item.
- **180-item** review comparison (Cases 1–22 and 30–43).
- **36 items** independently ranked by six annotators (R1–R6).
- Metrics: first-choice agreement, nominal/weighted κ, Fleiss' κ, majority first
  choice, match proportion (Wilson intervals), McNemar test, Kendall's τ_b and
  percentile distances among annotator pairs.

## Contents

```
├── data/
│   ├── cases.csv               # Item-level master table (review + excluded flags)
│   ├── candidates.csv          # Candidate outfits and annotation fields
│   ├── reference_rankings.csv  # Final reference ranking (per-maker orders blank)
│   ├── model_rankings.csv     # Anonymous system recorded rankings
│   ├── annotator_rankings.csv  # R1–R6 independent rankings (40 archived; 36-item subset)
│   ├── excluded_cases.csv      # Excluded Cases 23–29 and reasons
│   ├── sample_sizes.csv        # Stage sample sizes (paper Table 3)
│   └── source/                 # Input snapshots used by the scripts
├── analysis/                   # Scripts, archived outputs, reproduction notes
├── docs/
│   └── data_dictionary.md       # Field dictionary, allowed values, conventions
├── CITATION.cff                 # Citation metadata
├── LICENSE-DATA                 # Dataset licence (CC BY 4.0)
└── LICENSE-CODE                 # Script licence (MIT)
```

## Coverage

The archived tables cover the 180-item review comparison and the six-annotator
subset. Populated fields and known gaps are listed in `docs/data_dictionary.md` §7;
per-maker independent reference orders and per-item model-output stage labels are
not retained in the source and are left blank in the corresponding tables.

## Data conventions

- Rankings use a ranking string over `A`/`B`/`C`: `>` = preferred over,
  `≈` = tie (e.g. `A>B>C`, `A≈B>C`). See `docs/data_dictionary.md` §2.
- Annotators are anonymized as `R1`–`R6`; no identifying information is archived.
- Cases 23–29 are excluded: their request texts recur across cases, and their
  images and source files are not archived and cannot be verified.
- The anonymous system under test is described only through its recorded
  rankings; its name, version, prompt, and parameters are not archived.
- Original outfit images are **not redistributed**. They were collected from
  publicly available online sources and used for non-commercial academic
  evaluation; third-party copyright status was not verified individually, so the
  archive contains rankings, texts, annotation fields, and scripts only.

## Reproduction

See `analysis/README.md` for the script layout, required environment, and
reproduction steps. Sampling and resampling seeds are listed in
`docs/data_dictionary.md` §6.

## Licence

- **Dataset:** CC BY 4.0 — see `LICENSE-DATA`.
- **Analysis scripts:** MIT — see `LICENSE-CODE`.

## Citation

If you use this dataset, please cite the paper and this archived record. The
Zenodo DOI and paper citation will be added to `CITATION.cff` once the archived
record is minted.

## Contact

Corresponding author: E Qiqige (Beijing Institute of Fashion Technology).
