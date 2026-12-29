# Before-and-after comparison of materially changed results (revision 5)

"Before" is the revision-4 manuscript (13 Dec 2026, afternoon). "After" is this revision. National point estimates and intervals that already existed are **unchanged** (byte-identical outputs). The changes below are new analyses, corrected wording or removed content.

| Item | Before | After | Changes conclusion? |
|---|---|---|---|
| Title / scope | National + supplementary Harris County application | National only; Harris County archived | No (focus) |
| Harris County results (county 6.0%, tract AUC 0.58, Tables S16–S18, Figure S2) | In supplement | Removed | n/a |
| Screening, age 12–35 mo, 25% capacity, WHO | 37.5% (31.4–44.1), exam weights | Same, plus 35.6% (30.2–41.0) with nonresponse weights | No |
| Age − FI, 25%, WHO | +16.5 (8.8–24.2) | +14.1 (6.7–20.6) with nonresponse weights | No (still excludes 0) |
| Age − FI, 25%, AAP ≤20 | +12.9 (8.9–17.5) | +11.7 (7.8–15.5) with nonresponse weights | No |
| Age − FI, 25%, TBI | +23.2 (14.8–30.7) | +19.6 (12.4–25.7) with nonresponse weights | No |
| FI − random, all definitions/capacities | CI includes 0 | CI includes 0 with nonresponse weights | No |
| Poverty − random, TBI, 25% | +6.2 (0.5–13.7) | +5.7 (−0.4 to 13.6) with nonresponse weights | Weakens a minor, unreported finding |
| Hitachi 10 conversion | "12.001" | 12.0009 (exact 12.000941) | No |
| Rounding-sensitive children | "30 within 0.3 µg/L" | 30 within 0.3; 35 within the ±0.5 rounding interval, all not deficient | No |
| Simulation intervals | Unlabelled | Labelled as assay-uncertainty intervals, not confidence intervals | No |
| Literature | Bayoumi 2020 and Abunaja thesis not cited | Cited; comparison added; "null/inverse not unprecedented" | Novelty narrowed to screening comparison and reclassification |
| Intro gap statement | "across all NHANES cycles that measured ferritin" | Six periods for prevalence, five for FI; no "first" claim | Correction |
| Skalicky description | "urban emergency department" | "low-income infants and toddlers in Boston"; ID without anemia not associated | Correction |
| Bailey description | Cited for ferritin ID in WIC | Verified; described as a nutrient-adequacy analysis that also reported ferritin status | No |
| References | 30 (incl. Rice, ACS, PLACES) | 29 (Bayoumi and Abunaja added; Rice, ACS, PLACES removed) | n/a |
| Main text words | 3,507 | 3,792 | n/a |
| Automated checks | 30 | 40 | n/a |

---

# Revision 9 (scientific strengthening): before versus after

Previous version: `frozen_v1/` (results and documents as of revision 8). The primary specification is unchanged: sample, weights, definitions, Model C and cutoffs. Every revision-8 number that is reused was reproduced exactly; the 25% and 35% intervals use the same replicates.

