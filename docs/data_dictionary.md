# Data Dictionary

This document describes every archived file, its fields, allowed values, and the
conventions used to record rankings. It mirrors the benchmark described in the
paper: *Outfit-Ranking Evaluation for Digital Wardrobes: Benchmark Construction
and Agreement Analysis of Reference Labels*.

## 1. Scope and sample

- The corpus comprises **82 cases**, each with five sub-items, giving **410 items**
  and three candidate outfits (A/B/C) per item.
- **Cases 23–29** (35 items) are excluded: their request texts recur across cases,
  and their images and source files are not archived, so they cannot be verified.
- The review comparison covers **Cases 1–22 and 30–43 (180 items)**.
- A subset of **36 items** was independently ranked by six annotators (R1–R6).
- Sample sizes at each processing stage are recorded in `data/sample_sizes.csv`
  (paper Table 3).

## 2. Ranking string syntax

Rankings are recorded as an ordered string over the candidate letters `A`, `B`, `C`:

- `>` means "is preferred over": `A>B>C`.
- `≈` marks a tie: `A≈B>C` (A and B are tied above C).
- The **first choice** is the first letter of the string; for a tie, it is the
  first letter of the tied group.
- A blank or unranked entry is recorded with `valid=FALSE` and must be treated as
  an invalid ranking for agreement metrics.

## 3. Files

Source snapshots are retained in `data/source/`; the derived tables under
`data/` are generated from them.

### 3.1 `data/cases.csv` — item-level master table

One row per item in the review master table.

| Field | Type | Description |
|---|---|---|
| `case_id` | string | Case identifier `C<n>` matching the item number prefix. |
| `item_id` | string | Sub-item index within the case. |
| `item_type` | enum | One of `whole_outfit`, `cross_scenario`, `item_replacement`, `item_completion`, `anchored_restyling`. |
| `request_text` | string | First-person user request: occasion and preferences. |
| `excluded` | `TRUE` / `FALSE` | Whether the item belongs to excluded Cases 23–29. |
| `in_review_comparison` | `TRUE` / `FALSE` | Whether the item is in the 180-item review comparison. |
| `has_hard_criteria` | `TRUE` / `FALSE` | Hard criteria annotated (versions B/C); not populated in this archive. |
| `has_fuzzy_intent` | `TRUE` / `FALSE` | Fuzzy intent annotated (versions B/C); not populated in this archive. |
| `source_file` | string | Provenance source snapshot. |
| `notes` | string | Context / prior-turn background text. |

### 3.2 `data/candidates.csv` — candidate outfits and annotation fields

One row per candidate (A/B/C) per item.

| Field | Allowed values |
|---|---|
| `case_id` | matches `cases.csv`. |
| `item_id` | Item identifier within the case. |
| `candidate` | `A` / `B` / `C`. |
| `outfit_quality` | `good` / `acceptable` / `poor`. |
| `fit_to_request` | `satisfied` / `partly` / `not satisfied`. |
| `recommendation` | `preferred` / `recommendable` / `not recommended`. |
| `rank_within_item` | `1` / `2` / `3`; ties allowed. |
| `one_sentence_reason` | Free text. |
| `change_direction` | `right` / `basically unchanged` / `reversed` / `N/A`; item-replacement items only. |
| `change_magnitude` | `just right` / `insufficient` / `excessive` / `N/A`; item-replacement items only. |
| `annotation_version` | `A` / `B` / `C`. |

Original Chinese labels map to English values as follows:

| Field | Chinese source | English archive value |
|---|---|---|
| outfit_quality | 好 / 可以 / 差 | good / acceptable / poor |
| fit_to_request | 满足 / 部分满足 / 不满足 | satisfied / partly / not satisfied |
| recommendation | 优先推荐 / 可推荐 / 不推荐 | preferred / recommendable / not recommended |
| change_direction | 右向 / 基本不变 / 反向 | right / basically unchanged / reversed |
| change_magnitude | 刚好 / 不足 / 过度 / 不适用 | just right / insufficient / excessive / N/A |

### 3.3 `data/reference_rankings.csv` — reference rankings

The reference ranking was produced independently by two makers; no disagreement
tally or adjudication step was applied.

