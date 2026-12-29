# Revision checklist and response matrix (second external review, 13 December 2026)

Backup of the pre-revision project: `backup_v2_20261213/` (code, results, paper sources).
Rerun: `bash run_all.sh` (about 25 minutes; `SKIP_QR=1` reuses the quantile bootstrap). 28 automated checks pass.

## Results that changed

| Quantity | Before | After | Why |
|---|---|---|---|
| Analytic n / association n | 3,837 / 3,294 | 3,851 / 3,302 | Population defined by age at screening (NHANES lab domain); exam age used for cutoffs |
| Model C OR | 0.70 (0.50–0.97) | 0.70 (0.50–0.98) | t(87) intervals, full-design domain variance |
| Screening, food insecurity vs random | "fewer than chance" | −4.0 points (−8.4 to +0.7): no better than chance | Bootstrap uncertainty |
| E-value | 2.2 / 1.2 (OR) | 2.14 / 1.19 (prevalence ratio) | PR-based |
| Harris County prevalence | 5.2% (3.9–7.2) | 6.0% (4.0–9.0) | Tract model refitted on all six cycles (previously 2005–2020 only, contrary to the stated period); Hispanic-Black overlap removed |
| Tract model AUC | 0.615 | 0.59 (0.57–0.60), Brier skill 0.6% | Repeated PSU-grouped CV with constant baseline |
| "Children ranking reaches 42% vs 21%" | headline | mechanical (constant baseline 43%); at equal children reached, prevalence ranking 24.5% vs poverty 18.5% vs random 20% | Equal-population comparison |
| Harris County section | main result + map | exploratory; map moved to Supplementary Figure S2 | Little predictive skill |

## Response to each item

| # | Item | Action | Where |
|---|---|---|---|
| 01 | Weighting and target populations | Weights documented per cycle (WTMEC2YR, WTMECPRP 3.2 y, WTPH2YR for 2021–23 labs); estimands per analysis stated; nonresponse weights applied only to 2005–2020 (phlebotomy weight already adjusts 2021–23). Bug fixed: exam weights for 2021–23 had been overwritten by phlebotomy weights in the selection analysis. | Methods; Supp methods "Weights" |
| 02 | Variance, df, domains | Full-design domain estimation implemented; t(df) intervals (102 / 87); R comparison of coefficients, SEs, CIs, df | survey.py; compare_R.py; Table S19 |
| 03 | Screening uncertainty | 500 Rao–Wu replicates; sensitivity, specificity, PPV, NPV, capture at 25/35%; paired contrasts; random selection relabeled (not universal screening) | revision3.py; Table 5; Table S15a |
| 04 | ACS cells | Hispanic-Black overlap removed using B03002 tract shares; residual negatives (40 cells, 1,268 children) reported | poststrat.py; Supp methods |
| 05 | Missing milk | Common valid-recall sample with dietary weights; missing as low and as high | Table S15b |
| 06 | Selection | Three-group comparison (included, no blood, CRP >5); missing blood by age and FS; IPW model, weight range, effective n, balance | Tables S1, S13 |
| 07 | Bridging uncertainty | Labeled approximate; correlated and independent-intercept versions; distinguished from measurement error | Table S9; Supp methods |
| 08 | Integer rounding | Uniform ±0.5 rounding simulation; explanation of deterministic estimate at lower edge | Table S9; Results |
| 09 | Missing CRP | Wording corrected ("without CRP above 5", direction of bias unknown); measured-CRP and BRINDA analyses | Methods; Supp methods; Table 4 |
| 10 | Definitions | Exam-age variables per cycle; boundary unit tests; altitude not available (stated) | build.py; tests; Methods |
| 11 | BRINDA | Procedure documented (pooled slope, 10th percentile reference, CRP only, assay differences) | Supp methods |
| 12 | sTfR / TBI | Assays, crossover documentation, Flowers conversion and TBI formula with units | Supp methods |
| 13 | FS harmonization | Weighted cross-tab and kappa (0.92); 2021–23 cases by PSU | Tables S7, S12 |
| 14 | DAG and estimands | Caption fixed (insurance not in minimal set); estimands defined; minimal model reported in Results | Figure S1; Table S3; Results |
| 15 | Multiple imputation | Software, model, iterations, bounds, missingness %, Bernoulli draws, Rubin + Barnard–Rubin df, FMI | Table S6; Supp methods |
| 16 | Quantile bootstrap | 1,000 Rao–Wu replicates, normal and percentile intervals, 0 failures; conditional interpretation | qr_boot.py; Table S11 |
| 17 | E-values | Recomputed from unrounded prevalence ratio; caveats stated | Table S4 |
| 18 | Prediction | Constant, age, age+poverty, tract, full, boosting; Brier skill; calibration; repeated PSU-grouped CV | predict.py; Table S16 |
| 19 | Geographic targeting | Equal-tract and equal-children comparisons; constant baseline; claim rewritten | Results; Table S17 |
| 20 | ACS simulation | MOE/1.645, independence, truncation and its effect documented | Supp methods |
| 21 | Tract age composition | Limitation stated; equal-years sensitivity (6.3%) | Supp methods |
| 22 | Period heterogeneity | Interaction from Model C specification (P = 0.14) reconciled with stratified models; no heterogeneity claim | Results; Table S5 |
| 23 | Explanatory analyses | Identical samples for every factor | revision3.py; Table 6 |
| 24 | Rule optimism | Milk rule labeled post hoc/exploratory; period validation | Methods; Table S15c |
| 25 | Conclusions | "No evidence of higher risk"; upper limits stated; no equivalence claimed | Abstract; Discussion; Conclusions |
| 26 | Literature search | Documented log; Park 2009 credited; unpublished thesis flagged | docs/literature_search_log.md |
| 27 | Reference audit | Table of all references; unverifiable reference removed; DOIs not confirmed were replaced by PubMed links | docs/reference_verification.md |
| 28 | Journal compliance | Abstract 247 words, main 3,530, 30 refs; blinded manuscript and separate title page; STROBE with subitems | Files; Table S21 |
| 29 | Minor issues | Table order fixed; Table S9 / text reconciled; effective n capped; "two in five" → 43.0%; forest plot separates outcomes; map north arrow and scale; Holm adjustment; data statement for reviewers | Throughout |
| 30 | Code audit | Clean rerun from raw downloads; SEQN uniqueness asserted; age-source bug fixed | run_all.sh; build.py |
| 31 | Automated tests | 28 checks | tests/test_checks.py |
| 32 | Deliverables | This file, change log above, literature log, reference table, R comparison | docs/ |

