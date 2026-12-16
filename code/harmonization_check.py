"""Verification of ferritin harmonization: instrument by cycle, decimal precision of released values, exact converted
values at boundaries (no intermediate rounding), threshold direction, and children whose classification depends on
integer rounding of pre-2011 values. Equations are the published NCHS ones (FERTIN_F; FERTIN_I) and are not altered."""
import json, numpy as np, pandas as pd
A = pd.read_csv("data/nhanes_analytic.csv")
H2E = lambda h: 10 ** (0.989 * np.log10(h) + 0.049)          # FERTIN_F: Hitachi 912 (2005-08) -> E170
E2P = lambda e: 0.2243 + 1.079 * e                           # FERTIN_I: E170 -> Cobas e601 (forward equation)
INSTR = {"2005-06": "Hitachi 912", "2007-08": "Hitachi 912", "2009-10": "Elecsys E170", "2015-16": "E170 (adjusted to e601 by NCHS) / e601",
         "2017-20": "Cobas e601", "2021-23": "Cobas e601"}
def conv(v, cyc):
    return E2P(H2E(v)) if cyc in ("2005-06", "2007-08") else (E2P(v) if cyc == "2009-10" else v)
out = {"instrument_by_cycle": INSTR, "equations": {"hitachi_to_e170": "E170 = 10^(0.989*log10(H) + 0.049)", "e170_to_e601": "e601 = 0.2243 + 1.079*E170"}}
prec = {}
for c, g in A.groupby("cycle"):
    v = g.LBXFER.dropna(); prec[c] = {"n": int(len(v)), "share_integer": round(float((np.abs(v - np.round(v)) < 1e-9).mean()), 3), "min": float(v.min())}
out["released_precision"] = prec
out["exact_boundary_values"] = {f"Hitachi {h}": round(float(E2P(H2E(h))), 6) for h in range(9, 15)}
out["exact_boundary_values"].update({f"E170 {e}": round(float(E2P(e)), 6) for e in range(9, 15)})
# recompute harmonized ferritin from raw LBXFER without any intermediate rounding and compare with the stored values
re = np.array([conv(v, c) for v, c in zip(A.LBXFER, A.cycle)])
out["max_abs_diff_recomputed_vs_stored"] = float(np.nanmax(np.abs(re - A.fer_h)))
out["threshold_rules"] = {"WHO": "ferritin < 12 (age < 60 months) or < 15 (age >= 60 months), strict", "AAP": "ferritin <= 20, inclusive",
                          "TBI": "total body iron < 0 mg/kg, strict", "anemia": "hemoglobin below the WHO 2024 cutoff, strict"}
# rounding sensitivity: true value anywhere in [v - 0.5, v + 0.5) for integer-reported cycles
early = A[A.cycle.isin(["2005-06", "2007-08", "2009-10"]) & A.LBXFER.notna()].copy()
lo = np.array([conv(max(v - 0.5, 1e-6), c) for v, c in zip(early.LBXFER, early.cycle)])
hi = np.array([conv(v + 0.5, c) for v, c in zip(early.LBXFER, early.cycle)])
early["sens"] = (lo < early.fer_cut) & (hi >= early.fer_cut)
early["within03"] = np.abs(early.fer_h - early.fer_cut) < 0.3
out["rounding_sensitive"] = {"n_children": int(early.sens.sum()), "of_which_classified_ID": int((early.sens & (early.ID == 1)).sum()),
    "by_reported_value": {f"{c} LBXFER={v:g}": int(n) for (c, v), n in early[early.sens].groupby(["cycle", "LBXFER"]).size().items()},
    "within_0.3_of_cutoff": int(early.within03.sum())}
ex = json.load(open("results/extended.json"))["harm_uncert"]
out["simulation_summary"] = {k: ex[k] for k in ["deterministic_prev_pct", "params_only", "rounding_only", "params_and_rounding"]}
out["note"] = "Simulation intervals are 2.5th-97.5th percentiles of assay-parameter and rounding draws; they are not sampling confidence intervals."
print(json.dumps(out, indent=1)); json.dump(out, open("results/harmonization_check.json", "w"), indent=1)
