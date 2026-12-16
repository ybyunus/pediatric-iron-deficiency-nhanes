"""Empirical anchor for the MNAR sensitivity parameter delta, using partial blood respondents.
Plan: docs/ANALYSIS_PLAN_REVISION9.md, Amendment 3 (written before analysis).
Partial respondents had a complete blood count (hemoglobin, MCV, RDW) but no ferritin. An auxiliary model of
iron deficiency on Model C covariates plus hemoglobin, MCV and RDW, fitted to full respondents, is compared with the
covariate-only imputation model used in mnar.py; the difference (logit scale, weighted means) estimates delta for
partial respondents. Rao-Wu bootstrap, seed 2005. The auxiliary model is an imputation device, not a screening model."""
import sys, json, numpy as np, pandas as pd
from scipy.special import expit, logit
B = int(sys.argv[1]) if len(sys.argv) > 1 else 500
C = ["food_insecure", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"]
REF = {"age_grp": "3-5y", "reth4": "NH White", "pir_grp": ">=3.50", "cycle": "2017-20"}
A = pd.read_csv("data/nhanes_kids_1to5_all.csv")
cbc = pd.concat([pd.read_sas(f"raw/{f}")[["SEQN", "LBXMCVSI", "LBXRDW"]] for f in ["CBC_D.xpt", "CBC_E.xpt", "CBC_F.xpt", "CBC_I.xpt", "P_CBC.xpt"]])
E = A[(A.w_mec > 0) & (A.cycle != "2021-23")].dropna(subset=C).merge(cbc, on="SEQN", how="left")
E["blood"] = E.LBXFER.notna() & E.LBXHGB.notna()
E = E[~(E.blood & (E.crp > 5))].reset_index(drop=True)
assert len(E) == 5728
full = E.blood.values
part = (~E.blood & E.LBXHGB.notna() & E.LBXMCVSI.notna() & E.LBXRDW.notna()).values
for c in ["age_grp", "reth4", "pir_grp", "cycle"]: E[c] = E[c].astype(str)
X = pd.DataFrame({"Intercept": 1.0}, index=E.index)
for t in C:
    if t in REF:
        for lv in sorted(E[t].unique()):
            if lv != REF[t]: X[f"{t}_{lv}"] = (E[t] == lv).astype(float)
    else: X[t] = E[t].astype(float)
Xc = X.values
Xa = np.column_stack([Xc, E.LBXHGB.fillna(0).values, E.LBXMCVSI.fillna(0).values, E.LBXRDW.fillna(0).values])
y = E.ID.fillna(0).values.astype(float); fi = E.food_insecure.values == 1; w0 = E.w_mec.values
okA = full & E.LBXMCVSI.notna().values & E.LBXRDW.notna().values
def irls(Xm, yy, w):
    b = np.zeros(Xm.shape[1])
    for _ in range(60):
        p = expit(Xm @ b); g = Xm.T @ (w * (yy - p)); H = (Xm * (w * p * (1 - p))[:, None]).T @ Xm + 1e-8 * np.eye(Xm.shape[1])
        s = np.linalg.solve(H, g); b += s
        if np.abs(s).max() < 1e-9: break
    return b
def anchor(w):
    bc = irls(Xc[full], y[full], w[full]); ba = irls(Xa[okA], y[okA], w[okA])
    out = {}
    for lab, m in [("all partial respondents", part), ("food-insecure partial respondents", part & fi), ("food-secure partial respondents", part & ~fi)]:
        pc = np.average(expit(Xc[m] @ bc), weights=w[m]); pa = np.average(expit(Xa[m] @ ba), weights=w[m])
        out[lab] = (float(logit(pa) - logit(pc)), float(pc), float(pa))
    return out
est = anchor(w0)
full_d = pd.read_csv("data/design_psus.csv"); full_d = full_d[full_d.cycle.isin(E.cycle.unique())]
by_h = full_d.groupby("strata").psu.apply(list); rng = np.random.default_rng(2005); reps = []
for r in range(B):
    m = {}
    for h, ps in by_h.items():
        nh = len(ps)
        for p_ in ps: m[p_] = 0.0
        for p_ in rng.choice(ps, size=nh - 1, replace=True): m[p_] += nh / (nh - 1)
    reps.append(anchor(w0 * E.psu.map(m).values))
res = {"n_population": len(E), "n_full_respondents": int(full.sum()), "n_full_with_MCV_RDW": int(okA.sum()),
       "n_partial_respondents": int(part.sum()), "n_partial_FI": int((part & fi).sum()),
       "n_no_blood_count": int((~full & ~part).sum()), "replicates": B, "seed": 2005}
for lab in est:
    d = np.array([x[lab][0] for x in reps]); lo, hi = np.percentile(d, [2.5, 97.5])
    res[lab] = {"delta": round(est[lab][0], 6), "ci": [round(float(lo), 6), round(float(hi), 6)], "OR": round(float(np.exp(est[lab][0])), 2),
                "mean_p_covariates_only": round(est[lab][1], 4), "mean_p_with_cbc": round(est[lab][2], 4)}
dif = np.array([x["food-insecure partial respondents"][0] - x["food-secure partial respondents"][0] for x in reps])
res["difference FI minus FS"] = {"delta": round(est["food-insecure partial respondents"][0] - est["food-secure partial respondents"][0], 6),
                                 "ci": [round(float(np.percentile(dif, 2.5)), 6), round(float(np.percentile(dif, 97.5)), 6)]}
def wauc(sc, yy, w):
    o = np.argsort(sc); yy, w = yy[o], w[o]; pos = w * yy; neg = w * (1 - yy)
    return float((pos * (np.cumsum(neg) - neg)).sum() / (pos.sum() * neg.sum()))
_bc = irls(Xc[full], y[full], w0[full]); _ba = irls(Xa[okA], y[okA], w0[okA])
res["information_check_weighted_c_statistic"] = {"covariates_only": round(wauc(Xc[full] @ _bc, y[full], w0[full]), 3), "covariates_plus_blood_count": round(wauc(Xa[okA] @ _ba, y[okA], w0[okA]), 3)}
json.dump(res, open("results/nonresponse_anchor.json", "w"), indent=1)
print(json.dumps(res, indent=1))
