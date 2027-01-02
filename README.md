# Household food insecurity, poverty and age as indicators for iron deficiency testing under limited capacity in US children aged 1–5 years: an assay-harmonized analysis of NHANES 2005–2023

> **Status:** manuscript prepared for journal submission; not yet published.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25308490.svg)](https://doi.org/10.5281/zenodo.25308490)

**Manuscript:** version 7.13 (analysis revision 9, amendments 1–5; v7.6 breastfeeding coding correction; v7.7 equal co-first authorship; v7.8 consistency fixes; v7.9 pre-submission corrections; v7.10 author list; v7.11 citation update; v7.12 supplement footnote correction; v7.13 author name spelling). Changes are listed in `docs/REVISION_LOG_V7.md`.

**Archive:** Zenodo, https://doi.org/10.5281/zenodo.25308490 (this DOI covers all versions and opens the latest one; each release is archived as a new version).

**Authors:** Yunus Bahadir (corresponding author, mryunusbahadir@gmail.com), Mustafojon Tursunbadalov and Muharrem Kendirci. All three authors contributed equally and share first authorship. HopeResearch, HopeInHands, Houston, Texas.

## Overview

Central question: how well do commonly available demographic and socioeconomic indicators identify iron deficiency in young US children when testing capacity is limited? The study uses the US National Health and Nutrition Examination Survey (NHANES) to answer six questions:

1. **Association:** Is household food insecurity associated with iron deficiency? This uses 2005–2020, the periods with both ferritin and the household food security scale.
2. **Targeting across capacities:** How many iron-deficient children are found when a given share of children (1–100%) is tested in the order set by food insecurity, poverty or age? Three definitions are used: WHO ferritin, AAP ferritin ≤20 µg/L and total body iron.
3. **Practical scale:** What do the differences mean per 100,000 children?
4. **Informative nonresponse:** How strong would blood-draw nonresponse have to be to change each conclusion? This uses delta-adjusted tipping points.
5. **Assay harmonization:** How many children change classification when ferritin from three instruments is harmonized?
6. **Independent validation:** Do the targeting findings hold in children from NHANES 1999–2004, who were not used in the primary analyses?

Prevalence estimates use all six NHANES periods with pediatric ferritin: 2005–06, 2007–08, 2009–10, 2015–16, 2017–March 2020 and August 2021–August 2023.

### Main results (from the frozen analysis; see the manuscript for full detail)

| Result | Estimate (95% CI) |
|---|---|
| Iron deficiency prevalence, children aged 1–5 years (n = 3,851) | 5.8% (4.7–7.0%) |
| Prevalence at 12–23 months / 24–35 months | 8.7% / 9.8% |
| Food insecurity and iron deficiency, adjusted OR (n = 3,302) | 0.70 (0.50–0.98) |
| Cases found when screening 25% of children: food insecurity / age 12–35 months / random selection | 21.0% (16.6–25.7) / 37.5% (31.4–44.1) / 25% |
| Extra iron-deficient children found by age vs food insecurity at 25% capacity, per 100,000 children | 964 (501–1,414) |
| Age vs food insecurity across 5–95% capacity | Simultaneous 95% band excludes 0 throughout; peak +20.3 points at 35% |
| Food insecurity vs random selection across 5–95% capacity | Point estimates below random at every capacity; simultaneous 95% band includes 0 throughout |
| δ for food-insecure nonrespondents at which the OR reaches 1 / food insecurity beats random / the age advantage falls to 2 points | 0.77 (OR 2.2) / 0.67 (OR 1.95) / 1.72 (OR 5.6) |
| Joint age-by-food-security nonresponse scenarios (75, each δ within ±0.83): age advantage ≤2 points / smallest value / lower limit ≤0 | 3 of 75 / −0.9 (−7.4 to 6.2) / 10 of 75 |
| Empirical δ for 602 partial respondents (blood count, no ferritin): all / food insecure | −0.10 (−0.29 to 0.10) / −0.19 (−0.54 to 0.14) |
| Validation, NHANES 1999–2004 (n = 2,120): age − FI at 25% / FI − random / FI OR | +11.7 (1.4 to 23.5) / +2.8 (−6.9 to 12.1) / 1.20 (0.50–2.24) |
| 2005–2010 iron-deficient cases reclassified by harmonization | 60 of 202 (30%) |

How to read these results: we found **no evidence that household food insecurity marks higher iron deficiency**. The inverse point estimate is **not robust** to plausible differential nonresponse, so it should not be read as lower risk. As a targeting rule, household food insecurity **did not demonstrate improved case capture compared with random selection across the evaluated testing capacities** (small improvements cannot be excluded). Age-based targeting retained a positive case-capture advantage within the evaluated benchmark ranges, although its magnitude fell below the prespecified threshold for practical importance in some joint nonresponse scenarios. These are cross-sectional associations and case-capture estimates. They are not causal effects and do not show any clinical benefit. Associations after 2020 could not be assessed, because the household food security scale was not released for 2021–2023.

## Repository structure

| Folder / file | Contents |
|---|---|
| `manuscript/` | `manuscript.pdf` (reading copy with title page), `manuscript_blinded.docx` and `title_page.docx` (submission files) |
| `supplementary/` | `supplementary_material.pdf` (methods details, Tables S1–S25 including STROBE and STROBE-nut, Figures S1–S3) |
| `code/` | Python and R analysis scripts (see the script map below) |
| `tests/` | `test_checks.py`: 78 automated statistical and methodological checks |
| `figures/` | Publication figures generated by the pipeline (PNG) |
| `tables/` | Generated statistical tables (CSV/JSON) behind every number in the manuscript |
| `docs/` | Version 7 revision log, questions for independent review, analysis plan (revision 9), MNAR report, guideline comparison, novelty report, **technical review document for a biostatistician**, three conference abstract drafts, before/after comparison, limitations, reproducibility report and execution logs, revision history, literature search log, reference verification, variable dictionary |
| `run_all.sh` | One-step reproduction pipeline |
| `requirements.txt` / `sessionInfo.txt` | Verified Python dependencies and the R session record |
| `CITATION.cff` | How to cite this work |

## How to reproduce

**Requirements:** Python 3.13 with the packages in `requirements.txt` (`pip install -r requirements.txt`); R 4.3.3 with survey 4.2.1, mice 3.16.0, haven 2.5.4 and jsonlite; `curl`; about 1 GB of disk space.

```bash
git clone https://github.com/ybyunus/pediatric-iron-deficiency-nhanes.git
cd pediatric-iron-deficiency-nhanes
bash run_all.sh            # full run, including the 1,000-replicate quantile bootstrap (~20 min)
SKIP_QR=1 bash run_all.sh  # faster (~5 min): reuses tables/quantile_boot.json
```

`run_all.sh` does the following, in order:
1. Downloads the public NHANES XPT files from wwwn.cdc.gov into `raw/` and `raw2/`.
2. Builds the analytic files in `data/` (`build.py`, `design.py`).
3. Runs every analysis, writing outputs to `results/`.
4. Reproduces Model C in R (`validate_R.R`, `compare_R.py`).
5. Runs the primary multiple imputation in R (`mi_mice.R`).
6. Rebuilds the analytic sample and primary estimates directly from the raw files in R (`independent_build.R`), without using any Python output.
7. Runs the automated checks, then copies the outputs to `tables/` and `figures/`.

NHANES data are public and are not redistributed here. `raw/`, `data/` and `results/` are git-ignored.

### Random seeds

All stochastic steps use fixed seeds, so results reproduce exactly:

| Step | Seed |
|---|---|
| Predictive-margin draws (`robustness.py`) | `default_rng(11)` |
| Primary multiple imputation (`mi_mice.R`) | `seed = 2026` |
| Earlier Bayesian-ridge imputation, shown for comparison (`robustness.py`) | `random_state = m`, `default_rng(100 + m)` |
| Harmonization uncertainty (`extended.py`) | `default_rng(2026)` |
| Quantile bootstrap (`qr_boot.py`) | `default_rng(7)` |
| Screening bootstraps and capacity curves (`revision3.py`, `revision4.py`, `screening_ipw.py`, `capacity.py`) | `default_rng(42)` |
| MNAR delta-adjusted analysis (`mnar.py`) | `default_rng(909)` |
| Empirical δ anchor (`nonresponse_anchor.py`) | `default_rng(2005)` |
| Validation (`validation_1999_2004.py`) | `default_rng(2004)` |

### Script map

| Stage | Scripts |
|---|---|
| Raw data to analytic file | `build.py`, `design.py`; independent R rebuild `independent_build.R` |
| Survey estimation (Taylor linearization, full-design domains, t(df)) | `survey.py` |
| Main results, tables and figures | `analyze.py`, `table1.py`, `figures.py`, `fig_prevalence.py`, `dag.py` |
| Sensitivity and robustness | `sensitivity.py`, `robustness.py`, `extended.py`, `qr_boot.py`, `mi_mice.R`, `revision3.py`, `revision4.py` |
| Diet and programs | `diet.py`, `mediation.py`, `breastfeeding.py`, `childfs.py`, `programs.py` |
| Screening | `revision3.py` (exam weights), `revision4.py` (other definitions), `screening_ipw.py` (nonresponse weights, refitted in every bootstrap replicate), `capacity.py` (curves 1–100%, simultaneous bands, scenarios per 100,000) |
| Informative nonresponse | `mnar.py` (delta-adjusted pattern-mixture tipping points), `nonresponse_anchor.py` (empirical δ from partial respondents) |
| Independent validation | `validation_1999_2004.py` (NHANES 1999–2004; BioRad ferritin bridged with the NCHS equations; files downloaded to `raw3/`) |
| Iron deficiency without anemia | `idna.py` |
| Revision-9 figures | `fig_rev9.py` |
| Verification | `validate_R.R`, `compare_R.py`, `independent_build.R`, `harmonization_check.py`, `tests/test_checks.py` |

## Verification performed

These checks were actually executed; see `docs/execution_log.md` and `docs/REPRODUCIBILITY_AND_TECHNICAL_VERIFICATION.md`.

- **Clean-room run (final, version 7.5).** On 15 December 2026, after the final edits, `bash run_all.sh` was run in an empty folder from a fresh download of all 87 NHANES files (72 primary and 15 for the 1999–2004 replication), without `SKIP_QR`. It regenerated the 1,000-replicate quantile bootstrap and every analysis and exited without error in 19 minutes. All 78 checks passed, and all 34 output files were byte-identical to the reported results. (An earlier version 7.2 clean-room run with 65 checks and 31 outputs is logged in `docs/execution_log_v7_2.txt`.) The version 7.6 breastfeeding correction changed one output (`tables/revision3.json`) and was re-checked with all 78 checks.
- **Python vs R.** Model C matched in R survey 4.2.1: coefficients agree to about 1e-9 and standard errors to about 1e-6.
- **Independent R reconstruction.** Starting from the raw files, it reproduced every sample size (7,150 / 4,074 / 3,851 / 3,302), the case counts, prevalence 5.83% (4.69–6.97) and OR 0.699 (0.500–0.976).
- **Ferritin harmonization.** Recomputing from the raw values reproduced the stored values to within 3 × 10⁻¹⁴.

## Questions for independent review

The numbers are computationally reproduced, but several statistical and interpretive choices need independent expert judgment (weights, bootstrap intervals, simultaneous bands, MNAR benchmarks and assumptions, the 2-point threshold, wording of the screening conclusions). They are listed in `docs/QUESTIONS_FOR_INDEPENDENT_REVIEW.md`, with equations in `docs/TECHNICAL_REVIEW_FOR_BIOSTATISTICIAN.md`.

## AI use disclosure

The authors used Claude (Anthropic) to assist with research planning, literature exploration, computational implementation, and manuscript preparation. The authors directed the research process and take full responsibility for the methodology, interpretation, accuracy, and scientific integrity of the work.

Models used: Claude Opus 5.5, Claude Opus 5.6 and Claude Sonnet 5.5, accessed through the claude.ai application in 2026. AI tools are not authors. The AI-assisted code was cross-checked computationally (Python versus R `survey`, an independent R reconstruction from the raw files, and 78 automated checks). The statistical methods are documented for review in `docs/TECHNICAL_REVIEW_FOR_BIOSTATISTICIAN.md`.

## Data and ethics

NHANES data are public and de-identified (National Center for Health Statistics). NHANES protocols were approved by the NCHS Research Ethics Review Board, and parents or guardians gave written informed consent. This secondary analysis required no further review.

## License

No license has been chosen yet. Until the authors add one, all rights are reserved.
