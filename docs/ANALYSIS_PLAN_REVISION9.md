# Analysis plan — revision 9 (written before any revision-9 analysis was run)

Date: 2026-12-14. Pre-revision results are kept in `frozen_v1/results/` for the before/after comparison.
No primary specification (sample, weights, definitions, Model C covariates, cutoffs) is changed in this revision.

## A. Informative (MNAR) blood-draw nonresponse — delta-adjusted pattern-mixture sensitivity analysis

Population: children aged 1–5 years examined in 2005–2020 with complete Model C covariates (n = 5,909).
Children with a ferritin and hemoglobin result and CRP >5 mg/L (n = 181) are excluded, as in the main analysis.
That leaves 3,302 observed and 2,426 without a blood result (5,728 in all).
Assumption: children without a blood result come from the CRP ≤5 population. This cannot be checked.

Missingness types are treated separately:
- **Blood nonresponse**: no ferritin and/or no hemoglobin. This is the subject of this analysis.
- **CRP not measured** (868 children with ferritin): retained as in the main analysis, with a separate existing sensitivity analysis.
- **sTfR missing**: affects only the total body iron (TBI) definition.
- **Covariate missingness**: handled by the existing multiple imputation analysis.

Method:
1. Fit an imputation model among observed children: survey-weighted logistic regression of ID (WHO cutoffs) on the Model C covariates (food insecurity, age group, sex, race and Hispanic origin, income group, cycle, WIC, insurance). This is MAR given those covariates.
2. For each nonrespondent, P(ID) = expit(linear predictor + δ). δ is the log-odds difference in ID between nonrespondents and respondents with the same covariates.
3. Each nonrespondent contributes its fractional expected outcome. This gives the same point estimates as infinitely many imputations.

Scenarios:
- **S1**: one δ for all nonrespondents.
- **S2**: δ_FI for food-insecure nonrespondents only (δ_FS = 0).
- **S3**: δ_FS for food-secure nonrespondents only (δ_FI = 0).
- **S4**: a grid over (δ_FS, δ_FI) — heatmap.
- **S5**: a grid over (δ_young for 12–35 months, δ_old for 36–71 months), crossed with δ_FI ∈ {0, 0.5, 1.0}.
- **S6**: δ applied to 2005–2010 nonrespondents only, or to 2015–2020 nonrespondents only.

Grid: δ from −2.0 to +2.0 in steps of 0.1 (OR 0.14 to 7.4).

Estimands, all on the 5,728 children with exam weights:
- (E1) Model C food-insecurity OR.
- (E2) Food insecurity (FI) minus random, case capture at 25% capacity.
- (E3) Age 12–35 months minus FI, case capture at 25% capacity.

Tipping points, all fixed in advance:
- **T1** OR reversal: the E1 point estimate ≥ 1. We also report the δ at which the 95% CI upper bound first reaches 1 (the MAR baseline may already include 1).
- **T2** FI beats random: the E2 point estimate > 0, and its 95% lower bound > 0.
- **T3** FI beats age: the E3 point estimate < 0.
- **T4** Age advantage practically negligible: E3 ≤ 2 percentage points. The threshold of 2 points was fixed before analysis. It is about one-eighth of the observed advantage, and it is a judgment call, not a standard.

Plausibility benchmarks: no data identify δ, so **all δ values are hypothetical**. The only empirical anchor is the size of the measured covariate effects in the imputation model.
- |δ| ≤ log 1.5 = 0.41: "modest", smaller than most measured predictors.
- 0.41 < |δ| ≤ log(OR of the strongest measured predictor, age 24–35 months) ≈ 0.83: "large", as strong as the strongest measured predictor.
- |δ| > 0.83: "extreme", beyond any measured predictor.

Uncertainty: Rao–Wu rescaled bootstrap (500 replicates, seed 909). The imputation model is refitted in every replicate. Intervals are percentile intervals and are computed along the 1-D lines (S1–S3, S6) at steps of 0.25. The heatmaps report point estimates.

No claim is made that the sensitivity analysis removes bias.

## B. Screening capacity curves
- Rules: random; FI; income <100% FPL; age 12–35 months; age then FI; age then cow's milk ≥500 g/day (exploratory, dietary subsample and dietary weights only).
- Definitions: WHO ferritin; ferritin ≤20 µg/L (AAP); TBI <0 mg/kg.
- Weights: exam weights, and nonresponse inverse-probability weights (the existing response model, refitted per replicate).
- Capacity: 1–100% in 1% steps for the curves.
- Bootstrap: 500 Rao–Wu replicates at 5% steps (seed 910), giving pointwise percentile intervals. Simultaneous 95% bands for the contrasts age − FI and FI − random use the sup-t method over 5–95% capacity.
- Tabulated capacities: 10, 25, 35, 50, 75 and 100%.
- No per-capacity confirmatory tests.
- Ties within a rule's group are filled at random (proportional allocation).

