# Reproducibility report (version 7.2)

## Final run (version 7.2, after the rounding-precision fix)
- **Date:** 14 December 2026, 18:00:18–18:21:59 UTC (21 min 40 s). Empty folder containing only `code/`, `tests/` and `run_all.sh`; no `SKIP_QR`.
- All 87 NHANES files were freshly downloaded and were byte-identical to those used.
- Exit status 0. **65 of 65 automated checks passed**. These include the new check that values shared between Table 5/S15 and S21a agree to the printed decimal.
- All 31 output files were byte-identical to the files behind the manuscript and supplement.
- Log: `docs/execution_log_v7_2.txt`.

## Earlier run (version 7.1)
- **Date:** 14 December 2026, 16:11:20–16:34:31 UTC (23 min 11 s). Empty folder containing only `code/`, `tests/` and `run_all.sh`; `bash run_all.sh` with no `SKIP_QR`.
- All 87 NHANES files were freshly downloaded: 72 primary files plus 15 from 1999–2004 for validation. All were byte-identical to those used.
- Exit status 0. **64 of 64 automated checks passed.**
- All 31 output files were byte-identical to the files behind the manuscript and supplement, including `validation_1999_2004.json` and `nonresponse_anchor.json`.
- Log: `docs/execution_log_v7_1.txt`.

## Earlier run (version 7)
- **Date:** 14 December 2026, 13:08:24–13:30:44 UTC (22 min 21 s). Empty folder containing only `code/`, `tests/` and `run_all.sh`; `bash run_all.sh` with no `SKIP_QR`.
- All 72 NHANES files were freshly downloaded from CDC and were byte-identical to those used.
- The 1,000-replicate quantile bootstrap was regenerated (0 failed replicates).
- Exit status 0. **57 of 57 automated checks passed** (2 new checks for capacity-curve slopes).
- All 29 output files were byte-identical to the files behind the manuscript and supplement, including the relabelled Figure 5.
- Log: `docs/execution_log_v7.txt`.

## Earlier run (revision 9, before the version-7 text corrections)
- **Date:** 14 December 2026. Start 06:34:42 UTC, end 06:55:10 UTC (20 min 28 s wall time).
- **Environment:** an empty folder (`cleanroom/`) containing only `code/`, `tests/` and `run_all.sh`. No raw data, intermediate files or results were present beforehand.
- **Command:** `bash run_all.sh`, with `SKIP_QR` **not** set.
- **Download step exercised:** all 72 NHANES XPT files (60 in `raw/`, 12 in `raw2/`) were downloaded from wwwn.cdc.gov. All 72 were byte-identical to the files used for the manuscript.
- **Steps executed:**
  - build, design, analyze, diet, mediation, breastfeeding, childfs, programs, sensitivity, table1, figures, fig_prevalence, robustness, dag, extended, revision3, revision4, harmonization_check, screening_ipw, **capacity, mnar, idna, fig_rev9** (new);
  - R validation (validate_R.R, compare_R.py), multiple imputation (mi_mice.R), independent R reconstruction (independent_build.R);
  - **quantile-regression bootstrap with 1,000 replicates, regenerated with no cache** (0 failed replicates);
  - automated checks.
- **Result:** exit status 0. **55 of 55 automated checks passed** (40 earlier checks plus 15 new ones for MNAR, capacity, scenarios and IDNA).
- **Outputs:** all 29 files in `results/` (tables, JSON, CSV and figures, including `quantile_boot.json`, `mnar.json`, `capacity.json`, `idna.json`, `fig4_capacity.png`, `fig5_mnar.png`, `figS2`, `figS3`) were **byte-identical** to the files behind the manuscript.
- **Log:** `docs/execution_log_revision9.txt` (verbatim console output, 1,007 lines).

## Software (checked in the running environment)
- Python 3.13.18: numpy 2.5.3, pandas 3.0.5, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, matplotlib 3.11.2, patsy 1.0.3.
- R 4.3.3: survey 4.2.1, mice 3.16.0, haven 2.5.4.

## Seeds
| Step | Seed |
|---|---|
| robustness.py | default_rng(11); comparison imputation random_state = m, default_rng(100+m) |
| mi_mice.R | 2026 |
| extended.py (harmonization uncertainty) | default_rng(2026) |
| qr_boot.py | default_rng(7) |
| revision3.py, revision4.py, screening_ipw.py, **capacity.py** | default_rng(42) (capacity aligned to the same replicates; plan amendment 1) |
| **mnar.py** | default_rng(909) |
| **nonresponse_anchor.py** | default_rng(2005) |
| **validation_1999_2004.py** | default_rng(2004) |

## Statistics verified by automated checks (new in revision 9)
- The MNAR sample adds up: 3,302 + 2,426 = 5,728.
- At δ = 0 the MNAR model reproduces the complete-case OR.
- The OR is monotone in δ.
- Every bootstrap interval contains its point estimate.
- The tipping point lies in the expected range.
- In the capacity curves, random selection equals capacity, curves are nondecreasing and end at 100%, and a binary rule is linear after exhaustion.
- At 25% capacity the curves reproduce the published Table 5 values.
- Simultaneous bands are at least as wide as pointwise ones.
- Scenario arithmetic is exact: found + missed = cases, and random selection finds capacity × cases.
- IDNA sensitivity plus the non-anemic share equals 100%, and the ID prevalence equals the published value.

## Scope of the computational reproduction
The run shows that the public data plus this code reproduce every reported number. The statistical methods, equations and judgment calls are documented in `TECHNICAL_REVIEW_FOR_BIOSTATISTICIAN.md`.

## AI disclosure (revised 14 December 2026, author-supplied wording)
Manuscript Acknowledgements, Supplementary methods and README: "The authors used Claude (Anthropic) to assist with research planning, literature exploration, computational implementation, and manuscript preparation. The authors directed the research process and take full responsibility for the methodology, interpretation, accuracy, and scientific integrity of the work." Each is followed by the verified models (Claude Opus 5.5 and Claude Sonnet 5.5, claude.ai, 2026), a statement that AI tools are not authors, and a description of the computational cross-checks.

## Clean-room run, version 7.4 (14 December 2026)
- Fresh directory, all 87 public files downloaded again; `bash run_all.sh` ran in 20 min 4 s with exit status 0.
- **75 of 75 automated checks passed**, including 10 new checks for Amendment 4 (inflammation samples, joint nonresponse grid, assay propagation, thresholds, comparators).
- All 33 output files are byte-identical to the working copy. The raw files are identical; the working copy holds one extra, unused file (DSQ2_D).

## Clean-room run, version 7.5 (15 December 2026)
- Fresh download of all 87 files; 18 min 52 s; exit 0; **78/78 checks passed**; all 34 outputs byte-identical to the working copy.
