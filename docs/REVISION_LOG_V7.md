# Revision log: version 7 (14 December 2026)

Scope: corrections in response to peer-review comments. No new models, analyses or research questions. No statistical estimate changed.

| # | Comment | Change made | Where |
|---|---|---|---|
| 1 | Supplement used the previous title | Supplement title now matches the manuscript; CITATION.cff and README updated; old title retained only in historical before/after records | Supplement p. 1; CITATION.cff; README |
| 2 | "Did not identify more … than random selection" implied inferiority/equivalence | Replaced with "did not demonstrate improved case capture compared with random selection across the evaluated testing capacities". Observed point estimates (below random at every capacity, by up to 4.1 points) are now reported separately from inference (simultaneous 95% bands include 0, so small improvements cannot be excluded) | Abstract, Results, Discussion, Conclusions, README, abstracts |
| 3 | Curve slope after a binary rule's flagged group is exhausted described incorrectly | The text now says that after exhaustion the slope equals the prevalence in the unflagged group divided by overall prevalence (exam weights, WHO cutoffs: age 1.50 then 0.74; food insecurity 0.81 then 1.05). **The code was already correct**: the slopes were verified numerically, and a new automated check tests them | Methods; Figure 4 legend; Supplementary methods; technical review document; tests |
| 4 | MNAR "modest/large/extreme" overstated plausibility | Now "benchmark sensitivity ranges" (δ within ±0.41 and within ±0.83), stated to be reference points, not estimates. Values outside them are not called implausible. Results are given as explicit δ and OR. The statement that δ is not identifiable is retained. Figure 5 labels and the Table S20 column were changed accordingly | Methods, Results, Figure 5, Table S20, MNAR report |
| 5 | Age advantage called robust "except under extreme assumptions" | The text now separates direction from size. The advantage stays positive with each δ within ±0.83, but falls to 1.7 points (below the prespecified 2-point threshold) at δ = −0.8 (12–35 months), +0.8 (36–71 months) and +0.5 extra for food-insecure nonrespondents. It also reports that the OR reaches 1 at 2.2-fold higher conditional odds, and that FI beats random at δ ≥ 0.67 (OR 1.95). It states that the screening conclusions are not robust to every pattern of informative nonresponse | Abstract, Results, Discussion, Conclusions, abstracts |
| 6 | Acknowledgment permission | The corresponding author confirmed on 14 Dec 2026 that the consultant thanked in the acknowledgment gave written permission. The acknowledgment was later removed at the corresponding author's instruction (28 Dec 2026) | Title page |
| 7a | Verify statistics | 27 new-analysis statistics in the text were checked programmatically against the generated outputs; 1 mismatch was found and corrected (poverty maximum with TBI 7.0 → 7.1, a grid-resolution issue). Earlier statistics were verified in previous rounds and are unchanged | manuscript text vs generated result files |
| 7b | 964 per 100,000 | Confirmed: prevalence and capture come from the same 3,302-child sample, the same exam weights and the same 500 replicates (code/capacity.py, `scen()`) | — |
| 7c | Simultaneous bands | Confirmed: bands are at least as wide as pointwise intervals (automated check). Age − FI excludes 0 at 5–95% for all 3 definitions; FI − random includes 0 throughout | Table S21b |
| 7d | MNAR tipping points | Text values match mnar.json (0.77, −1.19, 0.67, 1.9, 4.3, 1.7, −2.4) | Table S20 |
| 7e | Reproduction | Full fresh-download run repeated after these edits: exit 0, 57 of 57 checks passed, all 72 raw files and 29 outputs byte-identical (execution_log_v7.txt) | docs/ |
| 7f | AI disclosure | Unchanged (author-supplied concise statement plus model names) | Title page; Supplement; README |
| 7g | References | All 35 have verified bibliographic details (reference_verification.md). The AAP 2015 page range is now verified (PMID 26498462) | — |
| 7h | Counts and cross-references | Abstract 250 words, main text 4,993, 35 references, 6 tables, 5 figures; supplementary cross-references and the STROBE locations were updated for Tables S20–S25 and Figures S2–S3 | — |

## Version 7.1 (14 December 2026): addressing the three remaining weaknesses
Changes were specified in analysis-plan amendments 2–3 before the corresponding analyses were run.

