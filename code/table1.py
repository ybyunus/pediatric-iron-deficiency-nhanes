"""Weighted sample characteristics by household food security (Table 1)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code"); from survey import svy_mean
D = pd.read_csv("data/nhanes_analytic.csv").merge(pd.read_csv("data/programs.csv"), on="SEQN", how="left")
D = D[D.food_insecure.notna()]
rows = []
def add(label, ind):
    r = {"characteristic": label}
    for fi, name in [(None, "all"), (0, "secure"), (1, "insecure")]:
        s = D if fi is None else D[D.food_insecure == fi]
        x = ind(s).astype(float); p, se, n = svy_mean(x, s.w, s.strata, s.psu)
        r[name] = f"{100*p:.1f}"
    rows.append(r)
for lv, lab in [("1y", "12-23 months"), ("2y", "24-35 months"), ("3-5y", "36-71 months")]: add(f"Age {lab}", lambda s, lv=lv: (s.age_grp == lv))
add("Male", lambda s: s.male == 1)
for lv in ["Hispanic", "NH White", "NH Black", "Other"]: add(lv, lambda s, lv=lv: s.reth4 == lv)
for lv, lab in [("<1.00", "below 100%"), ("1.00-1.84", "100-184%"), ("1.85-3.49", "185-349%"), (">=3.50", "350% or more")]:
    add(f"Income {lab} of poverty", lambda s, lv=lv: (s.pir_grp == lv).where(s.pir_grp.notna()))
add("WIC, past 12 months", lambda s: s.wic); add("SNAP, past 12 months (asked subsample)", lambda s: s.snap); add("Health insurance", lambda s: s.insured)
add("Iron deficiency (WHO ferritin cutoffs)", lambda s: s.ID); add("Anemia (WHO 2024 cutoffs)", lambda s: s.anemia); add("Iron deficiency anemia", lambda s: s.IDA)
T = pd.DataFrame(rows)
n = {"all": len(D), "secure": int((D.food_insecure == 0).sum()), "insecure": int((D.food_insecure == 1).sum())}
print(n); print(T.to_string(index=False)); T.to_csv("results/table1_characteristics.csv", index=False)
fi = svy_mean(D.food_insecure, D.w, D.strata, D.psu); print("weighted FI prevalence", round(fi[0], 4))