| Item | Before (revision 8) | After (revision 9) |
|---|---|---|
| Title | "Reassessing household food insecurity as a marker of iron deficiency…" | "Household food insecurity, poverty and age as indicators for iron deficiency testing under limited capacity…" (reframed around screening) |
| Central question | Association plus equal-capacity comparison at 25% and 35% | How well commonly available indicators identify ID when testing capacity is limited (5 aims) |
| Screening comparison | 2 capacities (25%, 35%) | Curves at 1–100%; pointwise and sup-t simultaneous bands; tables at 10/25/35/50/75/100% (Fig 4, S3; Tables S21a–b) |
| Practical translation | None | Scenarios per 100,000 children with joint bootstrap uncertainty (Table S22) |
| Nonresponse | IPW (MAR given covariates) | IPW + delta-adjusted pattern-mixture tipping points (Fig 5, S2; Table S20) |
| Food insecurity association | "no evidence that food insecurity marks higher ID" (inverse OR 0.70) | Same estimate. **Conclusion weakened:** the inverse direction is not robust, because the OR reaches 1 at δ = 0.77 (OR 2.2) for food-insecure nonrespondents. Now stated as "no evidence of higher risk, not evidence of lower risk" |
| FI vs random | No demonstrated improvement at 25%/35% | Did not demonstrate improved case capture across capacities (point estimates below random; simultaneous bands include 0); FI beats random at δ ≥ 0.67 among FI nonrespondents |
| Age vs FI | +16.5 points at 25% (8.8–24.2) | Same; simultaneous band excludes 0 at 5–95%; direction preserved with each δ within ±0.83, but size can fall to 1.7 points (below the 2-point threshold) in a joint scenario |
| IDNA | Not reported | Brief context: 82% of ID children not anemic (Table S23); identified as replication of White 2005 |
| Guidelines | AAP 2026 cited for CBC + ferritin | Verified AAP 2026 (FI named once as a nonmedical driver for risk-based screening), ASH 2026, USPSTF 2015, Bright Futures, WHO, AAP food security policy (Table S24) |
| Novelty | Literature log, P1–P5 | + P6–P8 and closest-publication table with classifications (Table S25; NOVELTY_REPORT.md) |
| References | 32 | 35 (+AAP food security 2015, USPSTF 2015, Leacy 2017, White 2005; −Bailey 2021, no longer cited) |
| Figures / tables | 3 / 6 (+S1, S1–S19) | 5 / 6 (+S1–S3, S1–S25) |
| Word count | abstract 247, main 4,015 | abstract 248, main 4,946 (limit 5,000) |
| Automated checks | 40 | 55 |
| Pipeline run | Clean room with pre-copied raw files; QR bootstrap reused | Clean room with a fresh CDC download and the full QR bootstrap (see REPRODUCIBILITY_REPORT.md) |


# Version 7 (14 December 2026): peer-review corrections, no new analyses

| Item | Before | After |
|---|---|---|
| Supplement title | Previous title | Matches the manuscript; also CITATION.cff and README |
| FI screening wording | "did not identify more … than random selection" | "did not demonstrate improved case capture compared with random selection across the evaluated testing capacities"; point estimates (below random) kept separate from inference (simultaneous bands include 0) |
| Binary-rule curve after exhaustion | "rises at the random-selection rate" / "parallel to random" (incorrect) | Slope = prevalence in unflagged group ÷ overall prevalence (age 0.74, FI 1.05). The implementation was already correct; a new automated check verifies the slopes |
| MNAR labels | modest / large / extreme | Benchmark sensitivity ranges (|δ| ≤ 0.41, ≤ 0.83) with explicit δ and OR; stated not to be plausibility estimates |
| MNAR screening robustness | "robust except under extreme assumptions" | Direction preserved within benchmarks; size fell to 1.7 points (below the 2-point threshold) in a joint scenario; FI beats random at δ ≥ 0.67; not robust to every pattern |
| Poverty maximum (TBI) | 7.0 points (5% grid) | 7.1 points (1% grid, consistent with the other curve maxima) |
| Consultant acknowledgment | Note removed | Permission confirmed 14 Dec 2026; acknowledgment removed 28 Dec 2026 at the corresponding author's instruction |
| Results | — | No statistical estimate changed. Figure 5 axis labels changed only |
| Automated checks | 55 | 57 |

# Version 7.1 (14 December 2026): three remaining weaknesses

| Item | Version 7 | Version 7.1 |
|---|---|---|
| External validation | None | NHANES 1999–2004, 2,120 children; age advantage replicated (+11.7, 1.4–23.5); FI no better than random replicated; inverse OR not replicated (1.20) |
| MNAR evidence | Benchmarks only | Plus an empirical δ from 602 partial respondents (−0.10; food-insecure −0.19), far from the tipping points |
| Literature | PubMed P1–P8 | Plus web searches W1–W4; related Zenodo archive logged |
| Factual error | "Every cycle that released pediatric ferritin" | Corrected: 1999–2004 also has it and is used for validation |
| References / checks | 35 / 57 | 36 / 64 |
| Primary results | — | Unchanged |