| # | Weakness | Change |
|---|---|---|
| 1 | Literature not searched in Scopus or Web of Science | Four targeted web searches added (W1–W4). One related archive (Li et al. 2026, threshold reclassification) was found and logged. No capacity-based targeting comparison or reclassification counts were found. Novelty wording unchanged (no "first" claim). The limitation now names the databases not searched |
| 2 | Conclusions depend on assumptions about nonrespondents | An empirical anchor for δ from 602 partial respondents: −0.10 (−0.29 to 0.10); food-insecure −0.19 (−0.54 to 0.14). Both are far below the tipping points. The limit for the 1,824 with no blood count is stated |
| 3 | No external validation | Independent validation in 2,120 children from NHANES 1999–2004, with ferritin bridged by the NCHS equations. Both prespecified criteria were met: age − FI at 25% = +11.7 (1.4–23.5); FI − random +2.8 (−6.9 to 12.1). The inverse FI association did not replicate (OR 1.20, 0.50–2.24) |
| — | Error found | The Methods wrongly said 2005–2023 were "every cycle" with pediatric ferritin. Corrected |
| — | Counts | Abstract 249 words; main text 4,990; references 36 (+NCHS L06TFR_C documentation); Supplement Tables S26–S27; 64 automated checks |

## Version 7.2 (14 December 2026): pre-submission checklist
| # | Item | Change |
|---|---|---|
| 1 | Age 12–35 months at 35% capacity: 51.8 in Table 5/S15 vs 51.9 in Table S21a | Cause: double rounding. capacity.json stored values to 2 decimals (51.85), which were then rounded again (51.9); the unrounded value is 51.849 (51.8). capacity.py, mnar.py and nonresponse_anchor.py now store values to 6 decimals. All 48 values shared between Table 5/S15 and S21a, and all 6 shared paired differences, now agree to the printed decimal. A new automated check enforces this. No estimate changed |
| 2 | Table S24 footnote (AAP 2026 source caveat) | Footnote now cites the report (volume, article number, DOI). The official publisher PDF could not be retrieved here (bot verification; library access needed). **Authors: check the Table S24 AAP rows against the official PDF before submission** (a 5-minute check) |
| 3 | Repository link / DOI | Added .zenodo.json metadata, an updated CITATION.cff (v7.1) and docs/SUBMISSION_STEPS.md. Also built an **anonymized package** (no names, affiliations, GitHub user or acknowledged colleague) for PHN's double-anonymous review. The DOI or private link must be created by the authors; the data-availability sentence is ready to receive it |
| 4a | Word count | Confirmed: PHN's 5,000-word limit excludes the abstract, references, tables, figures and acknowledgements. Main text 4,990 (Introduction to Conclusions, including headings); abstract 249 |
| 4b | Supplement author line | Full given names: Yunus Bahadir, [former co-author], Mustafojon Tursunbadalov, Muharrem Kendirci. A blinded supplement (no author line) is also produced for review |

## Version 7.3 (14 December 2026): polish and reviewer-probe preparation
| # | Comment | Response |
|---|---|---|
| 1 | Citation placement relative to punctuation | Checked PHN instructions: the example places superscript numbers in parentheses directly after the word, before the full stop ("highlighted(1,2)."). Our manuscript already matches. No change |
| 2 | Dense conference abstract | Public health abstract rewritten around the policy message. Secondary statistics removed; key numbers rounded for a general audience (about 960 per 100,000, 95% CI 500–1,400). Manuscript abstract unchanged (journal-structured) |
| 3 | CRP-restricted OR crosses 1 | The Discussion now states this explicitly as one of three reasons the inverse association is not robust |
| 4 | Validation generalizability | The limitations now say the 1999–2004 sample reflects conditions two decades ago and is a historical check of the targeting rules, not of current prevalence |
| 5 | Nonresponse Q&A | docs/QA_PREP.md added with prepared answers |
| — | Counts | Main text 4,995 words; abstract 249. No analysis or result changed; code unchanged since the version 7.2 clean run |

## Authorship (14 December 2026)
Authorship changed at the corresponding author's instruction: Yunus Bahadir is the sole first author (also presenting and corresponding author). [former co-author], Mustafojon Tursunbadalov and Muharrem Kendirci contributed equally as second authors. Updated in the title page, the Authorship declaration, the supplement, the README, CITATION.cff, .zenodo.json and the conference abstract author block. No results changed.

## Version 7.4 (14 December 2026): response to the independent limitations review (12 items)
New analyses were written into the analysis plan (Amendment 4) before they were run. Code: `code/revision10.py`, `code/mnar_joint.py`; comparator block added to `code/validation_1999_2004.py` (earlier validation outputs are byte-identical apart from the added key). Ten new automated checks (75 in total).

