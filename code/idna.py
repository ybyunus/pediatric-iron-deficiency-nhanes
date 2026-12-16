"""Revision 9 (logit-scale t intervals): iron deficiency without anemia (brief context; the low sensitivity of hemoglobin for ID is established,
e.g. White 2005, Gupta 2016). All six cycles, n = 3,851; WHO 2024 anemia cutoffs; three ID definitions.
Design-based (Taylor) 95% CIs with domain estimation over the full design; each measure's denominator is stated."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code")
from survey import svy_mean, tq
D = pd.read_csv("data/nhanes_analytic.csv")
assert len(D) == 3851, len(D)
D["ID20"] = (D.fer_h <= 20).astype(float)
DEF = {"WHO ferritin cutoffs": "ID", "Ferritin <=20 ug/L (AAP)": "ID20", "Total body iron <0 mg/kg": "ID_tbi"}
AGE = {"All 12-71 months": None, "12-23 months": "1y", "24-35 months": "2y", "36-71 months": "3-5y"}
def est(y, mask):
    yy = np.where(mask, y, np.nan); p, se, n = svy_mean(yy, D.w.values, D.strata.values, D.psu.values); q = tq()
    if p <= 0 or p >= 1: return [round(100 * p, 1), None, None, n]
    lg = np.log(p / (1 - p)); s = se / (p * (1 - p)); f = lambda x: 1 / (1 + np.exp(-x))     # logit-scale interval
    return [round(100 * p, 1), round(100 * f(lg - q * s), 1), round(100 * f(lg + q * s), 1), n]
rows = []
an = D.anemia.values.astype(float)
for dl, dc in DEF.items():
    idv = D[dc].values
    for al, ag in AGE.items():
        base = D[dc].notna().values & D.anemia.notna().values & ((D.age_grp == ag).values if ag else True)
        idb = np.nan_to_num(idv, nan=0.0) == 1
        rows.append({"definition": dl, "age": al,
            "IDNA prevalence (denominator: all children)": est(((idb) & (an == 0)).astype(float), base),
            "ID prevalence": est(idb.astype(float), base),
            "ID without anemia, % of ID (1 - sensitivity)": est((an == 0).astype(float), base & idb),
            "Sensitivity of anemia for ID (denominator: ID)": est((an == 1).astype(float), base & idb),
            "Specificity (denominator: no ID)": est((an == 0).astype(float), base & ~idb),
            "PPV (denominator: anemic)": est(idb.astype(float), base & (an == 1)),
            "NPV (denominator: not anemic)": est((~idb).astype(float), base & (an == 0))})
for r in rows:
    if r["age"] == "All 12-71 months" or r["definition"] == "WHO ferritin cutoffs":
        print(r["definition"], r["age"], {k: v[:3] for k, v in r.items() if isinstance(v, list)})
json.dump({"n": len(D), "anemia": "WHO 2024 hemoglobin cutoffs (10.5/11.0/11.5 g/dL by age)", "format": "[estimate %, lower 95%, upper 95%, n in denominator]",
           "rows": rows}, open("results/idna.json", "w"), indent=1)
