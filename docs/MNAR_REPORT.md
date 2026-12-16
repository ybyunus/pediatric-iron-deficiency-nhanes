# Informative (MNAR) blood-draw nonresponse: delta-adjusted sensitivity analysis

Plan: `docs/ANALYSIS_PLAN_REVISION9.md` §A, written before the analysis was run. Code: `code/mnar.py`. Output: `results/mnar.json`. Figures: `fig5_mnar.png`, `figS2_mnar_heatmap.png`. Table: Supplementary Table S20.

## What was done
- **Population.** 5,728 children examined in 2005–2020 with complete Model C covariates. Of these, 3,302 had ferritin and hemoglobin results and CRP ≤5 mg/L, and 2,426 had no blood result (42.2% weighted; 565 food insecure; 1,403 aged 12–35 months).
- **Model.** An exam-weighted logistic imputation model of iron deficiency (WHO cutoffs) on the Model C covariates was fitted to the 3,302 respondents.
- **Delta adjustment.** Each nonrespondent got P(ID) = expit(η + δ) as a fractional outcome, which is the infinite-imputation point estimate. δ is the log OR of iron deficiency for nonrespondents versus respondents with the same covariates.
- **Estimands.**
  - Model C OR for food insecurity.
  - Food insecurity (FI) minus random selection, percentage of cases found at 25% capacity.
  - Age 12–35 months minus FI, at 25% capacity.
- **Uncertainty.** 500 Rao–Wu replicates (seed 909), with the imputation model refitted in each replicate.
- **Benchmark sensitivity ranges.** |δ| ≤ 0.41 (OR 1.5) and |δ| ≤ 0.83 (OR 2.3, the strongest measured covariate effect, age 24–35 months). These are reference points, not estimates of the missingness mechanism. Values outside them are not necessarily implausible. **The true δ cannot be identified from the observed data.** Earlier drafts labelled these ranges modest, large and extreme. Version 7 replaces those labels with explicit δ values.

## Results

| Scenario | OR reaches 1 | FI beats random | FI beats age | Age advantage ≤ 2 points |
|---|---|---|---|---|
| Same δ for all nonrespondents | not reached (OR 0.68–0.73 for δ from −2 to 2) | not reached | not reached | not reached |
| δ for food-insecure nonrespondents only | δ = +0.77 (OR 2.2; within ±0.83) | δ = +0.67 (OR 1.95; within ±0.83) | δ = +1.90 (OR 6.7) | δ = +1.72 (OR 5.6) |
| δ for food-secure nonrespondents only | δ = −1.19 (OR 0.30) | δ = −0.78 (OR 0.46; within ±0.83) | not reached | not reached |
| δ for 2005–2010 or 2015–2020 nonrespondents only | not reached | not reached | not reached | not reached |

*Interval-based thresholds for food-insecure nonrespondents only:*
- OR upper limit reaches 1 at δ = +0.25.
- OR lower limit reaches 1 at δ = +1.5.
- FI − random lower limit exceeds 0 at δ = +1.5.
- Age − FI lower limit reaches 0 at δ = +1.25.

**Joint grids, with every |δ| ≤ 0.83:**
- Food security grid: the minimum age advantage is +4.3 points, the maximum OR is 1.33, and the maximum FI − random is +5.7 points.
- Age grid, with an extra δ of 0.5 for food-insecure nonrespondents: the minimum age advantage is +1.7 points, which crosses the prespecified 2-point threshold.
- The 1.7-point minimum occurs at δ = −0.8 (aged 12–35 months), +0.8 (aged 36–71 months) and an extra +0.5 for food-insecure nonrespondents.
- With an extra δ of 1.0 for food-insecure nonrespondents: the age advantage can fall to −2.4 points.

## Interpretation (revised conclusions)
1. **The inverse FI–ID association is not robust.**
   - If food-insecure children who were not bled had about twice the iron deficiency odds of comparable respondents, the OR would be 1.
   - That size is within the range of measured covariate effects.
   - The manuscript now says the association shows *no evidence of higher risk*, not lower risk.
2. **The finding that FI does not beat random selection** holds unless food-insecure nonrespondents have markedly higher iron deficiency (δ ≥ 0.67 for the point estimate; δ ≥ 1.5 for the interval).
3. **The direction of the age advantage is preserved within the benchmark ranges, but its practical size is not.**
   - With δ varied for food-insecure children alone, it becomes negligible at δ = 1.72 (OR 5.6) and reverses at δ = 1.90 (OR 6.7).
   - With joint departures by age and food security, each within ±0.83, it can fall to 1.7 points, below the prespecified 2-point threshold.
   - FI can outperform random selection at δ ≥ 0.67 for food-insecure nonrespondents.
   - The screening conclusions are therefore not robust to every pattern of informative nonresponse.
4. Uniform MNAR, the same δ for everyone, changes none of the conclusions.

## Assumptions and what this does not do
- Nonrespondents are assumed to come from the CRP ≤5 mg/L population. This cannot be checked.
- Missing CRP, missing sTfR and missing covariates are separate mechanisms, handled elsewhere (Tables S4 and S12, and the TBI-specific n).
- The delta model shifts the log odds additively. Other MNAR forms (for example ferritin-level shifts) were not explored.
- Bias is not claimed to be eliminated. The analysis shows how strong informative nonresponse would need to be to change each conclusion.
- A naive Taylor interval that treats imputed outcomes as data (0.57–0.86 at δ = 0) is too narrow and is not reported.

## Version 7.1: empirical anchor from partial respondents (plan amendment 3)
- **Reasons for missing blood.** The public phlebotomy files contain fasting information only. The reasons venipuncture was not done are not released.
- **Partial respondents.** 602 nonrespondents had a complete blood count (Hb, MCV, RDW) but no ferritin. An auxiliary model was fitted to respondents: covariates plus Hb, MCV and RDW. Its weighted c-statistic was 0.82, versus 0.65 for covariates alone.
- **Anchored δ** (500 replicates):
  - All partial respondents: −0.10 (−0.29 to 0.10).
  - Food-insecure: −0.19 (−0.54 to 0.14).
  - Food-secure: −0.09 (−0.28 to 0.12).
  - Difference: −0.10 (−0.46 to 0.21).
- **Reading.** For partial respondents, the data point toward MAR, or slightly lower risk among nonrespondents. Every upper limit is far below the tipping points (0.67, 0.77).
- **Limit.** 1,824 nonrespondents had no blood count at all, and nothing in the public data informs their δ.
