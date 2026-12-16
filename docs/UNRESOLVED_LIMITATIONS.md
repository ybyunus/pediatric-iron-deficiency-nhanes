# Unresolved limitations requiring independent academic review

1. **No independent human code audit.** The Python pipeline and the R rebuild were both written with AI assistance from the same specification. They agree exactly, but a shared misreading of NCHS documentation would not be caught. A biostatistician should review build.py, survey.py, the R rebuild and the weight definitions.
2. **The literature search is documented but not exhaustive.** PubMed was searched directly (5 queries plus 2 citing-record checks); Scopus, Web of Science, Embase and Google Scholar were not searched.
3. **Some references are verified only from summaries.** These are the AAP 2026 report (volume and pages; universal vs risk-based screening wording) and the CDC 2026 iron indicators report. Four standard methods references (Lumley, VanderWeele & Ding, Korn & Graubard, STROBE) were not reopened.
4. **The Abunaja thesis is unpublished.** Only its abstract was read; whether it used survey weights is unknown.
5. **The Hitachi→E170 parameter uncertainty is approximated.** NCHS publishes no confidence interval for that equation.
6. **Blood-draw nonresponse (43%)** is adjusted only for measured characteristics (missing at random assumed).
7. **CRP is missing for 868 children,** who are retained; the direction of bias is unknown.
8. **No household food security for 2021–2023,** so the association analyses end in 2020.
9. **The data are cross-sectional and the measures are self-reported** (food security, supplements, diet from one 24-hour recall).
10. **Effect modification** (poverty, Hispanic origin) is exploratory, with Holm P ≈ 0.04–0.05.
11. **The milk rule was post hoc** and needs validation elsewhere.
12. **Screening results describe case capture,** not clinical benefit or cost.
13. **The quantile bootstrap was not rerun this round** (its inputs were unchanged).
14. **Authorship of the analysis:** the twins still need to rerun `run_all.sh` on their own machine and record what they verified or changed, then update the AI-use statement.
16. **Public Health Nutrition notes that cross-sectional studies are rarely accepted.** The editor may decline this paper on design grounds alone, so consider a backup journal.
17. **Figures as separate files:** TIFF/PDF copies are supplied; check the resolution the journal requires at submission.

## Added in revision 9
- **The MNAR plausibility range is a benchmark, not evidence.** The δ that would reverse the FI association (0.77) lies within the range of measured covariate effects, so the direction of the association remains uncertain.
- **The capacity analysis prioritizes whom to test.** It cannot reproduce the AAP 2026 algorithm: there is no ferritin under 12 months and no infant feeding history.
- **The milk rule is post hoc** (≥500 g/day, not the AAP >24 oz/day).
- **The scenarios are illustrations.** They use historical prevalence and are not forecasts.
- **The AAP 2026 full text was read from a third-party hosted copy.** The publisher page was behind bot verification. Page-level quotations should be checked against the publisher version before submission.
- **The novelty search excluded** Scopus, Web of Science, Embase and Google Scholar.
- **Cross-sectional design:** PHN notes that cross-sectional studies are rarely accepted. The screening framing is the main argument for publication.

## Added in version 7.1
- **Validation sample.** It is independent in children, not in design: same survey, same measurement programme. The BioRad → Hitachi bridge uses percentile matching with no published uncertainty. It has fewer cases (150 under WHO cutoffs), so the WHO simultaneous band for age − FI does not exclude 0 at every capacity.
- **Validation result for the FI–ID association.** The inverse association did not replicate (OR 1.20, 0.50–2.24). The paper now treats the association as null and uncertain in direction.
- **Empirical δ anchor.** It covers only the 602 partial respondents, not the 1,824 children with no blood count.
- **Literature.** Scopus, Web of Science, Embase, Google Scholar and OpenAlex were not searched. A Zenodo archive for a related threshold-reclassification study (Li et al. 2026) was found; its manuscript has not been located.
- **Correction.** The earlier claim that 2005–2023 included "every cycle that released serum ferritin for children aged 1–5 years" was wrong, because 1999–2004 also released it. The Methods now say so.
