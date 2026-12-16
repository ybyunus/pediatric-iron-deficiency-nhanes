"""Weighted quantile regression of ferritin on food insecurity (Model C covariates) at the 10th, 25th and 50th
percentiles, with a Rao-Wu rescaled bootstrap: in each stratum of the full 2005-2020 design, n_h - 1 PSUs are drawn
with replacement and weights are multiplied by n_h/(n_h - 1) x times drawn. 1,000 replicates.
Estimates are conditional quantile differences (given covariates), not differences in marginal distributions."""
import sys, json, numpy as np, pandas as pd
from scipy.optimize import linprog
sys.path.insert(0, "code")
D = pd.read_csv("data/nhanes_analytic.csv")
for c in ["age_grp", "reth4", "pir_grp", "cycle"]: D[c] = D[c].astype(str)
C = ["food_insecure", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"]
M = D.dropna(subset=C + ["ID"]).reset_index(drop=True)
REF = {"age_grp": "3-5y", "reth4": "NH White", "pir_grp": ">=3.50", "cycle": "2017-20"}
X = pd.DataFrame({"Intercept": 1.0}, index=M.index)
for t in C:
    if t in REF:
        for lv in sorted(M[t].unique()):
            if lv != REF[t]: X[f"{t}_{lv}"] = (M[t] == lv).astype(float)
    else: X[t] = M[t].astype(float)
j = list(X.columns).index("food_insecure"); Xv = X.values; y = M.fer_h.values; w0 = M.w.values / M.w.mean()
def wqr(Xm, yv, wv, tau):
    n, p = Xm.shape
    c = np.concatenate([np.zeros(p), tau * wv, (1 - tau) * wv])
    A = np.hstack([Xm, np.eye(n), -np.eye(n)])
    r = linprog(c, A_eq=A, b_eq=yv, bounds=[(None, None)] * p + [(0, None)] * (2 * n), method="highs")
    return r.x[j] if r.status == 0 else np.nan
full = pd.read_csv("data/design_psus.csv"); full = full[full.cycle.isin(M.cycle.unique())]
by_h = full.groupby("strata").psu.apply(list)
R = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
rng = np.random.default_rng(7); out = {}
mults = []
for r in range(R):
    m = {}
    for h, ps in by_h.items():
        nh = len(ps); pick = rng.choice(ps, size=nh - 1, replace=True)
        for p_ in ps: m[p_] = 0.0
        for p_ in pick: m[p_] += nh / (nh - 1)
    mults.append(M.psu.map(m).values)
for tau in (0.10, 0.25, 0.50):
    est = wqr(Xv, y, w0, tau); boots = []
    for mu in mults:
        keep = mu > 0
        boots.append(wqr(Xv[keep], y[keep], (w0 * mu)[keep], tau))
    b = np.array(boots); ok = np.isfinite(b); se = np.std(b[ok], ddof=1)
    out[f"p{int(tau*100)}"] = {"estimate": round(float(est), 2), "se": round(float(se), 3),
        "ci_normal": [round(float(est - 1.96 * se), 2), round(float(est + 1.96 * se), 2)],
        "ci_percentile": [round(float(np.percentile(b[ok], 2.5)), 2), round(float(np.percentile(b[ok], 97.5)), 2)],
        "replicates": int(ok.sum()), "failed": int((~ok).sum())}
    print(tau, out[f"p{int(tau*100)}"], flush=True)
out["method"] = f"Rao-Wu rescaled bootstrap, {R} replicates, n_h-1 PSUs per stratum (2-PSU strata: 1 PSU drawn, weight x2)"
json.dump(out, open("results/quantile_boot.json", "w"), indent=1)