## Still for the team (cannot be done here)

1. Independent biostatistician review of the code (strongly recommended).
2. Twins rerun `run_all.sh` on their own machine and record any changes in the AI disclosure.
3. Documented PubMed/Scopus search; read the CSUSB thesis.
4. Read the AAP 2026 full text and Jun 2021 to confirm the cited statements.
5. Create the GitHub repository and Zenodo DOI; the data statement promises reviewer access at submission.
6. Decide whether to keep the exploratory Harris County section or move it to a separate paper.

## Revision 4 (third external review, 13 Dec 2026)

| Item | Response | Where |
|---|---|---|
| M1 ACS cells exceed tract totals | Constrained proportional adjustment: residual set to 0 and the three named groups rescaled so the four cells equal the B17020 tract total. Before: 396,059 vs 394,790; after: 394,790, zero discrepancy (40 cells rescaled). Estimates unchanged to 0.1 point. | poststrat.py; Supp. methods; test added |
| M2 Food security missing from nonresponse model | Two added response models (FS secure/insecure/missing; four-level FS + WIC + insurance). OR 0.70 (0.51–0.97) and 0.71 (0.51–0.97); balance on FS restored (20.3% vs 20.3%). | revision4.py; Table S13 |
| M3 MI method | Redone in R mice: PMM for income, logistic for binary covariates, weight and cycle in imputation model, full-design analysis, Barnard–Rubin df. OR 0.75 (0.53–1.06); earlier approximation kept for comparison. | mi_mice.R; Table S6 |
| M4 Age classification | Clarified: 39 children (all from cycles with exam age, none from 2017–20) defined by screening age; 2017–20 groups use screening age. Excluding them: OR 0.70 (0.50–0.98), prevalence 5.9%. | Methods; Supp. methods; Table S6 |
| M5 Screening under other definitions | Repeated at ferritin ≤20 and TBI <0. Same ranking: FI not different from random; age beats FI by 12.9 and 23.2 points. | revision4.py; Table S15d; Results |
| M6 Validation sample differs | Added panel B: CV on exactly the final model's population (n = 3,536, six cycles). Tract AUC 0.58, Brier skill 0.2% (−0.6 to 0.7). | predict.py; Table S16 |
| M7 Bailey 2021 | Verified: abstract reports ferritin-defined iron deficiency highest in younger children and WIC participants. Sentence made precise. | Discussion |
| Five vs six periods | Abstract Setting and Principal findings now say six for prevalence, five (2005–2020) for FI analyses. | Abstract; Methods; Discussion |
| PD 1.8 vs 1.7 | Unrounded 4.47% vs 6.24%, difference −1.78; noted. | Table S2; Results |
| P 0.142 vs 0.144 | Different specifications (cycle main effects vs period); explained. | Table S14 note |
| 3,813 | 3,813 with blood results 2005–20 = 3,608 analytic + 205 CRP >5; explained; test added. | Table S13 note |
| DAG legend | Insurance only in Model C / insurance set. | Figure S1 |
| Random selection row | Now sensitivity = c, specificity = 1 − c, PPV = prevalence, in Tables 5, S15a–c. | Tables |
| S17 23.2 vs 24.5 | Earlier simulation re-ranked tracts in every draw (oracle). Ranking now fixed from point estimates: 22.8% (20.7–24.6). Truncation at zero explained. | targeting_uncertainty.py; Table S17 |
| Table S20 pointer | Now points to tests/test_checks.py. | Supp. methods |
| Harris County | Removed from title, abstract and main Methods; one short Results paragraph; full methods/results in Supplement. Primary contributions stated as screening comparison and assay reclassification. | Throughout |
| Still open (team) | Independent reference check, documented literature search, independent code audit, expert review. | — |