## C. Scenarios per 100,000 children aged 1–5 years
Recomputed from the same population, definition and weights as B, and taken from the same bootstrap replicates.

Quantities: tested; cases found and missed; tested without ID; tests per case found; extra cases vs random; extra cases vs FI. Capacities: 10, 25, 35, 50 and 75%.

Assumptions: hypothetical capacity; the rule's flag is known without error; no further nonresponse; no treatment effect; NHANES 2005–2020 prevalence. These are not forecasts.

## D. Iron deficiency without anemia (IDNA)
Done only if the literature check shows the analysis is justified. All six cycles (n = 3,851), WHO 2024 anemia cutoffs, and the three ID definitions.

Reported:
- Weighted IDNA prevalence.
- Share of children with ID who are not anemic.
- Sensitivity, specificity, PPV and NPV of anemia for ID, by age group.
- Survey (Taylor) 95% CIs.

## E. Out of scope (Paper 2)
Multivariable individual prediction, penalized regression, machine learning, calibration, decision curves and risk calculators.

## Amendment 1 (made after the first capacity run, before any interpretation)
The capacity bootstrap seed was changed from 910 to 42, so the replicates are the same as those behind the published 25% and 35% intervals (revision3.py, screening_ipw.py). This keeps the curves and the tables consistent. With seed 910 the 25% WHO age − FI interval was 10.1 to 24.1; with seed 42 it is 8.8 to 24.2. The difference is Monte Carlo error. No estimate, rule or threshold changed.

## Amendment 2: external (independent-sample) validation in NHANES 1999–2004. Written 14 Dec 2026, before any 1999–2004 outcome data were analysed.
Purpose: test whether the targeting findings hold in children who were not used in any primary analysis.

Sample: NHANES 1999–2000, 2001–02 and 2003–04 children aged 1–5 years, examined, with ferritin and hemoglobin; CRP >5 mg/L excluded, as in the primary analysis.

Ferritin harmonization:
- 1999–2002 BioRad values go to the Hitachi scale with the CDC piecewise equations in the L06TFR_C analytic note: ≤25: 1.2534x + 1.4683; 25–65: 1.2001x + 1.4693; >65: 1.0791x + 4.8183. The released 2003–04 values are already on the Hitachi scale.
- Then Hitachi → E170 → e601 with the same equations as the primary analysis.
- The BioRad bridge comes from percentile matching, not split samples, and has no published uncertainty. This is a stated limitation.

Definitions and measures:
- ID: WHO cutoffs (primary for validation) and ferritin ≤20 µg/L (AAP).
- Household food insecurity: HHFDSEC 3–4 (1999–2002) or FSDHH 3–4 (2003–04).
- Age in months: RIDAGEEX.

Weights and design:
- 1999–2002 use WTMEC4YR × 2/3, and 2003–04 uses WTMEC2YR × 1/3 (NCHS pooling rule).
- Design: SDMVSTRA/SDMVPSU, made unique by cycle.

Prespecified validation estimands (exam weights):
- (V1) FI minus random selection and age 12–35 months minus FI, cases found at 25% and 35% capacity, with 500 Rao–Wu replicates (seed 2004).
- (V2) Capacity curves at 5–95% with sup-t simultaneous bands.
- (V3) Survey-weighted OR for FI, adjusted for age group, sex, race and Hispanic origin, and income group. WIC and insurance are not used, because they are not harmonized across these cycles.

Prespecified success criteria (stated before analysis):
- The primary finding replicates if the age − FI difference at 25% capacity is positive with a 95% lower limit above 0.
- The FI finding replicates if the FI − random interval at 25% includes 0 or lies below 0.
- Results are reported whatever they show.

## Amendment 3: empirical anchor for δ from partial blood respondents. Written 14 Dec 2026, before analysis.
The public phlebotomy files (PH, PH_B, PH_C) contain only fasting information. Reasons why venipuncture was not done are not released, so they cannot be used.

Partial respondents are children in the 5,728-child MNAR population who had a complete blood count (hemoglobin, MCV, RDW) but no ferritin, usually because too little serum was collected.