| # | Review item | Response |
|---|---|---|
| 1 | Blood-draw nonresponse | Joint missingness table (S28). 75 joint age-by-food-security δ scenarios with 500-replicate intervals (S30): age advantage ≤2 points in 3, reversed once (−0.9; −7.4 to 6.2), lower limit ≤0 in 10. Food insecurity beat random only with additional δ 0.83, no lower limit above 0. The text no longer says the age advantage "stayed positive within benchmark ranges", and it no longer says that weighting restored balance; it now says weighting cannot remove selection on unmeasured factors |
| 2 | Inflammation | Inflammation-inclusive BRINDA sample (n 3,483) and measured-CRP samples (S29): age − FI 12.5 to 15.0 points, all lower limits above 0. AGP unavailability stated |
| 3 | Fragile FI association | Described as secondary and inconclusive in the abstract, discussion and conclusions. No claim of protection or equivalence |
| 4 | Historical validation | Renamed "historical replication" throughout. FI − random +2.8 (−6.9 to 12.1) is stated in the limitations |
| 5 | Assay/rounding | 1,000 draws paired with bootstrap replicates (S31): age − FI 16.3 (8.9–23.8). The 6.4% vs 7.1% gap is explained by 30 integer-reported children within 0.3 µg/L of the cutoff. Threshold sensitivity for cutoffs 10–20 (S32): age − FI 13.0–20.0 |
| 6 | Confounding | WIC and insurance named as possible mediators; minimal-adjustment estimate (0.72) shown with Model C; no claim that WIC explains the association |
| 7 | No FS data 2021–23 | Analysis periods stated in the abstract Setting; text says "should not be extrapolated" to the post-pandemic period |
| 8 | Clinical applicability | Implications say the results are prioritization data for 12–71 months, not a replacement for clinical assessment, and that cases found are not health benefit |
| 9 | Comparators | Age then poverty, and finer age (S33), in both samples: within 2.5 points of age alone. Milk rule still labelled exploratory. No prediction model fitted |
| 10 | Precision | Subgroups labelled exploratory and intervals emphasized (202 ID and 32 IDA cases) |
| 11 | Diet measurement error | Dietary findings described as hypothesis-generating; the null adjustment does not exclude dietary pathways |
| 12 | Novelty/reproducibility | Not resolved from here: Scopus/WoS search, DOI archive (user action, see SUBMISSION_STEPS.md) and biostatistician review remain to be done |

Counts: main text 4,994 words; abstract 248.

## Version 7.5 (15 December 2026): final pre-submission corrections
- Supplement: the automated-check count is now consistent (78 checks after the additions below). The earlier "all 65 checks passed" referred to the v7.2 run.
- Main text: the delete-one range now matches extended.json and Table S7. The text now reads "deletion of any single iron-deficient child (0.67–0.72)"; it previously said 0.67–0.80.
- Abstract: the 964 extra cases per 100,000 are now stated as relative to food-insecurity targeting.
- New Amendment 5 and `code/revision11.py`: ferritin-only eligibility (hemoglobin not required). It adds 15 children, 1 of them iron deficient. Prevalence 5.8%; OR 0.69 (0.50–0.97); age − FI at 25%: 16.6 (9.2–23.7) (Table S34). Methods now explain the hemoglobin requirement.
- Revision 10/11 and joint-MNAR outputs are now stored to 6 decimals, which avoids double rounding. No reported value changed.
- Numbers: every number in the manuscript text was matched automatically against the computational outputs. The only unmatched values were literature figures, years and published equation constants.
- References: DOIs added (lumley, evalue, strobe); verification log updated.
- Software versions confirmed against the environment: Python 3.13.18; numpy 2.5.3; pandas 3.0.5; scipy 1.18.1; scikit-learn 1.9.1; statsmodels 0.15.0; patsy 1.0.3; matplotlib 3.11.2; R 4.3.3 with survey 4.2.1, mice 3.16.0, haven 2.5.4 and jsonlite 1.8.8 (now pinned).
- NHANES variables, weights and CRP units checked against build.py and the NCHS documentation: WTMEC2YR/WTMECPRP/WTPH2YR; LBXCRP mg/dL ×10; LBXHSCRP mg/L; RIDAGEEX/RIDEXAGM/RIDAGEMN; FSDHH. No discrepancies.
- Not done here and needing people: authorship contributions confirmed by all four authors; Zenodo DOI; external biostatistician review; journal-specific formatting (deferred by the corresponding author).

## Version 7.6 (16 December 2026): breastfeeding coding correction
- While building Paper 2, the NCHS codebooks showed that DBD030 = 0 means "still breastfeeding", and 666666 (2015 onward) means stopping after 1,095 days. `code/breastfeeding.py` had treated 0 as zero days and 666666 as still breastfeeding. Fixed.
- Effect: one cell in manuscript Table 6 changed. Food insecurity OR with breastfeeding adjustment: 0.69 (0.50–0.97) → 0.69 (0.49–0.97). The prevalence difference changed by 0.01 point. No other output changed. 78/78 checks pass.

