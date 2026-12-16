# Technical review document for an independent biostatistician

**Purpose.** This document lets a human biostatistician check every quantitative step without reading all of the code. The analysis code was written with AI assistance (Claude) and re-run from raw public files with automated checks. Section 9 lists the choices that rest on expert judgment.

Repository layout: `code/` (one script per analysis), `results/` (machine outputs), `tests/test_checks.py` (65 automated checks), `run_all.sh` (download → results → tests).

---

## 1. Data, population and samples
- NHANES 2005–06 (D), 2007–08 (E), 2009–10 (F), 2015–16 (I), 2017–Mar 2020 (P_), 2021–23 (L). No pediatric ferritin was released for 2011–14.
- Domain: RIDAGEYR 1–5 and examined (RIDSTATR = 2), n = 7,150.
- Blood results (ferritin and hemoglobin): 4,074. CRP >5 mg/L excluded: 223. Analytic sample: 3,851. CRP not measured: 868, retained.
- Association sample: 2005–2020 with complete covariates and ID, n = 3,302 (202 cases).
- Age in months:
  - RIDAGEEX (D–F) and RIDEXAGM (I, L) give age at examination.
  - P_ releases only RIDAGEMN (screening age) under 24 months. Otherwise age is RIDAGEYR×12+6, which is used only to form age groups.
- 39 children were ≥72 months at examination. They were kept in the 36–71-month group, because eligibility is defined by age at screening. `build.py` and `independent_build.R` both produce these counts.

## 2. Weights
- Exam weight: `w_mec` = WTMEC2YR × (2 / 13.2) for the 2-year cycles, and WTMECPRP × (3.2 / 13.2) for P_.
- 2021–23 laboratory analyses use the phlebotomy weight WTPH2YR × (2/13.2). This weight already adjusts for blood-draw nonresponse, whereas the 2005–2020 exam weights do not. **Question for reviewer:** is mixing the two in the six-cycle prevalence acceptable? The 2021–23 cycle contributes 8 cases.
- Dietary weights: WTDRD1 (WTDRD1PP for P_) × years/13.2.
- **Nonresponse inverse-probability weights (IPW).**
  - Fitted among all 6,491 examined children in 2005–2020.
  - Survey-weighted logistic model of P(ferritin and Hb observed) on age group, sex, race/Hispanic origin, income group (+missing), cycle and household food security (+missing).
  - Weight = w_mec / p̂.
  - The model is refitted in every bootstrap replicate (custom IRLS, `screening_ipw.py`, `capacity.py`).
  - No trimming. Balance and effective n are in Table S13.

## 3. Variance estimation
- **Taylor linearization** (`survey.py`).
  - Strata and PSUs are made unique within cycle: 202 PSUs in 100 strata (`data/design_psus.csv`, written by `design.py` from the full DEMO files).
  - Domain estimation over the full design: PSUs with no domain members contribute zero score totals, equivalent to `survey::subset`.
  - Between-PSU, with-replacement variance with the n_h/(n_h−1) factor.
  - df = PSUs − strata in the cycles used: 102 (six cycles), 87 (2005–2020).
  - Intervals use t(df).
  - Verified against R `survey` 4.2.1 to 6 decimals (Table S16). R's svyglm default residual df (72) differs slightly.
- **Rao–Wu rescaled bootstrap** (screening, capacity, MNAR, quantile regression).
  - In each stratum, draw n_h−1 PSUs with replacement; multiplier = (n_h/(n_h−1)) × (times drawn); weights are multiplied by it.
  - Percentile intervals.
  - Seeds: 42 (screening and capacity), 909 (MNAR), 7 (quantile regression), 11 and 2026 (robustness, extended).
  - **Question:** with n_h = 2 in most strata, each replicate draws one PSU per stratum, so every replicate is a half-sample. Is the percentile interval adequate, or should a bias-corrected or BRR-type approach be used?

## 4. Harmonization equations
- Hitachi → E170: E170 = 10^(0.989·log10(Hitachi) + 0.049) (FERTIN_F analytic note; n 773, r 0.986).
- E170 → e601: e601 = 0.2243 + 1.079·E170 (FERTIN_I note; intercept 95% CI −0.0069 to 0.4554, slope 1.070 to 1.088). Released 2015–16 E170 values were already converted.
- No intermediate rounding.
- 2005–10 ferritin values are integers, so the rounding sensitivity uses ±0.5 µg/L (`harmonization_check.py`).
- Parameter uncertainty: slope and intercept are drawn from approximate sampling distributions. **The Hitachi equation has no published CI, so its uncertainty was approximated.** **Question:** is the approach in `extended.py` (normal draws with assumed SEs) defensible, or should this analysis be presented as illustrative only?

## 5. Outcome definitions
- WHO: ferritin <12 µg/L (<60 months) or <15 (≥60 months), strict inequality.
- AAP/ASH 2026: ferritin ≤20, inclusive.
- TBI = −[log10(sTfR×1000/ferritin) − 2.8229]/0.1207, with sTfR on the Flowers scale (1.5·Roche + 0.35). TBI <0 means ID; n = 3,244.
- Anemia: WHO 2024 cutoffs (10.5 / 11.0 / 11.5 g/dL).
- Boundary tests are in `tests/test_checks.py`.

## 6. Models
- Model C: survey logistic regression of ID on FI, age group, sex, race/Hispanic origin, income group, cycle, WIC and insurance. A minimal confounder model is also fitted. Predictive margins give the prevalence ratio and difference.
- Multiple imputation (mice, 20 imputations, PMM for income, logistic for binary covariates; Barnard–Rubin df). **Question:** the imputation model does not include the design variables (strata/PSU). Is that acceptable here?