| Field | Description |
|---|---|
| `case_id`, `item_id` | Item identifiers. |
| `maker1_rank` | First maker's ranking; not retained in the archived source (blank). |
| `maker2_rank` | Second maker's ranking; not retained in the archived source (blank). |
| `reference_rank` | Final reference ranking used in the study. |
| `reviewed_comment` | Substantive review comment; blank where the entry is a placeholder. |
| `rank_restored_from_field` | `TRUE` if the order was restored from the in-item rank field. |

### 3.4 `data/model_rankings.csv` — anonymous system rankings

The system under test is reported only through its recorded rankings; its name,
version, prompt, and parameters are not archived.

| Field | Description |
|---|---|
| `case_id`, `item_id` | Item identifiers. |
| `model_rank` | Ranking string produced by the anonymous system. |
| `output_stage` | `trial` / `after_prompt_freeze`. |
| `system_anonymous` | Always `TRUE`. |
| `note` | Any parsing or exclusion note for this entry. |

### 3.5 `data/annotator_rankings.csv` — six-annotator subset (long format)

One row per annotator per item for the six-annotator subset. The archived source
contains 40 items; four items belonging to Cases 23–29 (`23.2`, `25.2`,
`25.4`, `28.4`) are excluded from the reported 36-item subset and are also listed
in `excluded_cases.csv`. One entry (`23.2`, R3) is unranked and marked invalid.

| Field | Description |
|---|---|
| `case_id`, `item_id` | Item identifiers. |
| `annotator_id` | `R1` / `R2` / `R3` / `R4` / `R5` / `R6`. |
| `rank_string` | Annotator's ranking string. |
| `first_choice` | First-choice candidate letter. |
| `valid` | `TRUE` for a ranked entry; `FALSE` for blank/unranked. |

### 3.6 `data/excluded_cases.csv` — excluded Cases 23–29

| Field | Description |
|---|---|
| `case_id` | Excluded case identifier. |
| `item_type` | Item type of the case. |
| `exclusion_reason` | Why the case cannot be archived/verified. |

### 3.7 `data/sample_sizes.csv` — processing stages (paper Table 3)

Stage counts used to reproduce denominators and shares.

## 4. Annotation template versions

| Version | Cases | Content |
|---|---|---|
| A | 1–22 | Five evaluation fields; no hard criteria; fuzzy intent. |
| B | 30–43 | Hard criteria and fuzzy intent; annotation set empty; reference and model rankings held in the review document. |
| C | 44–103 | Hard criteria and fuzzy intent; item-replacement items additionally carry change direction and magnitude. |

## 5. Anonymization and privacy

- Annotators are recorded only as `R1`–`R6`; no names, contact details, or other
  identifying information are archived.
- No personal or sensitive participant information was collected.
- The anonymous system is identified by its recorded outputs only.

## 6. Reproducibility parameters

- Stratified sampling seed: `20261127`.
- Bootstrap resamples: 5000 replicates, seed `0`.
- Permutation resamples: 20000 replicates, seed `0`.
- Proportions are reported with numerator/denominator and Wilson 95% intervals;
- all p-values are uncorrected for multiple comparisons and are treated as
  descriptive, not confirmatory.

## 7. Archived coverage and known gaps

| Dataset layer | Archived in this package | Notes |
|---|---|---|
| Review master table (request texts, reference and model orders) | 180 review items (Cases 1–22, 30–43); 35 items from Cases 23–29 listed as excluded | Source: `data/source/穿搭标注_215题三方错配数据表.csv`. |
| Six-annotator rankings | 40 items × R1–R6 (240 rows; 239 valid) | Source: `data/source/标注一致性结论.json`. Four Cases 23–29 items are excluded from the reported 36-item subset. |
| Candidate annotation fields (quality / fit / recommendation / reason) | Partially populated; fully annotated entries are retained where present in the source | Coverage should be checked against the original case worksheets before deposit. |
| Per-maker independent reference orders | Not retained in the source; only the final reference order is archived | See `reference_rankings.csv` blank maker columns. |
| Model output stage (trial / after prompt freeze) | Not labelled per item in the source snapshot | Recorded as blank in `model_rankings.csv`. |
| Original candidate images | Not redistributed | Outfit images were collected from publicly available online sources and used for non-commercial academic evaluation; third-party copyright status was not verified individually, so no images are included in this archive. Images and source files for excluded cases are not retained. |