## Version 7.7 (28 Dec 2026): authorship and blinded-manuscript fix
- Authorship changed at the corresponding author's request: all four authors contributed equally and share first authorship. Yunus Bahadir is listed first and remains the corresponding and presenting author. This applies to the title page, the full manuscript, the supplement header, README, CITATION.cff, .zenodo.json and the conference-abstract notes.
- The v7.6 breastfeeding correction (Table 6, breastfeeding-adjusted OR 0.69, 95% CI 0.49–0.97) is now also applied to manuscript_blinded.docx. In v7.6 it had been applied only to the PDF.
- Title page data availability statement updated to cite the Zenodo DOI and GitHub repository, matching the full manuscript.
- No analysis, numbers or other text changed.

## Version 7.8 (28 Dec 2026): consistency fixes after external review
- README: "five questions" corrected to six (the list has six items); clean-room section updated to the final v7.5 run (78 checks, 34 outputs); "65 automated checks" in the AI statement corrected to 78. The manuscript and supplement already used 78 consistently.
- Methods: the 2-point practical threshold is now explained in words (about 116 cases per 100,000 children at 25% capacity, one-eighth of the observed advantage; a judgment call), as in the analysis plan.
- Discussion: the WIC and fortified-food explanation is now linked to the observed diet result (food-insecure children reported slightly more iron, including from fortified cereals).
- To stay within 5,000 words, three redundant phrases were removed: the post-pandemic sentence in the comparison section (now folded into the limitations), "values outside them are not necessarily implausible", and "Supplement use was self-reported".
- README results table: the stale 1.7-point joint-scenario figure replaced with the manuscript's 75-scenario results; matching update in QUESTIONS_FOR_INDEPENDENT_REVIEW.md.
- No numbers or analyses changed.

## Version 7.9 (28 Dec 2026): pre-submission integrity check
- Discussion: "fortified cereals" (added in v7.8) corrected to "ready-to-eat and infant cereals"; the food codes do not identify fortification.
- 2-point threshold: about 117, not 116, cases per 100,000 (0.02 x 5,829).
- Methods and supplement now state that the analysis plan was not publicly registered.
- AI disclosure: Claude Opus 5.6 added to the models used.
- Limitation "Supplement use was self-reported" restored (removed in v7.8).
- Supplement: reproducibility paragraph now separates the v7.5 clean-room run from the later breastfeeding correction; two wrong table references fixed (S4 to S28, S12 to S6); joint-scenario note now cites Table S30; journal name removed.
- Figure 1: right-hand boxes were clipped; redrawn.
- No estimates changed.
- Conflicts of interest: all four authors' officer roles at HopeInHands are now disclosed (previously "None").
- Title page: the personal acknowledgment was removed at the corresponding author's instruction, and the generative AI statement was shortened (same tool, models and uses). The longer statement remains in the README and supplement.
- Zenodo DOI corrected to the all-versions DOI (10.5281/zenodo.25308490). The DOI cited before (ending 491) opens one early version only.

## Version 7.10 (28 Dec 2026): author list
- One co-author was removed from the author list at his own request, as reported by the corresponding author. The remaining three authors contributed equally and share first authorship. Title page, manuscript, supplement header, README, CITATION.cff and .zenodo.json updated.
- No analysis, numbers or other text changed.

## Version 7.11 (29 Dec 2026): citation update
- Introduction: the description of Eicher-Miller 2009 corrected from "adolescents" to "ages 3–19 years", the age range that study analyzed.
- Added Pfeiffer 2026 (Curr Dev Nutr 10, 107689), a CDC-led NHANES 1999–2023 biomarker analysis that found no significant change in iron biomarkers at ages 1–5 years. It is cited with the other reports of stable iron status. References 14–36 are renumbered 15–37.
- One phrase shortened ("our search found") to keep the main text at 5,000 words.
- No analysis, numbers or conclusions changed. The supplement is unchanged.

## Version 7.12 (30 Dec 2026): supplement footnote correction
- Supplement, note under Table S31 (page S35): a raw Hitachi ferritin value of 10 harmonizes to 12.0009 µg/L, not 11.99 µg/L as printed. The Supplementary methods and Table S9 already gave the correct value.
- Same note: the cross-reference for the simulation draws corrected from Table S13 to Table S9.
- No analysis, numbers in any table, or conclusions changed. The manuscript is unchanged from version 7.11.

## Version 7.13 (1 Jan 2027): author name spelling
- Second author's given name corrected to "Mustafojon" (previously printed as "Mustafajon") in the manuscript, title page, supplement, README, CITATION.cff, .zenodo.json and docs.
- No analysis, numbers or other text changed.
