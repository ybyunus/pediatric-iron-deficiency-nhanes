"""Screening efficiency with blood-draw nonresponse weights (revision 5).
Nonresponse weights: survey-weighted logistic model for having ferritin and hemoglobin among all examined children
2005-2020 (age group, sex, race and Hispanic origin, income group with missing category, cycle, household food security
with missing category); weight = exam weight / predicted probability. In each of 500 Rao-Wu replicates the response model
is refitted with the replicate weights, so estimated-weight uncertainty is carried into the intervals. Targets: WHO
ferritin, ferritin <=20 ug/L (AAP 2026) and total body iron <0 mg/kg; capacities 25% and 35%. Exam-weighted results
are computed on the same replicates for comparison."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code")
from scipy.special import expit
from revision3_helpers import capture
D = pd.read_csv("data/nhanes_analytic.csv")
C = ["food_insecure", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"]
M = D.dropna(subset=C + ["ID"]).copy()                                   # 3,302 children, 2005-2020
M["ID20"] = (M.fer_h <= 20).astype(float); M["toddler"] = (M.age_m < 36).astype(float); M["poor"] = (M.pir < 1).astype(float)
ALL = pd.read_csv("data/nhanes_kids_1to5_all.csv")
E = ALL[(ALL.w_mec > 0) & (ALL.cycle != "2021-23")].copy().reset_index(drop=True)
E["has_lab"] = (E.LBXFER.notna() & E.LBXHGB.notna()).astype(float)
E["pir_m"] = E.pir_grp.astype(str).where(E.pir_grp.notna(), "missing")
E["fs_m"] = np.where(E.food_insecure.isna(), "missing", np.where(E.food_insecure == 1, "insecure", "secure"))
X = pd.get_dummies(E[["age_grp", "reth4", "pir_m", "cycle", "fs_m"]].astype(str), drop_first=True, dtype=float)
X["male"] = E.male.values; X.insert(0, "c", 1.0); X = X.values; yR = E.has_lab.values
def wlogit(w):
    b = np.zeros(X.shape[1])
    for _ in range(30):
        p = expit(X @ b); g = X.T @ (w * (yR - p)); H = (X * (w * p * (1 - p))[:, None]).T @ X
        step = np.linalg.solve(H, g); b += step
        if np.abs(step).max() < 1e-10: break
    return expit(X @ b)
pos = pd.Series(np.arange(len(E)), index=E.SEQN.values); idx = pos.loc[M.SEQN.values].values
RULES = {"Household food insecurity": lambda d: d.food_insecure.values, "Income below poverty": lambda d: d.poor.values,
         "Age 12-35 months": lambda d: d.toddler.values, "Age 12-35 months, then food insecurity": lambda d: 2 * d.toddler.values + d.food_insecure.values}
TARGETS = {"WHO ferritin cutoffs": "ID", "Ferritin <=20 ug/L (AAP)": "ID20", "Total body iron <0 mg/kg": "ID_tbi"}
CAPS = [0.25, 0.35]
def measure(w_exam, w_ipw):
    out = {}
    for wl, w in [("exam", w_exam), ("ipw", w_ipw)]:
        for tl, y in TARGETS.items():
            ok = M[y].notna().values; ww = w[ok]; yy = M[y].values[ok]; d = M[ok]
            for rl, f in RULES.items():
                sc = f(d)
                for c in CAPS: out[(wl, tl, rl, c)] = capture(sc, ww, yy, c)
    return out
p0 = wlogit(E.w_mec.values); est = measure(M.w.values, E.w_mec.values[idx] / p0[idx])
full = pd.read_csv("data/design_psus.csv"); full = full[full.cycle.isin(E.cycle.unique())]
by_h = full.groupby("strata").psu.apply(list); rng = np.random.default_rng(42); reps = []
for r in range(500):
    m = {}
    for h, ps in by_h.items():
        nh = len(ps)
        for p_ in ps: m[p_] = 0.0
        for p_ in rng.choice(ps, size=nh - 1, replace=True): m[p_] += nh / (nh - 1)
    muE = E.psu.map(m).values; wE = E.w_mec.values * muE
    pr = wlogit(wE)                                                   # response model refitted in the replicate
    reps.append(measure(wE[idx], wE[idx] / pr[idx]))
f = lambda v: f"{100*np.percentile(v,2.5):.1f}-{100*np.percentile(v,97.5):.1f}"
rows, cons = [], []
for tl in TARGETS:
    for rl in RULES:
        for c in CAPS:
            r = {"target": tl, "rule": rl, "capacity": f"{int(c*100)}%"}
            for wl in ["exam", "ipw"]:
                k = (wl, tl, rl, c); v = np.array([x[k] for x in reps]); r[wl] = f"{100*est[k]:.1f} ({f(v)})"
            k1, k0 = ("ipw", tl, rl, c), ("exam", tl, rl, c); v = np.array([x[k1] - x[k0] for x in reps])
            r["ipw_minus_exam"] = f"{100*(est[k1]-est[k0]):+.1f} ({100*np.percentile(v,2.5):+.1f} to {100*np.percentile(v,97.5):+.1f})"
            rows.append(r)
    for c in CAPS:
        for a, b in [("Household food insecurity", None), ("Age 12-35 months", "Household food insecurity"), ("Age 12-35 months, then food insecurity", "Age 12-35 months"),
                     ("Income below poverty", None)]:
            for wl in ["exam", "ipw"]:
                ka = (wl, tl, a, c); e = est[ka] - (c if b is None else est[(wl, tl, b, c)])
                v = np.array([x[ka] - (c if b is None else x[(wl, tl, b, c)]) for x in reps])
                cons.append({"target": tl, "capacity": f"{int(c*100)}%", "weights": wl, "contrast": f"{a} minus {'random selection' if b is None else b}",
                             "difference": f"{100*e:+.1f} ({100*np.percentile(v,2.5):+.1f} to {100*np.percentile(v,97.5):+.1f})",
                             "excludes_0": bool(np.percentile(v, 2.5) > 0 or np.percentile(v, 97.5) < 0)})
R = pd.DataFrame(rows); K = pd.DataFrame(cons)
print(R.to_string(index=False)); print(K.to_string(index=False))
json.dump({"n": len(M), "replicates": 500, "response_model": "age group, sex, race/Hispanic origin, income group (+missing), cycle, household food security (+missing); refitted in every replicate",
           "table": rows, "contrasts": cons}, open("results/screening_ipw.json", "w"), indent=1)
