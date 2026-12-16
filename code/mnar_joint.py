"""Revision 10, R3: joint age-by-food-security delta-adjusted scenarios with bootstrap uncertainty.
Plan: docs/ANALYSIS_PLAN_REVISION9.md, Amendment 4 (written before analysis). Same population, imputation model and
fractional-outcome method as mnar.py; 500 Rao-Wu replicates (seed 909) with the imputation model refitted in each."""
import sys, json, itertools, numpy as np, pandas as pd
from scipy.special import expit
B = int(sys.argv[1]) if len(sys.argv) > 1 else 500
C = ["food_insecure", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"]
REF = {"age_grp": "3-5y", "reth4": "NH White", "pir_grp": ">=3.50", "cycle": "2017-20"}
A = pd.read_csv("data/nhanes_kids_1to5_all.csv")
E = A[(A.w_mec > 0) & (A.cycle != "2021-23")].dropna(subset=C).copy()
E["blood"] = E.LBXFER.notna() & E.LBXHGB.notna()
E = E[~(E.blood & (E.crp > 5))].reset_index(drop=True)
assert len(E) == 5728
for c in ["age_grp", "reth4", "pir_grp", "cycle"]: E[c] = E[c].astype(str)
obs = E.blood.values; mis = ~obs; y_obs = E.ID.fillna(0).values.astype(float)
X = pd.DataFrame({"Intercept": 1.0}, index=E.index)
for t in C:
    if t in REF:
        for lv in sorted(E[t].unique()):
            if lv != REF[t]: X[f"{t}_{lv}"] = (E[t] == lv).astype(float)
    else: X[t] = E[t].astype(float)
Xv = X.values; fi = E.food_insecure.values == 1; young = E.age_m.values < 36; w0 = E.w_mec.values
def irls(Xm, y, w):
    b = np.zeros(Xm.shape[1])
    for _ in range(40):
        p = expit(Xm @ b); g = Xm.T @ (w * (y - p)); H = (Xm * (w * p * (1 - p))[:, None]).T @ Xm
        s = np.linalg.solve(H, g); b += s
        if np.abs(s).max() < 1e-9: break
    return b
def curve(score, w, y, cap):
    u, inv = np.unique(-score, return_inverse=True)
    W = np.bincount(inv, w); WY = np.bincount(inv, w * y); prev = np.cumsum(W) - W
    take = np.clip((cap * W.sum() - prev) / W, 0, 1); return (take * WY).sum() / WY.sum()
GY = [-0.8, -0.4, 0.0, 0.4, 0.8]; GX = [0.0, 0.5, 0.83]
SCEN = list(itertools.product(GY, GY, GX))
def run(w):
    eta = Xv[mis] @ irls(Xv[obs], y_obs[obs], w[obs]); out = []
    for dy, do, dx in SCEN:
        d = np.where(young, dy, do) + dx * fi
        y = y_obs.copy(); y[mis] = expit(eta + d[mis])
        cf = curve(fi.astype(float), w, y, 0.25); ca = curve(young.astype(float), w, y, 0.25)
        out.append((ca - cf, cf - 0.25))
    return np.array(out)
est = run(w0)
design = pd.read_csv("data/design_psus.csv"); design = design[design.cycle.isin(E.cycle.unique())]
by_h = design.groupby("strata").psu.apply(list); rng = np.random.default_rng(909); R = []
for r in range(B):
    m = {}
    for h, ps in by_h.items():
        nh = len(ps)
        for p_ in ps: m[p_] = 0.0
        for p_ in rng.choice(ps, size=nh - 1, replace=True): m[p_] += nh / (nh - 1)
    R.append(run(w0 * E.psu.map(m).values))
R = np.array(R); lo = np.percentile(R, 2.5, axis=0); hi = np.percentile(R, 97.5, axis=0)
rows = [{"delta_12_35m": a, "delta_36_71m": b, "delta_FI_extra": x,
         "age_minus_fi_25": [round(100 * est[i, 0], 6), round(100 * lo[i, 0], 6), round(100 * hi[i, 0], 6)],
         "fi_minus_random_25": [round(100 * est[i, 1], 6), round(100 * lo[i, 1], 6), round(100 * hi[i, 1], 6)]} for i, (a, b, x) in enumerate(SCEN)]
summ = {}
for x in GX:
    rr = [r for r in rows if r["delta_FI_extra"] == x]
    summ[f"FI extra {x}"] = {"scenarios": len(rr),
        "age_minus_fi point <= 2": int(sum(r["age_minus_fi_25"][0] <= 2 for r in rr)), "age_minus_fi lower limit <= 0": int(sum(r["age_minus_fi_25"][1] <= 0 for r in rr)),
        "fi_minus_random point > 0": int(sum(r["fi_minus_random_25"][0] > 0 for r in rr)), "fi_minus_random lower limit > 0": int(sum(r["fi_minus_random_25"][1] > 0 for r in rr)),
        "age_minus_fi min point": float(min(r["age_minus_fi_25"][0] for r in rr)), "fi_minus_random max point": float(max(r["fi_minus_random_25"][0] for r in rr))}
json.dump({"replicates": B, "seed": 909, "grid": {"delta_12_35m": GY, "delta_36_71m": GY, "delta_FI_extra": GX}, "summary": summ, "rows": rows},
          open("results/mnar_joint.json", "w"), indent=1)
print(json.dumps(summ, indent=1))
