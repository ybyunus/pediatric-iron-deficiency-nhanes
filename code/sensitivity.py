"""Sensitivity, effect-modification and formal tests for the food insecurity (FI) association."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code")
from survey import svy_logit, or_table, tq
from scipy.stats import norm
from scipy.special import expit
ALL = pd.read_csv("data/nhanes_kids_1to5_all.csv")
ALL["period"] = np.where(ALL.cycle.isin(["2005-06", "2007-08", "2009-10"]), 1.0, 0.0)
# --- inverse-probability weights for phlebotomy nonresponse (cycles without a phlebotomy weight)
ALL["has_lab"] = (ALL.fer_h.notna() & ALL.LBXHGB.notna()).astype(float)
ALL["pir_m"] = ALL.pir_grp.astype(str).where(ALL.pir_grp.notna(), "missing")
E = ALL[ALL.w_mec > 0].copy()
X = pd.get_dummies(E[["age_grp", "male", "reth4", "pir_m", "cycle"]].astype(str), drop_first=True, dtype=float); X.insert(0, "c", 1.0)
b, _ = svy_logit(X.values, E.has_lab.values, E.w_mec.values, E.strata.values, E.psu.values)
E["p_lab"] = expit(X.values @ b)
E["w_ipw"] = np.where(E.cycle == "2021-23", E.w, E.w_mec / E.p_lab)   # 2021-23: phlebotomy weight already adjusts
pl = E.loc[E.has_lab.eq(1) & E.cycle.ne("2021-23"), "p_lab"]; iw = E.loc[E.has_lab.eq(1) & E.cycle.ne("2021-23"), "w_ipw"]
print(f"IPW: P(lab) range {pl.min():.2f}-{pl.max():.2f}, median {pl.median():.2f}; Kish effective n {iw.sum()**2/(iw**2).sum():.0f} of {len(iw)}")
ALL = ALL.merge(E[["SEQN", "w_ipw"]], on="SEQN", how="left")
A = ALL[ALL.has_lab.eq(1) & (ALL.w > 0)].copy()
# --- BRINDA-style CRP adjustment of ferritin (keeps children with inflammation)
c = A[A.crp > 0]
ref = np.quantile(c.crp, 0.10)
Xc = np.column_stack([np.ones(len(c)), np.log(c.crp)])
W = c.w.values; beta = np.linalg.solve((Xc * W[:, None]).T @ Xc, (Xc * W[:, None]).T @ np.log(c.fer_h.values))
adj = np.where(A.crp > ref, np.log(A.fer_h) - beta[1] * (np.log(A.crp.clip(lower=1e-3)) - np.log(ref)), np.log(A.fer_h))
A["ID_brinda"] = np.where(A.fer_h.isna() | A.crp.isna(), np.nan, (np.exp(adj) < A.fer_cut).astype(float))
print(f"BRINDA: CRP ref {ref:.2f} mg/L, slope {beta[1]:.3f}")
D = A[~(A.crp > 5).fillna(False)].copy()                       # main analytic sample
for d in (A, D):
    d["fi_any"] = np.where(d.fs_cat.isna(), np.nan, d.fs_cat.isin([2, 3, 4]).astype(float))
    d["fi_vlow"] = np.where(d.fs_cat.isna(), np.nan, (d.fs_cat == 4).astype(float))
    d["ID15"] = np.where(d.fer_h.isna(), np.nan, (d.fer_h < 15).astype(float))
    d["ID20"] = np.where(d.fer_h.isna(), np.nan, (d.fer_h <= 20).astype(float))
    d["pir_m"] = d.pir_grp.astype(str).where(d.pir_grp.notna(), "missing")
REF = ["age_grp_3-5y", "reth4_NH White", "pir_grp_>=3.50", "pir_m_>=3.50", "cycle_2017-20"]
def fit(df, outcome, extra, base=None, weight="w"):
    base = base or ["age_grp", "male", "reth4", "pir_grp", "cycle", "insured", "wic"]
    terms = base + extra
    cc = df.dropna(subset=terms + [outcome, weight]).copy()
    for t in ["age_grp", "reth4", "pir_grp", "pir_m", "cycle"]:
        if t in cc: cc[t] = cc[t].astype(str)
    X = pd.get_dummies(cc[terms], dtype=float).drop(columns=[r for r in REF], errors="ignore")
    X = X.loc[:, X.std() > 0]
    for t in ["age_grp", "reth4", "pir_grp", "pir_m", "cycle"]:      # drop a level if no reference level was removed
        cols = [c for c in X if c.startswith(t + "_")]
        if cols and np.allclose(X[cols].sum(axis=1), 1): X = X.drop(columns=cols[0])
    X.insert(0, "Intercept", 1.0)
    b, V = svy_logit(X.values, cc[outcome].values, cc[weight].values, cc.strata.values, cc.psu.values)
    return or_table(list(X.columns), b, V).set_index("term"), len(cc), int(cc[outcome].sum()), b, V, list(X.columns)
def row(label, df, outcome, extra, **kw):
    t, n, k, *_ = fit(df, outcome, extra, **kw)
    r = {"analysis": label, "n": n, "cases": k}
    for e in extra:
        if e in t.index: r[e] = f"{t.loc[e,'OR']:.2f} ({t.loc[e,'lo95']:.2f}-{t.loc[e,'hi95']:.2f})"
    return r
P = ["age_grp", "male", "reth4", "pir_grp", "period", "insured", "wic"]
rows = [
 row("Main (Model C): WHO ferritin cutoffs, harmonized", D, "ID", ["food_insecure"]),
 row("Ferritin <12 ug/L at all ages", D, "ID12", ["food_insecure"]),
 row("Ferritin <15 ug/L at all ages", D, "ID15", ["food_insecure"]),
 row("Ferritin <=20 ug/L (AAP 2026)", D, "ID20", ["food_insecure"]),
 row("Total body iron <0 mg/kg", D, "ID_tbi", ["food_insecure"]),
 row("Unharmonized ferritin", D, "ID_raw", ["food_insecure"]),
 row("BRINDA CRP-adjusted ferritin, all children", A, "ID_brinda", ["food_insecure"]),
 row("Keep children with CRP >5 (unadjusted ferritin)", A, "ID", ["food_insecure"]),
 row("Only children with measured CRP", D[D.crp_measured == 1], "ID", ["food_insecure"]),
 row("Nonresponse-adjusted weights", D, "ID", ["food_insecure"], weight="w_ipw"),
 row("Missing income as a category", D, "ID", ["food_insecure"], base=["age_grp", "male", "reth4", "pir_m", "cycle", "insured", "wic"]),
 row("FI including marginal security", D, "ID", ["fi_any"]),
 row("Very low food security only", D, "ID", ["fi_vlow"]),
 row("Adult food security scale, 2005-2020", D[D.cycle != "2021-23"], "ID", ["fi_adult"]),
 row("Adult food security scale, all six cycles", D, "ID", ["fi_adult"]),
 row("Excluding supplement users or anemia treatment", D[(D.supp_any != 1) & (D.anemia_tx != 1)], "ID", ["food_insecure"]),
 row("Ages 12-35 months", D[D.age_m < 36], "ID", ["food_insecure"], base=P),
 row("Income below 185% of poverty", D[D.pir < 1.85].assign(poor=lambda x: (x.pir < 1).astype(float)), "ID", ["food_insecure"], base=["age_grp", "male", "reth4", "poor", "period", "insured", "wic"]),
 row("Outcome: anemia (WHO 2024)", D, "anemia", ["food_insecure"], base=P),
 row("Outcome: iron deficiency anemia", D, "IDA", ["food_insecure"], base=P),
]
T = pd.DataFrame(rows); print(T.to_string(index=False)); T.to_csv("results/sensitivity_FI.csv", index=False)
# --- effect modification (survey Wald test of interaction terms)
print("\nEffect modification of FI -> ID:")
em = []
for mod, mk in [("age 12-35 mo", lambda d: (d.age_m < 36).astype(float)), ("income <100% poverty", lambda d: (d.pir < 1).astype(float)),
                ("Hispanic", lambda d: (d.reth4 == "Hispanic").astype(float)), ("WIC", lambda d: d.wic),
                ("period 2005-10", lambda d: d.period), ("uninsured", lambda d: 1 - d.insured)]:
    d = D.copy(); d["m"] = mk(d); d["fi_x_m"] = d.food_insecure * d.m
    drop = {"age 12-35 mo": "age_grp", "income <100% poverty": "pir_grp", "Hispanic": "reth4", "WIC": "wic", "period 2005-10": "period", "uninsured": "insured"}[mod]
    bse = [x for x in P if x != drop]
    t, n, k, b, V, names = fit(d, "ID", ["food_insecure", "m", "fi_x_m"], base=bse)
    i, j = names.index("food_insecure"), names.index("fi_x_m")
    p_int = t.loc["fi_x_m", "p"]
    g = np.array([0.0] * len(b)); g[i] = 1; g[j] = 1
    or_in = np.exp(g @ b); se = np.sqrt(g @ V @ g)
    em.append({"modifier": mod, "OR_FI_without": f"{t.loc['food_insecure','OR']:.2f} ({t.loc['food_insecure','lo95']:.2f}-{t.loc['food_insecure','hi95']:.2f})",
               "OR_FI_with": f"{or_in:.2f} ({np.exp(np.log(or_in)-tq()*se):.2f}-{np.exp(np.log(or_in)+tq()*se):.2f})", "p_interaction": round(p_int, 3)})
EM = pd.DataFrame(em); print(EM.to_string(index=False)); EM.to_csv("results/effect_modification.csv", index=False)
