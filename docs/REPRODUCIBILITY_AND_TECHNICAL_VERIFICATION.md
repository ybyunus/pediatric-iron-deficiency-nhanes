# Reproducibility and technical verification report (revision 5, 13 December 2026)

## Execution record

- `SKIP_QR=1 bash run_all.sh` (the national pipeline only; geography archived) ran on 13 Dec 2026 in 3 min 51 s, exit code 0. The log is `results/run_log.txt`.
- `tests/test_checks.py`: **40 passed, 0 failed**.
- The 1,000-replicate quantile bootstrap (`qr_boot.py`) was **not rerun this round**. Its inputs did not change, and `results/quantile_boot.json` comes from the earlier full run, which had no failed replicates.
- Every regenerated JSON/CSV in `results/` is byte-identical to the previous run and to the pre-revision backup. Removing the Harris County analysis did not change any national result.
- Software: Python 3.13 (numpy 2.5.3, pandas 3.0.5, scikit-learn 1.9.1, scipy 1.18.1, statsmodels 0.15.0); R 4.3.3 (survey 4.2.1, mice 3.16.0, haven 2.5.4); Ubuntu 24.04.

## Independent reconstruction in R from raw files

`code/independent_build.R` reads the raw NHANES XPT files with haven and never touches the Python analytic file. It applies eligibility, weights, the ferritin conversion, cutoffs, the CRP exclusion and the full design, then fits Model C.

| Quantity | Python pipeline | Independent R |
|---|---|---|
| Examined children 1–5 y | 7,150 | 7,150 |
| With ferritin and hemoglobin | 4,074 | 4,074 |
| Excluded, CRP >5 mg/L | 223 | 223 |
| Analytic (by cycle 631/638/746/705/888/243) | 3,851 | 3,851 (identical by cycle) |
| Iron-deficient cases | 235 | 235 |
| Model C n (cases) | 3,302 (202) | 3,302 (202) |
| Prevalence, % (95% CI), df | 5.8 (4.7–7.0), 102 | 5.83 (4.69–6.97), 102 |
| Prevalence by age 12–23 / 24–35 / 36–71 mo | 8.7 / 9.8 / 4.1 | 8.70 / 9.78 / 4.09 |
| Food insecurity OR (95% CI), df | 0.70 (0.50–0.98), 87 | 0.699 (0.500–0.976), 87 |

Caveat: both scripts were written with AI assistance from the same specification. They agree on implementation, but an error shared by both, such as a wrong reading of NCHS documentation, would not be caught. An independent human analyst is still needed.

## Code audit checklist

| Item | Finding | Evidence |
|---|---|---|
| Raw merges and IDs | One-to-one SEQN merges within cycle; `assert SEQN.is_unique`; left joins keep all examined children | build.py; R rebuild matched counts |
| Cycle eligibility | All six cycles that released ferritin for ages 1–5 (none for 2011–2014) | FERTIN docs |
| Age and thresholds | Exam-age months where released; 2017–20 by screening age; WHO ferritin strict (<12 under 60 mo, <15 from 60 mo); WHO 2024 Hb; AAP inclusive (≤20); TBI <0 | Tests 1–10, 28–32 |
| Units | Ferritin ng/mL = µg/L; CRP mg/dL × 10 (2005–10) → mg/L; sTfR mg/L; Hb g/dL | NCHS docs; build.py |
| Missing data | 7/9 codes mapped to missing; no missing-to-zero conversion (test) | test_checks |
| Food security coding | FSDHH 3–4 = insecure; not released 2021–23 (set missing, not imputed from the adult scale) | build.py |
| Weights | WTMEC2YR / WTMECPRP × years/13.2; WTPH2YR for 2021–23 labs; WTDRD1/WTDRD1PP × years/13.2 for diet; exam weight preserved separately | build.py; tests |
| Strata/PSU | Cycle-prefixed, nested; 202 PSUs in 100 strata, ≥2 PSUs per stratum | design_psus.csv; tests |
| Domain estimation, Taylor variance, df | Full-design domain variance; t(df); df 102 / 87 | R survey agreement to ~1e-6 |
| Nonresponse weighting | Survey-weighted logistic response model; with and without food security; refitted per replicate for screening | revision4.py, screening_ipw.py |
| Ferritin harmonization | Published equations applied without rounding; recomputation max difference 2.8 × 10⁻¹⁴; exact boundary values tested | harmonization_check.py |
| sTfR / TBI | Flowers = 1.5 × Roche + 0.35; TBI = −[log10(sTfR·1000/ferritin) − 2.8229]/0.1207 | build.py; Gupta 2016 equation |
| BRINDA | Pooled slope, 10th-percentile CRP reference, adjust only above reference; no AGP | sensitivity.py |
| Multiple imputation | mice: PMM (income), logistic (binary); 20 × 20 iterations; Rubin + Barnard–Rubin | mi_mice.R |
| Bootstrap | Rao–Wu rescaled, n_h − 1 PSUs per stratum with replacement, 500 (screening) / 1,000 (quantile) | revision3/4, screening_ipw, qr_boot |
| E-values | From the adjusted prevalence ratio and its upper limit | robustness.py |
| Screening / tie filling | Boundary group screened in proportion to remaining capacity (= expected value under random tie filling); random order gives exactly c; a perfect rule finds all cases | tests |

## Rounding sensitivity

All 2,015 ferritin values for 2005–2010 are integers. Hitachi 10 → 12.0009 µg/L; E170 11 → 12.0933. Thirty children lie within 0.3 µg/L above a cutoff. Thirty-five could change classification within ±0.5, and all are currently not deficient, so rounding can only raise 2005–2010 prevalence. The simulation intervals (e.g. 7.1%, 6.6–7.6%) describe assay and rounding uncertainty, not sampling error.

## Unresolved items

See `UNRESOLVED_LIMITATIONS.md`.

## GitHub packaging run (13 December 2026)

- **Missing build step fixed.** Packaging found that `data/design_psus.csv` (the full NHANES strata/PSU structure used for variance estimation and the bootstrap) was read by the code but created by no script in the pipeline. Added `code/design.py`, which rebuilds it from the complete DEMO files in order of first appearance. Its output was byte-identical to the file used for all reported results, so no result changed.
- **Clean-room run.** In a fresh copy of the repository, `SKIP_QR=1 bash run_all.sh` exited with status 0, and 40 of 40 checks passed. All 18 table files and all figures were byte-identical to the frozen results.
- **Not exercised in that run:** the download step (raw files were pre-copied) and the 1,000-replicate quantile bootstrap. The full log is in `docs/execution_log.md`.
- **Environment checked:** Python 3.13.18; numpy 2.5.3; pandas 3.0.5; scipy 1.18.1; scikit-learn 1.9.1; statsmodels 0.15.0; patsy 1.0.3; matplotlib 3.11.2; R 4.3.3; survey 4.2.1; mice 3.16.0; haven 2.5.4; jsonlite 1.8.8.