## Revision 5 (fourth review, 13 December 2026)

| # | Comment | Response | Where |
|---|---|---|---|
| 1 | Canadian TARGet Kids! study | Verified against PMC full text: n 1,245, 12–29 mo, FI aOR 0.43 (0.18–1.02), income <CAD 40k OR 3.08 (1.66–5.72). Added to the Introduction and Discussion, with a comparison of population, age, FI measure, definition, CRP handling and covariates, and a contrast with our poverty result (OR 1.42, 0.71–2.82). Described as independent published evidence, not validation. Citing and related work searched (Salarkia, Abunaja thesis); novelty narrowed | Intro ¶2–3; Discussion; literature_search_log.md |
| 2 | Screening with nonresponse weights | New screening_ipw.py: response model includes FS, refitted in each of 500 replicates; 3 definitions × 4 rules × 25/35%; paired contrasts. Age advantage shrinks 1.4–3.8 points but stays significant everywhere; FI still not different from random. One minor weakening reported (poverty vs random for TBI) | Table S15e; Results; Methods |
| 3 | Harmonization precision | Equations re-verified on NCHS pages; instruments confirmed; NCHS had pre-adjusted 2015–16 E170; exact values (Hitachi 10 → 12.000941); no intermediate rounding (recompute diff 3e-14); strict/inclusive thresholds stated; 35 rounding-sensitive children (all not ID); simulation intervals relabelled; 9 new tests | harmonization_check.py; Table S9; Supp. methods; tests |
| 4 | Remove Harris County | Removed from manuscript, supplement, references (Rice, ACS, PLACES), STROBE and data statement; code, census data, results and tests archived in archive_harris_county/ with a README; pipeline no longer downloads ACS; national outputs byte-identical | archive_harris_county/ |
| 5 | Novelty and period wording | Six periods for prevalence, five for FI stated in Abstract, Intro, Methods and Discussion; documented search; no "first" claim; closest work named | Intro; literature_search_log.md |
| 6 | References | All 29 checked; Bailey verified (ferritin-based ID highest in WIC participants, in its abstract) and rephrased; Skalicky description corrected; DOIs added; Cook pages corrected; AAP threshold ≤20 confirmed from summaries (full text still to read) | reference_verification.md |
| 7 | Technical verification | Independent R rebuild from raw XPT: every count, prevalence and OR matched. Code audit table; full pipeline executed (exit 0); 40/40 tests pass; versions recorded | REPRODUCIBILITY_AND_TECHNICAL_VERIFICATION.md; Table S16 |
| 8 | Interpretation | No causal or protective language; non-significance not read as equivalence; case capture ≠ clinical benefit (stated in Limitations); subgroups exploratory; missing data reported; AI use updated; no geographic recommendations | Discussion; Declarations |


## Revision 6 (fifth review, 13 December 2026)

