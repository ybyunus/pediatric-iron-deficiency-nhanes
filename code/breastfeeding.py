import sys, numpy as np, pandas as pd
sys.path.insert(0, "code"); from survey import svy_logit, or_table, svy_mean, tq
RAW = "raw"; CYC = {"2005-06": "_D", "2007-08": "_E", "2009-10": "_F", "2015-16": "_I", "2017-20": "P_", "2021-23": "_L"}
parts = []
for cyc, s in CYC.items():
    d = pd.read_sas(f"{RAW}/{(s+'DBQ') if s=='P_' else ('DBQ'+s)}.xpt", format="xport")
    parts.append(d[["SEQN", "DBQ010", "DBD030"]])
B = pd.concat(parts)
A = pd.read_csv("data/nhanes_analytic.csv").merge(B, on="SEQN", how="left")
# DBQ010 ever breastfed (1 yes, 2 no). DBD030 = age completely stopped breastfeeding (days). Per the NCHS codebooks:
# 0 = still breastfeeding; 666666 = stopped after 1,095 days (3 years; 2015-16 onward); 777777/999999 = refused/don't know.
# Corrected 16 Dec 2026: earlier versions treated 0 as zero days and 666666 as still breastfeeding.
bf_days = A.DBD030.where(~A.DBD030.isin([777777, 999999]))
still = (A.DBQ010 == 1) & (A.DBD030.abs() < 1e-6)
over3y = A.DBD030 == 666666
A["bf_months"] = np.where(A.DBQ010 == 2, 0, np.where(still, A.age_m, np.where(over3y, np.minimum(A.age_m, 1096 / 30.4), bf_days / 30.4)))
A.loc[A.DBQ010.isna() | A.DBQ010.isin([7, 9]), "bf_months"] = np.nan
A["bf_ge12"] = np.where(A.bf_months.isna(), np.nan, (A.bf_months >= 12).astype(float))
A["bf_cat"] = pd.cut(A.bf_months, [-0.1, 0.01, 6, 12, 100], labels=["never", "<6m", "6-11m", ">=12m"]).astype(str)
A.loc[A.bf_months.isna(), "bf_cat"] = np.nan
print("missing bf:", round(A.bf_months.isna().mean(), 3), "| DBD030 codes sample:", A.DBD030.value_counts().head(4).to_dict())
for fi in (0, 1):
    s = A[A.food_insecure == fi]
    print("FI", fi, "bf>=12m:", round(svy_mean(s.bf_ge12, s.w, s.strata, s.psu)[0], 3), " mean bf months:", round(svy_mean(s.bf_months, s.w, s.strata, s.psu)[0], 2))
for c in ["never", "<6m", "6-11m", ">=12m"]:
    s = A[A.bf_cat == c]; p, se, n = svy_mean(s.ID, s.w, s.strata, s.psu); print("ID by bf", c, n, round(p, 3), round(p-tq()*se, 3), round(p+tq()*se, 3))
for t in ["age_grp", "reth4", "pir_grp", "cycle"]: A[t] = A[t].astype(str)
base = ["age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured", "food_insecure"]
def fit(terms):
    cc = A.dropna(subset=terms + ["ID"])
    X = pd.get_dummies(cc[terms], dtype=float).drop(columns=["age_grp_3-5y", "reth4_NH White", "pir_grp_>=3.50", "cycle_2017-20", "bf_cat_never"], errors="ignore")
    X.insert(0, "c", 1.0); b, V = svy_logit(X.values, cc.ID.values, cc.w.values, cc.strata.values, cc.psu.values)
    return or_table(list(X.columns), b, V).set_index("term"), len(cc)
for terms in [base, base + ["bf_cat"]]:
    t, n = fit(terms); print("\nn=", n); print(t.loc[[i for i in t.index if i.startswith(("food", "bf", "wic", "pir"))], ["OR", "lo95", "hi95", "p"]].round(3))
A.to_csv("data/nhanes_analytic_bf.csv", index=False)
