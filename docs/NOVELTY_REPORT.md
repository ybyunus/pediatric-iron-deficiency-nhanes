# Expanded novelty report (revision 9)

**Scope and limits:** This is a documented, targeted search. It is not a systematic review.
- PubMed was searched directly: queries P1–P5 and C1–C2 in revision 6 (13 Dec 2026), and P6–P8 plus a methods check on 14 Dec 2026.
- A general web search engine was also used. It indexes PMC, publisher pages, guideline sites and theses.
- Google Scholar, Scopus, Web of Science and Embase were **not** searched. We had no subscription or API access, and Google Scholar's bot check was not bypassed.
- Fields marked "not extracted" were not verified and are left blank rather than guessed.

## New PubMed queries (14 Dec 2026)

| # | Query (PubMed syntax) | Records | Relevant |
|---|---|---|---|
| P6 | ("iron deficiency"[tiab] OR ferritin[tiab]) AND screen*[tiab] AND (capacity[tiab] OR "number needed to screen"[tiab] OR "cases detected"[tiab] OR yield[tiab] OR simulat*[tiab]) AND (child*[tiab] OR toddler*[tiab] OR infant*[tiab]) | 56 | Shaker 2009 (J Pediatr; economic analysis of CHr vs Hb at 9–12 months). No capacity-constrained comparison of targeting rules |
| P7 | (NHANES[tiab] OR "national health and nutrition"[tiab]) AND ("missing not at random" OR MNAR OR "pattern-mixture" OR "pattern mixture" OR "tipping point" OR "delta-adjust*" OR "informative nonresponse" OR nonignorable)[tiab] | 18 | Roberts & English 2016 (Stat Med; Bayesian selection model for MNAR child blood lead in NHANES). None concerns iron or ferritin |
| P8 | ("iron deficiency without anemia" OR "non-anemic iron deficiency" OR "nonanemic iron deficiency" OR (hemoglobin AND sensitivity AND "iron deficiency"))[tiab] AND (toddler* OR preschool* OR "young children")[tiab] AND (NHANES OR "United States" OR screen*)[tiab] | 15 | White 2005 (Pediatrics; NHANES III; anemia a poor predictor of ID); Mei 2003 (AJCN) and Mei 2017 (Nutrients; EP vs Hb); Baker & Greer 2010; Abdullah 2015 (Canada) |
| M1 | Leacy delta adjustment tuberculosis HIV prevalence survey | 1 | Leacy et al. 2017, Am J Epidemiol 185:304–315: delta-adjusted multiple imputation for biomarker nonresponse in a prevalence survey. Methodological precedent, now cited |

## Closest publications

| Study | Question | Population, n | Data | ID definition | Methods | Strategies compared | Main finding | Limitations noted | Difference from our study |
|---|---|---|---|---|---|---|---|---|---|
| Bayoumi 2020, JAMA Netw Open | Income and FI risk vs iron status | Toronto primary care, 12–29 months, n 1,245 | TARGet Kids! cohort, cross-sectional | Ferritin <12, CRP >5 excluded | Logistic regression | None | FI risk aOR 0.43 (0.18–1.02); low income associated | Single city; 1–2-item FI screeners | National US sample, 1–5 years, harmonized ferritin, capacity-based targeting comparison |
| Park 2009, Public Health Nutr | Household FI and IDA/ID | Low-income clinic, Minneapolis, <36 months, n 2,853 | Clinic records | Not extracted | Regression | Commented that FI adds little as a screener | FI linked to IDA mainly at very low food security | Clinic sample | Explicit equal-capacity comparison; national weights |
| Skalicky 2006, Matern Child Health J | Child FI and IDA | Low-income infants and toddlers, Boston (C-SNAP) | Clinical survey | 4 categories incl. IDNA | Regression | None | Child FI linked to IDA, not to IDNA | Clinical sample; child-level FI | Household FI; national; screening framing |
| Eicher-Miller 2009, Am J Clin Nutr | FI and IDA | NHANES 1999–2004, 3–19 years | NHANES | Multi-indicator | Survey logistic | None | Association in 12–15-year-olds | — | Young children; ferritin cycles 2005–2023 |
| Jun 2021, Am J Clin Nutr | FI, diet and biomarkers | NHANES 2011–2016, 1–18 years | NHANES | Biomarker means | Survey regression | None | No iron-biomarker difference by FI | Few child ferritin data in those cycles | Pooled ferritin cycles; screening |
| Abunaja 2022 (MPH thesis, unpublished) | FI and ID | NHANES 2015–2018, ~1–5 years | NHANES | Ferritin | Chi-squared (survey weighting not stated in the abstract) | None | FI not associated with ID | Unpublished; two cycles | Consistent finding; full design, five periods, harmonized ferritin |
| Metallinos-Katsaras 2016 | Household FS and anemia risk | WIC children (Massachusetts) | WIC records | Anemia (Hb) | Regression | None | FS associated with anemia risk | Hb outcome | Ferritin-based ID |
| Gupta 2016, Nutrients | Prevalence of ID, anemia, IDA | NHANES 2007–2010, 1–5 years | NHANES | TBI <0 | Survey prevalence | None | ID 7.1%, IDA 1.1% | Two cycles | We report IDNA only as context |
| White 2005, Pediatrics | Does anemia predict ID? | NHANES III, 12–35 months | NHANES | Multi-indicator | Diagnostic accuracy | Hb cutoffs | Anemia a poor predictor of ID | Older assays | Our IDNA table updates this with WHO 2024 Hb, AAP ≤20 ferritin and harmonized ferritin (replication/extension) |
| Mei 2003 (AJCN); Mei 2017 (Nutrients) | EP vs Hb as screening tests | NHANES children and women | NHANES | Multi-indicator | ROC/accuracy | Tests (not targeting rules) | EP better than Hb in 1–5-year-olds | Test choice, not whom to test | We compare whom to test at fixed capacity |
| Bogen 2000 and others (risk questionnaires) | Can questions predict ID? | Clinic samples | Clinical | Various | Sensitivity/specificity | Dietary questionnaires | Limited accuracy | Small clinical samples | Not equal-capacity; FI not compared with age |
| Pfeiffer 2017 (Adv Nutr); Mei/Addo 2021–2023; HP2030 methods | Assay changes in NHANES | NHANES | NHANES crossover data | — | Back-calculation / regression adjustment | — | Adjustments needed for trends | No reclassification counts reported | We report the reclassification counts and the rounding sensitivity |
| Hoofnagle 2017, AJCN | Harmonization of iron indicators | — | Commentary | — | — | — | Between-lab ferritin variability causes misclassification | Commentary | Quantified example in NHANES |
| Roberts & English 2016, Stat Med | MNAR child blood lead | NHANES children | NHANES | — | Bayesian selection model | — | Methods for MNAR biomarkers | Different biomarker | We use delta-adjusted pattern-mixture tipping points for ferritin nonresponse |
| Leacy 2017, Am J Epidemiol | Delta adjustment in prevalence surveys | Zambia/South Africa, n 34,446 | TB/HIV survey | — | Delta-adjusted MI | — | Method demonstration | — | Method source |

