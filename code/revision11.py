"""Revision 11 (Amendment 5): ferritin-only eligibility (hemoglobin not required).
Repeats prevalence, the Model C OR and case capture at 25%/35% in children with a ferritin result regardless of hemoglobin."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code")
from survey import svy_logit, or_table, svy_mean
B = int(sys.argv[1]) if len(sys.argv) > 1 else 500
A = pd.read_csv("data/nhanes_kids_1to5_all.csv")
for c in ["age_grp", "reth4", "pir_grp", "cycle"]: A[c] = A[c].astype(str)
REF = {"age_grp": "3-5y", "reth4": "NH White", "pir_grp": ">=3.50", "cycle": "2017-20"}
C = ["food_insecure", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"]
noinf = ~A.inflam.fillna(False).astype(bool)
prim = A[A.LBXFER.notna() & A.LBXHGB.notna() & (A.w > 0) & noinf]
fo = A[A.LBXFER.notna() & (A.w > 0) & noinf]
assert len(prim) == 3851
def X_of(df):
    X = pd.DataFrame({"Intercept": 1.0}, index=df.index)
    for t in C:
        if t in REF:
            for lv in sorted(df[t].unique()):
                if lv != REF[t]: X[f"{t}_{lv}"] = (df[t] == lv).astype(float)
        else: X[t] = df[t].astype(float)
    return X
OUT = {"n_primary": len(prim), "n_ferritin_only": len(fo), "added_children": len(fo) - len(prim),
       "added_children_with_ID": int(fo.loc[~fo.SEQN.isin(prim.SEQN), "ID"].fillna(0).sum())}
for lab, d in [("primary", prim), ("ferritin_only", fo)]:
    g = d[d.ID.notna()]
    p, se, n = svy_mean(g.ID, g.w, g.strata, g.psu)
    M = d[d.cycle != "2021-23"].dropna(subset=C + ["ID"])
    X = X_of(M); b, V = svy_logit(X.values, M.ID.values, M.w.values, M.strata.values, M.psu.values)
    t = or_table(list(X.columns), b, V).set_index("term")
    OUT[lab] = {"prevalence_pct": round(100 * p, 6), "n_prevalence": len(g), "cases": int(g.ID.sum()),
                "modelC_n": len(M), "modelC_cases": int(M.ID.sum()),
                "OR_food_insecure": [round(float(t.loc["food_insecure", k]), 3) for k in ["OR", "lo95", "hi95"]]}
# case capture (same machinery and weights as revision10)
def curve(score, w, y, caps):
    u, inv = np.unique(-score, return_inverse=True)
    W = np.bincount(inv, w); WY = np.bincount(inv, w * y); prev = np.cumsum(W) - W
    take = np.clip((np.asarray(caps)[:, None] * W.sum() - prev) / W, 0, 1)
    return (take * WY).sum(1) / WY.sum()
CAPS = [0.25, 0.35]
design = pd.read_csv("data/design_psus.csv")
rng = np.random.default_rng(42)
def mult(by_h):
    m = {}
    for h, ps in by_h.items():
        nh = len(ps)
        for p_ in ps: m[p_] = 0.0
        for p_ in rng.choice(ps, size=nh - 1, replace=True): m[p_] += nh / (nh - 1)
    return m
for lab, base in [("primary", A.LBXFER.notna() & A.LBXHGB.notna()), ("ferritin_only", A.LBXFER.notna())]:
    D = A[(A.w_mec > 0) & (A.cycle != "2021-23") & base & ~(A.crp > 5)].dropna(subset=C + ["ID"])
    dz = design[design.cycle.isin(D.cycle.unique())]; by_h = dz.groupby("strata").psu.apply(list)
    y = D.ID.values.astype(float); w = D.w_mec.values; tod = (D.age_m < 36).values.astype(float); fi = D.food_insecure.values.astype(float)
    def con(ww):
        ca = curve(tod, ww, y, CAPS); cf = curve(fi, ww, y, CAPS)
        return np.array([ca[0] - cf[0], ca[1] - cf[1], cf[0] - 0.25, cf[1] - 0.35])
    est = con(w); R = np.array([con(w * D.psu.map(mult(by_h)).values) for _ in range(B)])
    lo, hi = np.percentile(R, 2.5, 0), np.percentile(R, 97.5, 0)
    OUT[lab]["capture_n"] = len(D)
    for i, k in enumerate(["age_minus_fi_25", "age_minus_fi_35", "fi_minus_random_25", "fi_minus_random_35"]):
        OUT[lab][k] = [round(100 * est[i], 6), round(100 * lo[i], 6), round(100 * hi[i], 6)]
json.dump(OUT, open("results/revision11.json", "w"), indent=1)
print(json.dumps(OUT, indent=1))
