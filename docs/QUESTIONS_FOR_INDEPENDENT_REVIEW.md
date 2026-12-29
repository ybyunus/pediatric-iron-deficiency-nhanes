# Outstanding questions for independent academic review

These items need judgment from an independent statistician or epidemiologist. They do not affect the reproducibility of the numbers. Equations and code locations are in TECHNICAL_REVIEW_FOR_BIOSTATISTICIAN.md.

## Statistical methods
1. **Weights.** The pooled six-cycle prevalence mixes phlebotomy weights (2021–23) with exam weights (2005–2020). Is this acceptable, given that 2021–23 contributes 8 cases?
2. **Bootstrap.** Most strata have two PSUs, so each Rao–Wu replicate is a half-sample. Are percentile intervals adequate, or would BRR or bias-corrected intervals be preferable?
3. **Simultaneous bands.** Is sup-t centred on the full-sample estimate, on a 5% capacity grid, appropriate for piecewise-linear contrasts?
4. **Bridging-equation uncertainty.** The Hitachi → E170 equation has no published CI, and its SE was approximated. Should that analysis be presented only as illustrative?
5. **Multiple imputation.** The imputation model omits design variables. Is this acceptable here?
6. **Response model.** Should the inverse-probability weighting model include WIC and insurance, which are missing for some nonrespondents?

## Informative nonresponse
7. **Benchmark.** Is the largest measured covariate effect (|log OR| 0.83) a sensible benchmark? Is there external evidence on who declines pediatric phlebotomy that could inform δ?
8. **CRP assumption.** Is it reasonable to assume nonrespondents come from the CRP ≤ 5 mg/L population?
9. **Scale of δ.** Would a shift on the log-ferritin scale be more interpretable than a log-odds shift?
10. **Threshold.** Is the prespecified 2-point threshold for a "practically negligible" age advantage defensible? It equals about 116 cases per 100,000 children at 25% capacity (one-eighth of the observed advantage); 3 of 75 joint scenarios fall below it, one reversing to −0.9 points.

## Interpretation
11. **Screening wording.** Does the wording on food-insecurity targeting (no demonstrated improvement; point estimates below random; bands include 0) avoid implying equivalence?
12. **Fit to practice.** Is the age-12–35-months rule a fair stand-in for AAP 2026 practice? The AAP algorithm uses infant feeding history and ages below 12 months, which NHANES lacks.
13. **Scenarios.** Are the per-100,000 scenarios presented with enough caveats (hypothetical capacity, no further nonresponse, historical prevalence)?

## Process items for the authors
14. (Closed 28 Dec 2026: the personal acknowledgment was removed.)
15. Check quotations from the AAP 2026 report against the publisher version. Our copy was a third-party-hosted full text.
16. Optionally search Scopus, Web of Science, Embase and Google Scholar. Only PubMed and the web were searched.
17. Confirm the AI models used in sessions before this one. Only Claude Opus 5.5 and Claude Sonnet 5.5 were verified.

## Added in version 7.1
18. **BioRad bridge.** Is the NCHS percentile-matched BioRad → Hitachi bridge (no published uncertainty) adequate for a validation of case-capture differences?
19. **Anchored δ.** Is the anchored δ from partial respondents, who had a blood count but too little serum for ferritin, a reasonable guide for children with no blood drawn?
20. **Independence.** Should the 1999–2004 validation be called "independent" or "temporal"? It shares the survey design but not the children.
