import sys, numpy as np, pandas as pd
sys.path.insert(0, "code"); from survey import svy_logit, or_table, svy_mean, tq
A = pd.read_csv("data/nhanes_analytic.csv"); Dt = pd.read_csv("data/diet_day1.csv")
D = A.merge(Dt.drop(columns="cycle"), on="SEQN", how="inner")
YRS = {"2005-06": 2.0, "2007-08": 2.0, "2009-10": 2.0, "2015-16": 2.0, "2017-20": 3.2, "2021-23": 2.0}
D["w"] = D.WTDRD1 * D.cycle.map(YRS) / 13.2          # day-1 dietary weight, combined across cycles
D = D[D.w > 0]
D["milk_hi"] = (D.milk_g >= 500).astype(float)            # ~>2 cups/day
D["milk_100g"] = D.milk_g / 100; D["fe_mg"] = D.DR1TIRON; D["cereal_fe_any"] = (D.cereal_fe >= 1).astype(float)
D["meat_50g"] = D.meat_g / 50
base = ["age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"]
for t in ["age_grp", "reth4", "pir_grp", "cycle"]: D[t] = D[t].astype(str)
def fit(terms, df, label):
    cc = df.dropna(subset=terms + ["ID"])
    X = pd.get_dummies(cc[terms], dtype=float).drop(columns=["age_grp_3-5y", "reth4_NH White", "pir_grp_>=3.50", "cycle_2017-20"], errors="ignore")
    X.insert(0, "c", 1.0)
    b, V = svy_logit(X.values, cc.ID.values, cc.w.values, cc.strata.values, cc.psu.values)
    t = or_table(list(X.columns), b, V).set_index("term"); t["model"] = label; t["n"] = len(cc); return t
# 1. pathways by food security (weighted means, design SE)
rows = []
for v in ["fe_mg", "milk_g", "milk_hi", "cereal_fe", "cereal_fe_any", "formula_any", "meat_g", "DR1TKCAL", "DR1TCALC"]:
    for fi in (0, 1):
        s = D[D.food_insecure == fi]; p, se, n = svy_mean(s[v], s.w, s.strata, s.psu)
        rows.append(dict(var=v, food_insecure=fi, mean=p, lo=p - tq() * se, hi=p + tq() * se, n=n))
P = pd.DataFrame(rows); print(P.round(3).to_string(index=False)); P.to_csv("results/diet_by_FI.csv", index=False)
# by age 12-35 months only
print("\n12-35 months:")
S = D[D.age_grp != "3-5y"]
for v in ["fe_mg", "milk_g", "milk_hi", "cereal_fe", "formula_any"]:
    r = [svy_mean(S[S.food_insecure == fi][v], S[S.food_insecure == fi].w, S[S.food_insecure == fi].strata, S[S.food_insecure == fi].psu)[0] for fi in (0, 1)]
    print(v, [round(x, 3) for x in r])
# 2. mediation-style: does adding diet change the FI OR?
diet_terms = ["milk_100g", "fe_mg", "cereal_fe_any", "meat_50g"]
D = D.dropna(subset=base + ["food_insecure", "ID"] + diet_terms)          # identical sample for both models
m0 = fit(base + ["food_insecure"], D, "C (diet subsample)")
m1 = fit(base + ["food_insecure"] + diet_terms, D, "C + diet")
out = pd.concat([m0, m1]); out.to_csv("results/mediation_models.csv")
for m in (m0, m1): print("\n", m.model.iloc[0], "n=", m.n.iloc[0]); print(m.loc[[i for i in m.index if i not in ("c",) and not i.startswith(("cycle", "pir", "reth", "age"))], ["OR", "lo95", "hi95", "p"]].round(3))