| # | Comment | Response |
|---|---|---|
| 1 | Literature search | PubMed searched directly: 5 documented queries (60, 82, 34, 16, 17 records) and citing records of Bayoumi (22) and Park (43). Added Metallinos-Katsaras 2016, Pfeiffer 2017 and Hoofnagle 2017; Jun 2021 null finding stated. No equal-capacity comparison or reclassification counts found. Scopus/WoS/Google Scholar not searched; stated in the supplement, which claims no exhaustive search |
| 2 | S15e n | Footnote now gives n = 3,302 (WHO, AAP) and n = 3,244 (TBI) |
| 3 | 1.4–3.8 | Now "1.4–3.6 points for age alone (1.6–3.8 for age then food insecurity)" |
| 4 | "No better than chance" | Replaced everywhere with "did not demonstrate improved case capture compared with random selection"; Discussion notes that the intervals allow small gains or losses and that no equivalence test was done |
| 5 | Temporal scope | Abstract conclusion begins "In NHANES 2005–2020" and states post-2020 conditions were not assessed; Discussion and Conclusions restrict findings to 2005–2020; six vs five periods stated |
| 6 | References | 32 references checked (report updated); Skalicky DOI corrected; Bailey, Bayoumi, Abunaja, AAP, NCHS and CDC entries re-checked |
| 7 | Formatting | Short title "Food insecurity and iron deficiency, ages 1–5" (45 characters); S6 percentages fixed; 39 vs 32 children clarified; tables placed at the end of the manuscript, one per page, with figure legends after them, per Public Health Nutrition instructions (figures also supplied as separate files); 1.5 spacing, Times New Roman 12, continuous line and page numbers from the abstract; superscript citations; all declarations on the title page, with the journal's financial-support wording, a Declaration of Helsinki ethics statement and AI use detailed in the Acknowledgements; P values formatted per journal rules; STROBE-nut checklist added (Table S19); word counts generated automatically (abstract 240, main 3,928) |
| 8 | Package | REPRODUCE.md (steps, seeds, script map, unverifiable items); requirements updated; execution log; generated tables and figures; tests; independent R reconstruction; reports |

## Revision 7 (sixth review, 13 December 2026), then frozen

1. **Screening vs prevention:** the Conclusions and Community programs text now say the findings support prioritizing children aged 12–35 months for iron deficiency assessment and screening; prevention effectiveness was not tested.
2. **Cow's milk:** the text now reads "Higher cow's milk consumption was associated with greater odds of iron deficiency"; the milk rule is still labelled exploratory.
3. **Table S6:** the label now reads "Excluding 32 regression-sample children examined at 72 months or older"; the footnote keeps the 39 children in the prevalence sample.
4. **Abstract:** now says associations after 2020 could not be assessed because the household scale was not released.
5. **Strata:** 2005–2020 has 85 strata and 172 PSUs (design df 87); the MI text is corrected.
6. **Ferritin conversion:** "converts to approximately 12.0009 µg/L", with a note that displayed values are rounded and the coefficients are estimates.
7. **Assay comparison:** full prevalence sample 6.4% vs 5.4%; the adjusted comparison uses the 3,536 children with income data, 6.5% vs 5.4% (OR 1.29), and 9.5% vs 5.4% unharmonized (OR 1.95).
8. **Selection bias:** the limitations now state that nonresponse weights address measured predictors only and do not remove bias from missing covariates, missing sTfR or unmeasured factors.
9. **Food codes:** verified against the FNDDS coding scheme.
   - 111 is fluid milk and 115 is flavored milk.
   - 57 is "cereals, not cooked or NS as to cooked"; cooked cereals are 56 and are not included. The label "fortified cereal" was replaced with "cereal iron (ready-to-eat and infant cereals)".
   - Major group 2 includes mixed dishes, which is now stated.
10. **Integrity checks:**
    - Software versions were verified against the execution environment (Python 3.13.18, numpy 2.5.3, pandas 3.0.5, scikit-learn 1.9.1, scipy 1.18.1, statsmodels 0.15.0; R 4.3.3, survey 4.2.1, mice 3.16.0, haven 2.5.4).
    - All tables and statistics are rendered from the final result files, and 40/40 tests pass.
    - Checksums are in FREEZE.md.
    - **Cannot be confirmed by Claude:** author review and approval, the acknowledged consultant's permission to be named, and the AI models and access dates for work done before this session (this session used Claude Opus 5.5 and Claude Sonnet 5.5 via claude.ai).