## 7. Capacity (screening) calculations
- For a rule score s (higher = tested first), weights w and outcome y (0/1, or fractional in the MNAR analysis), groups are sorted by s descending.
- With W_g = Σw and Y_g = Σwy per group, and capacity c, the share tested in group g is min(1, max(0, (c·ΣW − W_{<g}) / W_g)).
- Cases found = Σ_g take_g·Y_g / ΣY. This is the expectation under random ordering within ties.
- Random selection gives found = c exactly. A binary rule is piecewise linear in c. Up to its flagged share the slope is p_flagged / p_overall; after that, remaining capacity is filled at random from unflagged children, and the slope is p_unflagged / p_overall (exam weights, WHO cutoffs: age 1.50 then 0.74; FI 0.81 then 1.05). An automated check confirms that the curves have these slopes.
- Combined rules use score 2·age + FI.
- **Simultaneous bands**: sup-t, crit = 95th percentile over replicates of max_c |(θ*_c − θ̂_c)/sd*_c| for c in 5–95% in 5% steps; band = θ̂ ± crit·sd*. **Questions:** (a) Is centring on θ̂ rather than on the bootstrap mean appropriate? (b) Is the 5% grid fine enough? Contrasts are piecewise linear in c, so extrema occur at kinks (22%, 34%), and 35% is on the grid.
- **Scenarios per 100,000**: cases = prev × 100,000 (same sample and weights); found = capture × cases; recomputed in every replicate.

## 8. MNAR delta-adjusted pattern-mixture model
- Population: 5,728 = 3,302 respondents + 2,426 nonrespondents (examined, complete covariates, 2005–2020; respondents with CRP >5 excluded).
- Imputation model: exam-weighted logistic regression of ID on the Model C covariates, among respondents.
- Nonrespondent i: ỹ_i = expit(x_iβ̂ + δ_i), a fractional outcome. Estimands are recomputed on all 5,728 children using exam weights: the Model C OR (IRLS with fractional y) and capture at 25%.
- Scenarios:
  - δ for all nonrespondents.
  - δ for FI nonrespondents only, or for FS nonrespondents only.
  - Grid over (δ_FS, δ_FI).
  - Grid over (δ_12–35m, δ_36–71m) + {0, 0.5, 1.0}·FI.
  - δ by period.
- Bootstrap: 500 Rao–Wu replicates with the imputation model refitted in each. The bootstrap includes imputation-model uncertainty but not between-imputation noise, because fractional outcomes are used.
- Benchmark sensitivity ranges: |δ| ≤ log 1.5 and |δ| ≤ 0.83 (the largest |log OR| in the imputation model). These are reference points, not estimates; the true δ is not identifiable.
- **Questions:**
  - (a) Is the largest measured covariate effect a reasonable benchmark for the sensitivity range? Would external evidence on who refuses phlebotomy be better?
  - (b) Respondents with CRP >5 are excluded, but nonrespondents may include inflamed children. Is assuming nonrespondents come from the CRP ≤5 population acceptable?
  - (c) Should an outcome-level shift (in log ferritin) be preferred to a log-odds shift?
  - (d) Is it acceptable that the analysis uses exam weights for all 5,728 children, with the delta model replacing IPW?

## 8a. Empirical δ anchor (`nonresponse_anchor.py`)
- Partial respondents: 602 nonrespondents with a CBC (Hb, MCV, RDW) but no ferritin.
- Auxiliary model: exam-weighted logistic regression of ID on the Model C covariates + Hb + MCV + RDW (linear), fitted to 3,302 respondents. Weighted c-statistic 0.82, versus 0.65 for covariates only.
- δ̂ = logit(mean_w p̂_aux) − logit(mean_w p̂_cov) over partial respondents (overall, FI, FS).
- 500 Rao–Wu replicates with both models refitted.
- **Question:** is a marginal (logit of mean) contrast appropriate, or should δ be estimated conditionally?

## 8b. Independent validation (`validation_1999_2004.py`)
- NHANES 1999–2004 children aged 1–5 years, examined, with ferritin and Hb, CRP ≤5 mg/L.
- BioRad → Hitachi conversion with the NCHS piecewise equations (L06TFR_C). These are percentile-matched, have no published SE and are discontinuous at 25 µg/L. Then the same E170/e601 conversions as the primary analysis.
- Weights: WTMEC4YR×2/3 and WTMEC2YR×1/3. Strata unique within 1999–2002 and 2003–04 (43 strata, 87 PSUs).
- Capture differences at 25% and 35%; sup-t bands over 5–95%; OR adjusted for age group, sex, race/Hispanic origin and income group.
- Prespecified criteria are in the analysis plan, amendment 2.

## 9. Questions needing expert judgment (summary)
1. Mixing phlebotomy weights (2021–23) with exam weights (2005–2020) in the pooled six-cycle prevalence.
2. Percentile Rao–Wu intervals with two PSUs per stratum.
3. Approximating Hitachi-equation parameter uncertainty.
4. MI imputation model without design variables.
5. Sup-t band centring and grid.
6. MNAR benchmark range and the CRP assumption for nonrespondents.
7. Whether the 2-point "practically negligible" threshold for the age advantage (fixed before the analysis) is sensible.
8. Whether the IPW response model should include more predictors (for example WIC, insurance), which are missing for some nonrespondents.
9. Whether quantile regression with survey weights and Rao–Wu bootstrap (`qr_boot.py`) is appropriate for ferritin percentiles.

## 10. Computational reproduction
- Full pipeline from a fresh CDC download in an empty folder (see `REPRODUCIBILITY_REPORT.md`).
- Independent R reconstruction of the sample and Model C.
- Python versus R survey agreement.
- 75 automated checks.
