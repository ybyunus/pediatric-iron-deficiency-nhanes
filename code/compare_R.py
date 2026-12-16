"""Compare Python Model C (coefficients, SEs, CIs, df) and overall prevalence with R survey."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code"); from survey import svy_logit, svy_mean, tq
import survey
D = pd.read_csv("data/nhanes_analytic.csv")
R = pd.read_csv("results/R_modelC.csv")
terms = ["age_grp", "male", "reth4", "pir_grp", "cycle", "food_insecure", "wic", "insured"]
cc = D.dropna(subset=terms + ["ID"]).copy()
for t, ref in [("age_grp", "3-5y"), ("reth4", "NH White"), ("pir_grp", ">=3.50"), ("cycle", "2017-20")]: cc[t] = cc[t].astype(str)
X = pd.DataFrame({"(Intercept)": 1.0}, index=cc.index)
Rnames = list(R.term)
for n in Rnames[1:]:
    for t in ["age_grp", "reth4", "pir_grp", "cycle"]:
        if n.startswith(t): X[n] = (cc[t] == n[len(t):]).astype(float); break
    else: X[n] = cc[n].astype(float)
b, V = svy_logit(X.values, cc.ID.values, cc.w.values, cc.strata.values, cc.psu.values); se = np.sqrt(np.diag(V)); q = tq()
P = pd.DataFrame({"term": Rnames, "beta_py": b, "se_py": se, "lo_py": b - q * se, "hi_py": b + q * se, "df_py": survey.LAST_DF})
M = P.merge(R, on="term"); M["d_beta"] = (M.beta_py - M.beta).abs(); M["d_se"] = (M.se_py - M.se).abs()
M["d_ci"] = np.maximum((M.lo_py - M.lo).abs(), (M.hi_py - M.hi).abs())
M.to_csv("results/R_vs_python_modelC.csv", index=False)
p, s, n = svy_mean(D.ID, D.w, D.strata, D.psu)
print(f"n={len(cc)}; max |d beta| {M.d_beta.max():.2e}; max |d SE| {M.d_se.max():.2e}; max |d CI| (log-odds) {M.d_ci.max():.2e}; df py {survey.LAST_DF} vs R {int(R.df.iloc[0])}")
print(f"prevalence py {p:.6f} SE {s:.6f} df {survey.LAST_DF}")
