import sys, numpy as np, pandas as pd, json
sys.path.insert(0, "code")
from survey import svy_mean, svy_logit, or_table, tq
D = pd.read_csv("data/nhanes_analytic.csv")
OUT = "results"; import os; os.makedirs(OUT, exist_ok=True)
S, C, W = D.strata, D.psu, D.w
# ---- 1. prevalence overall and by subgroup
rows = []
def add(label, level, sub):
    for o in ["ID", "anemia", "IDA"]:
        p, se, n = svy_mean(sub[o], sub.w, sub.strata, sub.psu)
        rows.append(dict(group=label, level=level, outcome=o, n=n, prev=p, lo95=max(0, p-tq()*se), hi95=p+tq()*se))
add("All", "All", D)
for var in ["age_grp", "reth4", "pir_grp", "food_insecure", "wic", "insured", "cycle"]:
    for lv, sub in D.groupby(var): add(var, str(lv), sub)
prev = pd.DataFrame(rows); prev.to_csv(f"{OUT}/prevalence.csv", index=False)
print(prev[prev.outcome == "ID"].round(4).to_string(index=False))
print(prev[(prev.outcome != "ID") & (prev.group.isin(["All", "food_insecure", "age_grp"]))].round(4).to_string(index=False))
# ---- 2. adjusted models for iron deficiency
def design(df, terms):
    X = pd.get_dummies(df[terms], drop_first=False, dtype=float)
    ref = {"age_grp": "age_grp_3-5y", "reth4": "reth4_NH White", "pir_grp": "pir_grp_>=3.50", "cycle": "cycle_2017-20"}
    X = X.drop(columns=[v for k, v in ref.items() if k in terms and v in X], errors="ignore")
    X.insert(0, "Intercept", 1.0); return X
models = {
 "A_demographic": ["age_grp", "male", "reth4", "pir_grp", "cycle"],
 "B_plus_food_insecurity": ["age_grp", "male", "reth4", "pir_grp", "cycle", "food_insecure"],
 "C_plus_WIC_insurance": ["age_grp", "male", "reth4", "pir_grp", "cycle", "food_insecure", "wic", "insured"],
}
allres = {}
for outcome in ["ID"]:
    for name, terms in models.items():
        cc = D.dropna(subset=terms + [outcome]).copy()
        for t in ["age_grp", "reth4", "pir_grp", "cycle"]:
            if t in cc: cc[t] = cc[t].astype(str)
        X = design(cc, terms)
        b, V = svy_logit(X.values, cc[outcome].values, cc.w.values, cc.strata.values, cc.psu.values)
        t = or_table(list(X.columns), b, V); t["model"] = name; t["n"] = len(cc)
        allres[f"{outcome}_{name}"] = t
        print(f"\n== {outcome} {name} (n={len(cc)})"); print(t[t.term != "Intercept"].round(3).to_string(index=False))
pd.concat(allres.values()).to_csv(f"{OUT}/odds_ratios_ID.csv", index=False)
# unadjusted FI association, to compare with the literature
cc = D.dropna(subset=["food_insecure", "ID"])
X = np.column_stack([np.ones(len(cc)), cc.food_insecure])
b, V = svy_logit(X, cc.ID.values, cc.w.values, cc.strata.values, cc.psu.values)
print("\nUnadjusted FI->ID:", or_table(["Int", "FI"], b, V).iloc[1].to_dict())