## Classification of our contributions

| Contribution | Classification | Basis |
|---|---|---|
| FI–ID association in US 1–5-year-olds | **Replication/extension**. The question is not new (Bayoumi, Park, Skalicky, Jun, Abunaja). Our extension is five pooled survey periods with harmonized ferritin and full-design inference | P1, C1, C2 |
| Equal-capacity comparison of FI, poverty and age as targeting rules | **Novel as far as our search found**. No study comparing rules at fixed testing capacity was identified (P2, P3, P6) | Not a claim of priority; databases not searched are listed above |
| Capacity curves 5–100% with simultaneous bands | **Novel application** of a standard idea (cumulative gains / case-capture curves) to this question | P6 |
| Scenarios per 100,000 children | **Extension**: a translation of the capacity results, not an independent finding | — |
| MNAR delta-adjusted tipping points for blood nonresponse | **Methodological extension**: the method is established (Leacy 2017); no application to pediatric ferritin nonresponse was found (P7) | — |
| Ferritin harmonization reclassification counts and integer-rounding sensitivity | **Novel as reported quantities**: adjustments exist (Pfeiffer 2017; Mei/Addo), but no reclassification counts were found (P4, P5) | — |
| IDNA / hemoglobin sensitivity | **Replication** (White 2005; Mei 2003; Gupta 2016), updated to WHO 2024 Hb and AAP/ASH ≤20 ferritin. Brief context only | P8 |

**Literature that weakens novelty:** Park 2009 already suggested that FI adds little as a screener. Bayoumi 2020 found no FI–ID association. The manuscript credits both. The general idea of ranking whom to test is standard. Our contribution is to apply it to this specific question with national data.

**Wording rule kept:** the manuscript does not say "first". It says the documented search identified no equal-capacity comparison, and it lists the databases not searched.

## Version 7.1 additions (14 December 2026)

**Targeted web searches.** These were run because Scopus, Web of Science and Embase could not be reached. Open indexes (OpenAlex) were also not reachable from this environment.

| # | Query | Relevant findings |
|---|---|---|
| W1 | targeted vs universal iron deficiency screening, toddlers, risk factors, yield, ferritin cohort 2023–2026 | 2026 narrative review on timing and detection; 2026 AAP coverage. No capacity-based comparison of targeting rules |
| W2 | food insecurity, iron deficiency, young children, ferritin, US, 2024–2026 | Bayoumi 2020 (already cited). Li et al. 2026 Zenodo archive (below). Physiological ferritin thresholds in 5–14-year-olds (Blood Red Cells & Iron 2026). No new FI–ID study in US 1–5-year-olds |
| W3 | NHANES ferritin assay change, misclassification, harmonization | Mei et al. physiologically based thresholds (assay changes noted); Weyand et al. 2022 AJPH (limitations of US iron data); Healthy People 2030 methods (HP2020 back-calculations for 2009–10 and 2015–16). None reports reclassification counts |
| W4 | social-needs screening as proxy for nutritional deficiency | Social-needs screening literature (acceptability, tools). No study testing food insecurity screening as an iron deficiency targeting rule |

**Li P, Liu R, Xu L, Wang X, Li Z (2026).** Zenodo dataset 24942018, published 7 Dec 2026. It is a reproducibility archive for a manuscript on iron deficiency *reclassification under the revised 2026 ferritin threshold* in young children, using NHANES 2017–2020 and 2021–2023 and adoption-medicine records. The archive page does not mention food insecurity, screening targeting, capacity or assay harmonization. **It is a different question, but authors and reviewers should know about it.** If the manuscript is published before submission, consider citing it alongside the AAP ≤20 µg/L results.

**Classification additions:**
- Independent validation of the targeting comparison in NHANES 1999–2004, with BioRad-bridged ferritin: **extension**. No prior validation of FI vs age targeting was found.
- Empirical anchoring of an MNAR sensitivity parameter using partial blood respondents: **methodological extension** of delta adjustment.

**Unchanged:** no "first" claim. Scopus, Web of Science, Embase and Google Scholar remain unsearched.
