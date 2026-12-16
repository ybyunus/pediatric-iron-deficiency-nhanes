import sys, numpy as np, pandas as pd
sys.path.insert(0, "code"); from survey import svy_logit, or_table, svy_mean, tq
CYC = {"2005-06": "_D", "2007-08": "_E", "2009-10": "_F", "2015-16": "_I"}
F = pd.concat([pd.read_sas(f"raw/FSQ{s}.xpt", format="xport")[["SEQN", "FSDCH"]] for s in CYC.values()])
A = pd.read_csv("data/nhanes_analytic_bf.csv").merge(F, on="SEQN", how="inner")
A = A[A.FSDCH.notna() & A.fs_cat.notna()]
# 3 groups: food secure household; adults-only food insecure (household FI but child secure); child food insecure
A["fs3"] = np.select([A.fs_cat.isin([1, 2]), A.FSDCH.isin([1, 2])], ["secure", "adult_only_FI"], "child_FI")
for g in ["secure", "adult_only_FI", "child_FI"]:
    s = A[A.fs3 == g]; p, se, n = svy_mean(s.ID, s.w, s.strata, s.psu); print(g, n, round(p, 3), round(p-tq()*se, 3), round(p+tq()*se, 3))
for t in ["age_grp", "reth4", "pir_grp", "cycle"]: A[t] = A[t].astype(str)
terms = ["age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured", "fs3"]
cc = A.dropna(subset=terms + ["ID"])
X = pd.get_dummies(cc[terms], dtype=float).drop(columns=["age_grp_3-5y", "reth4_NH White", "pir_grp_>=3.50", "cycle_2009-10", "fs3_secure"], errors="ignore"); X.insert(0, "c", 1.0)
b, V = svy_logit(X.values, cc.ID.values, cc.w.values, cc.strata.values, cc.psu.values)
t = or_table(list(X.columns), b, V).set_index("term"); print("n=", len(cc)); print(t.loc[["fs3_adult_only_FI", "fs3_child_FI"], ["OR", "lo95", "hi95", "p"]].round(3))
for o in ["anemia"]:          # IDA too sparse in this subsample (model does not converge)
    b2, V2 = svy_logit(X.values, cc[o].values, cc.w.values, cc.strata.values, cc.psu.values)
    print(o, or_table(list(X.columns), b2, V2).set_index("term").loc[["fs3_adult_only_FI", "fs3_child_FI"], ["OR", "lo95", "hi95"]].round(2).to_dict("index"))