Method:
1. Among full respondents, fit an exam-weighted logistic model of ID (WHO cutoffs) on the Model C covariates plus hemoglobin, MCV and RDW (linear terms) — the "auxiliary model".
2. For each partial respondent, compute the log-odds from the auxiliary model and from the covariate-only imputation model used in mnar.py.
3. The anchored δ is the logit of the weighted mean auxiliary-model probability minus the logit of the weighted mean covariate-only probability. It is computed overall and separately for food-insecure and food-secure partial respondents.
4. Uncertainty: 500 Rao–Wu replicates (seed 2005), refitting both models in each replicate.

Interpretation:
- This anchors δ only for partial respondents, a subset of nonrespondents.
- Children with no blood drawn at all may differ in other ways.
- The auxiliary model is an imputation device for this sensitivity analysis. It is not a screening or prediction model, and it is not reported as one.

## Amendment 4: response to the December 2026 independent limitations review. Written 14 Dec 2026, before any of these analyses were run.
The primary specification is unchanged. All analyses below are sensitivity or secondary analyses. Exam weights and the same 500 Rao–Wu replicates (seed 42) are used unless stated.

**R1. Joint missingness description**
- Among examined children (2005–2020): the share without blood results, by age group × household food security.
- Among blood respondents: the share with CRP not measured, by age group, cycle and food security.
- Pattern counts: blood missing; blood with CRP missing; blood with CRP ≤5; blood with CRP >5.

**R2. Inflammation-sensitivity targeting.** Case capture at 25% and 35% capacity (age − FI; FI − random), WHO cutoffs, in three samples:
- (a) Children with measured CRP only (CRP ≤5).
- (b) Inflammation-inclusive: all blood respondents including CRP >5. Ferritin is BRINDA-adjusted (the sensitivity.py regression) where CRP is measured, and left unadjusted where CRP is missing.
- (c) As (b), restricted to children with measured CRP.
- Covariate completeness is the same as in the primary targeting sample.

**R3. Joint MNAR scenarios with uncertainty.** Grid:
- δ for nonrespondents aged 12–35 months ∈ {−0.8, −0.4, 0, 0.4, 0.8}.
- δ for nonrespondents aged 36–71 months ∈ {−0.8, −0.4, 0, 0.4, 0.8}.
- Additional δ for food-insecure nonrespondents ∈ {0, 0.5, 0.83}.

For each scenario: age − FI and FI − random at 25% with 500-replicate intervals (seed 909, imputation model refitted). Report the number of scenarios in which:
- the age − FI point estimate ≤ 2 points;
- the age − FI lower limit ≤ 0;
- the FI − random point estimate > 0;
- the FI − random lower limit > 0.

**R4. Assay uncertainty propagated into targeting**
- 1,000 draws of the bridging parameters and integer-rounding offsets, using the same distributions as extended.py.
- In each draw, harmonized ferritin and ID are recomputed for 2005–2010, along with age − FI and FI − random at 25% and 35%.
- Each draw is paired with one Rao–Wu replicate (seed 4004), so the interval reflects measurement and sampling uncertainty jointly.
- Reported: deterministic estimate; median and 2.5–97.5 percentiles over draws, without and with sampling.

**R5. Classification-threshold sensitivity**
- Single ferritin cutoffs of 10–20 µg/L at all ages (strict "<"; plus ≤20), and the WHO age-specific primary definition.
- Age − FI and FI − random at 25%, with 500-replicate intervals.

**R6. Two additional comparators, specified now and evaluated in the primary sample (three definitions) and in the 1999–2004 validation sample:**
- "Age 12–35 months, then income below poverty".
- "Finer age": 12–23 months first, then 24–35 months, then the rest.

The milk rule remains labelled exploratory and post hoc. No multivariable prediction model is fitted; that is reserved for Paper 2.

## Amendment 5 (15 Dec 2026, written before running): ferritin-only eligibility
The primary sample requires both ferritin and hemoglobin. This is because the analysis plan specified anemia and iron deficiency anemia as secondary outcomes, and because one shared blood-result sample keeps the denominators identical across all outcomes. Iron deficiency itself depends only on ferritin. Sensitivity analysis R7 relaxes the hemoglobin requirement: it includes every child with a ferritin result and a positive weight, whether or not hemoglobin was measured. R7 then repeats three analyses: prevalence; the Model C OR (survey-weighted logistic regression; Rao–Wu 500 replicates, seed 42); and case capture at 25% and 35% (age − FI; FI − random). Code: `code/revision11.py`.