## Revision 8 (13 December 2026), then frozen

1. **Abstract abbreviations:** NHANES and AAP are now defined at first use; the abstract is 247 words (limit 250) and the main text 4,015.
2. **Table S15a footnote:** replaced with the requested sentence (sensitivity c, specificity 1 − c, PPV = prevalence, NPV = 1 − prevalence).
3. **Table S9 label:** now "Calculated converted values near diagnostic thresholds (12 and 15 µg/L; rounded)".
4. **Software versions and AI disclosure:**
   - **Versions:** checked against `pip freeze` and R `packageVersion()` in the execution environment on 13 Dec 2026. Python 3.13.18; numpy 2.5.3; pandas 3.0.5; scipy 1.18.1; scikit-learn 1.9.1; statsmodels 0.15.0; patsy 1.0.3; matplotlib 3.11.2; R 4.3.3; survey 4.2.1; mice 3.16.0; haven 2.5.4; jsonlite 1.8.8. All match the manuscript and requirements.txt. sessionInfo.txt was regenerated with every R package loaded.
   - **AI disclosure, verified:** this working session ran through claude.ai and used Claude Opus 5.5 and Claude Sonnet 5.5 (the model was switched between them during the session).
   - **AI disclosure, not verified:** which models were used in earlier sessions of the project; the authors must confirm.
5. **Acknowledgment permission:** the title page now carries a visible "PERMISSION PENDING" note before the consultant's name. Permission has **not** been obtained or confirmed.

## Repository packaging (13 December 2026)

No change to the manuscript, supplement or results. Added `code/design.py` to generate the design file that was previously missing from the pipeline (its output is identical). Added a clean-room execution log. The archived Harris County analysis is not included in this repository.

## Revision 9: scientific strengthening (14 December 2026)
- The paper was reframed around screening under limited capacity, with a new title and short title.
- New analyses: capacity curves from 1% to 100% with simultaneous bands; scenarios per 100,000 children; delta-adjusted MNAR tipping points; IDNA as brief context.
- The plan was written before the analyses (ANALYSIS_PLAN_REVISION9.md).
- Conclusion weakened: the inverse food insecurity association is not robust to plausible differential nonresponse.
- Guidelines verified: AAP 2026 names food insecurity once as a nonmedical driver for risk-based screening.
- Expanded novelty search (P6–P8).
- 35 references; 5 figures; Supplement S1–S25 and Figures S1–S3; 55 automated checks.
- Full pipeline rerun from a fresh CDC download with the full quantile bootstrap; all outputs byte-identical.
- The freeze/dev-copy procedure was dropped at the authors' request. FREEZE.md was removed because it described revision-8 checksums.

## AI disclosure wording (14 December 2026)
- The generative AI disclosure was replaced with the authors' concise statement in the manuscript, the supplement (new paragraph and Table S16 footnote) and the README. Verified model names, the not-an-author statement, the computational cross-checks and the outstanding human review are retained. No analysis was re-run, and no result changed.
- Final-version wording (14 December 2026): at the authors' instruction, the pending-status notes were removed from the manuscript, the supplement, the README and the docs. These were the acknowledgment-permission note and the review-pending wording. No result changed.

## Version 7 (14 December 2026)
Peer-review corrections. See docs/REVISION_LOG_V7.md. No statistical estimate changed.

## Version 7.1 (14 December 2026)
Independent validation (NHANES 1999-2004), empirical delta anchor, expanded web searches, and a factual correction (2005-2023 were not "every cycle" with pediatric ferritin). See docs/REVISION_LOG_V7.md.

## Version 7.2 (14 December 2026)
Pre-submission fixes: rounding precision (51.8 vs 51.9), Table S24 footnote, supplement author names, Zenodo metadata, anonymized review package. See docs/REVISION_LOG_V7.md.

## Version 7.3 (14 December 2026)
Text polish only (CRP-restricted OR noted in the Discussion; validation framed as a historical check; public health abstract simplified; Q&A preparation). No code or results changed.

## Authorship (14 December 2026)
Authorship changed at the corresponding author's instruction: Yunus Bahadir is the sole first author (also presenting and corresponding author). Muhammadjon Tursunbadalov, Mustafajon Tursunbadalov and Muharrem Kendirci contributed equally as second authors. Updated in the title page, the Authorship declaration, the supplement, the README, CITATION.cff, .zenodo.json and the conference abstract author block. No results changed.
