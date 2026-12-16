"""Does SNAP receipt explain or modify the FI association?"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code"); from survey import svy_logit, or_table, svy_mean
VAR = {"2005-06": ("FSQ_D", "FSQ170"), "2007-08": ("FSQ_E", "FSQ171"), "2009-10": ("FSQ_F", "FSQ171"),
       "2015-16": ("FSQ_I", "FSQ012"), "2017-20": ("P_FSQ", "FSQ012"), "2021-23": ("FSQ_L", "FSQ012")}
S = pd.concat([pd.read_sas(f"raw/{f}.xpt", format="xport")[["SEQN", v]].rename(columns={v: "snap_raw"}) for f, v in VAR.values()])
A = pd.read_csv("data/nhanes_analytic.csv").merge(S, on="SEQN", how="left")
A["snap"] = A.snap_raw.map({1: 1.0, 2: 0.0})
A["period"] = np.where(A.cycle.isin(["2005-06", "2007-08", "2009-10"]), 1.0, 0.0)
print("SNAP missing:", round(A.snap.isna().mean(), 3))
for fi in (0, 1):
    s = A[A.food_insecure == fi]; print("FI", fi, "SNAP %:", round(svy_mean(s.snap, s.w, s.strata, s.psu)[0], 3), "WIC %:", round(svy_mean(s.wic, s.w, s.strata, s.psu)[0], 3))
for t in ["age_grp", "reth4", "pir_grp", "cycle"]: A[t] = A[t].astype(str)
def fit(terms, df=A):
    cc = df.dropna(subset=terms + ["ID"])
    X = pd.get_dummies(cc[terms], dtype=float).drop(columns=["age_grp_3-5y", "reth4_NH White", "pir_grp_>=3.50", "cycle_2017-20", "grp_secure_noprog"], errors="ignore")
    X.insert(0, "c", 1.0); b, V = svy_logit(X.values, cc.ID.values, cc.w.values, cc.strata.values, cc.psu.values)
    return or_table(list(X.columns), b, V).set_index("term"), len(cc)
base = ["age_grp", "male", "reth4", "pir_grp", "cycle", "insured", "wic"]
t, n = fit(base + ["food_insecure"]); print("Model C same sample:", n, t.loc["food_insecure", ["OR", "lo95", "hi95"]].round(2).to_dict())
t, n = fit(base + ["food_insecure", "snap"]); print("+SNAP:", n, t.loc[["food_insecure", "snap", "wic"], ["OR", "lo95", "hi95"]].round(2).to_dict("index"))
# joint: FI x any food program (WIC or SNAP)
A["prog"] = ((A.wic == 1) | (A.snap == 1)).astype(float).where(A.wic.notna() & A.snap.notna())
A["grp"] = np.select([(A.food_insecure == 0) & (A.prog == 0), (A.food_insecure == 0) & (A.prog == 1), (A.food_insecure == 1) & (A.prog == 0), (A.food_insecure == 1) & (A.prog == 1)],
                     ["secure_noprog", "secure_prog", "FI_noprog", "FI_prog"], "na")
A.loc[A.grp == "na", "grp"] = np.nan
for g in ["secure_noprog", "secure_prog", "FI_noprog", "FI_prog"]:
    s = A[A.grp == g]; p, se, k = svy_mean(s.ID, s.w, s.strata, s.psu); print(g, k, round(p, 3))
t, n = fit(["age_grp", "male", "reth4", "pir_grp", "cycle", "insured", "grp"]); print("joint, n=", n); print(t.loc[[i for i in t.index if i.startswith("grp")], ["OR", "lo95", "hi95", "p"]].round(2))
A[["SEQN", "snap", "prog"]].to_csv("data/programs.csv", index=False)
