"""Revision 10 (response to the December 2026 limitations review). Plan: docs/ANALYSIS_PLAN_REVISION9.md, Amendment 4,
written before these analyses were run. R1 joint missingness; R2 inflammation-sensitivity targeting; R4 assay uncertainty
propagated into targeting (paired with bootstrap replicates); R5 ferritin-threshold sensitivity; R6 two prespecified comparators.
Exam weights; Rao-Wu replicates (seed 42 for R2/R5/R6, matching the published screening intervals; seed 4004 paired with R4 draws)."""
import sys, json, numpy as np, pandas as pd
B = int(sys.argv[1]) if len(sys.argv) > 1 else 500
C = ["food_insecure", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"]
ALL = pd.read_csv("data/nhanes_kids_1to5_all.csv")
E = ALL[(ALL.w_mec > 0) & (ALL.cycle != "2021-23")].copy()
E["blood"] = E.LBXFER.notna() & E.LBXHGB.notna()
OUT = {}
# ---------------- R1 joint missingness
cc = E.dropna(subset=C)
def wpct(m, w): return round(100 * float(np.average(m, weights=w)), 1)
r1 = {"examined_2005_2020": len(E), "blood_missing_n": int((~E.blood).sum()), "blood_missing_pct_weighted": wpct(~E.blood, E.w_mec)}
tab = {}
for a in ["1y", "2y", "3-5y"]:
    for f, lab in [(0, "food secure"), (1, "food insecure")]:
        s = E[(E.age_grp == a) & (E.food_insecure == f)]
        tab[f"{a} {lab}"] = {"n": len(s), "blood_missing_pct_weighted": wpct(~s.blood, s.w_mec)}
r1["blood_missing_by_age_and_food_security"] = tab
Bd = E[E.blood]
r1["among_blood_respondents"] = {"n": len(Bd), "crp_missing_n": int(Bd.crp.isna().sum()), "crp_gt5_n": int((Bd.crp > 5).sum()), "crp_le5_n": int((Bd.crp <= 5).sum())}
r1["crp_missing_pct_by_age"] = {a: wpct(Bd[Bd.age_grp == a].crp.isna(), Bd[Bd.age_grp == a].w_mec) for a in ["1y", "2y", "3-5y"]}
r1["crp_missing_pct_by_cycle"] = {c: wpct(Bd[Bd.cycle == c].crp.isna(), Bd[Bd.cycle == c].w_mec) for c in sorted(Bd.cycle.unique())}
r1["crp_missing_pct_by_food_security"] = {lab: wpct(Bd[Bd.food_insecure == f].crp.isna(), Bd[Bd.food_insecure == f].w_mec) for f, lab in [(0, "food secure"), (1, "food insecure")]}
OUT["R1_joint_missingness"] = r1

# ---------------- shared machinery
def curve(score, w, y, caps):
    u, inv = np.unique(-score, return_inverse=True)
    W = np.bincount(inv, w); WY = np.bincount(inv, w * y); prev = np.cumsum(W) - W
    take = np.clip((np.asarray(caps)[:, None] * W.sum() - prev) / W, 0, 1)
    return (take * WY).sum(1) / WY.sum()
CAPS = [0.25, 0.35]
design = pd.read_csv("data/design_psus.csv"); design = design[design.cycle.isin(E.cycle.unique())]
by_h = design.groupby("strata").psu.apply(list)
def multipliers(rng):
    m = {}
    for h, ps in by_h.items():
        nh = len(ps)
        for p_ in ps: m[p_] = 0.0
        for p_ in rng.choice(ps, size=nh - 1, replace=True): m[p_] += nh / (nh - 1)
    return m
rng42 = np.random.default_rng(42); MULT = [multipliers(rng42) for _ in range(B)]
def contrasts(d, y, w, extra=None):
    tod = (d.age_m < 36).values.astype(float); fi = d.food_insecure.values.astype(float)
    ca = curve(tod, w, y, CAPS); cf = curve(fi, w, y, CAPS)
    o = {"age_minus_fi_25": ca[0] - cf[0], "age_minus_fi_35": ca[1] - cf[1], "fi_minus_random_25": cf[0] - 0.25, "fi_minus_random_35": cf[1] - 0.35}
    if extra:
        for k, sc in extra.items():
            cx = curve(sc, w, y, CAPS); o[f"{k}_25"] = cx[0]; o[f"{k}_35"] = cx[1]
            o[f"{k}_minus_age_25"] = cx[0] - ca[0]; o[f"{k}_minus_age_35"] = cx[1] - ca[1]
            o[f"{k}_minus_fi_25"] = cx[0] - cf[0]
    return o
def boot(d, ycol, extra_fn=None):
    y = d[ycol].values.astype(float); w = d.w_mec.values
    ex = extra_fn(d) if extra_fn else None
    est = contrasts(d, y, w, ex); reps = [contrasts(d, y, w * d.psu.map(m).values, ex) for m in MULT]
    return {k: [round(100 * est[k], 6), round(100 * float(np.percentile([r[k] for r in reps], 2.5)), 6), round(100 * float(np.percentile([r[k] for r in reps], 97.5)), 6)] for k in est}

# ---------------- R2 inflammation sensitivity
base = E[E.blood].dropna(subset=C).copy()
A_all = ALL[(ALL.LBXFER.notna()) & (ALL.LBXHGB.notna()) & (ALL.w > 0)].copy()                  # as in sensitivity.py
c = A_all[A_all.crp > 0]; ref = np.quantile(c.crp, 0.10)
Xc = np.column_stack([np.ones(len(c)), np.log(c.crp)]); W = c.w.values
beta = np.linalg.solve((Xc * W[:, None]).T @ Xc, (Xc * W[:, None]).T @ np.log(c.fer_h.values))
adj = np.where(base.crp > ref, np.exp(np.log(base.fer_h) - beta[1] * (np.log(base.crp.clip(lower=1e-3)) - np.log(ref))), base.fer_h)
base["ID_brinda_incl"] = (adj < base.fer_cut).astype(float)                                       # unadjusted where CRP missing
primary = base[~(base.crp > 5)]
assert len(primary) == 3302
OUT["R2_inflammation_targeting"] = {
    "brinda": {"crp_reference_mg_L": round(float(ref), 3), "slope": round(float(beta[1]), 4)},
    "primary (reproduces Table 5)": {"n": len(primary), **boot(primary, "ID")},
    "(a) measured CRP only, CRP <=5": {"n": int(primary.crp.notna().sum()), **boot(primary[primary.crp.notna()], "ID")},
    "(b) inflammation-inclusive, BRINDA-adjusted": {"n": len(base), "cases": int(base.ID_brinda_incl.sum()), **boot(base, "ID_brinda_incl")},
    "(c) inflammation-inclusive, measured CRP only": {"n": int(base.crp.notna().sum()), **boot(base[base.crp.notna()], "ID_brinda_incl")}}

# ---------------- R4 assay uncertainty propagated into targeting (same distributions as extended.py)
D = primary.copy(); old = D.cycle.isin(["2005-06", "2007-08", "2009-10"]).values
s1, s2 = (1.088 - 1.070) / 3.92, (0.4554 + 0.0069) / 3.92
r_, n_b = 0.986, 773; se_b = 0.989 * np.sqrt((1 - r_**2) / (n_b - 2)) / r_
lh = np.log10(D.loc[D.cycle.isin(["2005-06", "2007-08"]), "LBXFER"]); mx, sdx = lh.mean(), lh.std()
se_mean = sdx * np.sqrt(1 - r_**2) / np.sqrt(n_b)
is_int = old & (D.LBXFER.values % 1 == 0); hit = D.cycle.isin(["2005-06", "2007-08"]).values
rngA = np.random.default_rng(4004); K = 1000; draws_meas, draws_total = [], []
w0 = D.w_mec.values; cut = D.fer_cut.values
for k in range(K):
    bL = rngA.normal(0.989, se_b); aL = rngA.normal(0.989 * mx + 0.049, se_mean) - bL * mx
    bE, aE = rngA.normal(1.079, s1), rngA.normal(0.2243, s2)
    raw = D.LBXFER.values.copy(); raw = np.where(is_int, np.clip(raw + rngA.uniform(-0.5, 0.5, len(raw)), 0.25, None), raw)
    e170 = np.where(hit, 10 ** (bL * np.log10(raw) + aL), raw)
    fh = np.where(old, aE + bE * e170, D.fer_h.values); y = (fh < cut).astype(float)
    draws_meas.append(contrasts(D, y, w0))
    draws_total.append(contrasts(D, y, w0 * D.psu.map(multipliers(rngA)).values))
det = contrasts(D, D.ID.values.astype(float), w0)
q = lambda L, k: [round(100 * float(np.median([d[k] for d in L])), 6), round(100 * float(np.percentile([d[k] for d in L], 2.5)), 6), round(100 * float(np.percentile([d[k] for d in L], 97.5)), 6)]
OUT["R4_assay_uncertainty_targeting"] = {"draws": K, "seed": 4004,
    "deterministic": {k: round(100 * v, 6) for k, v in det.items()},
    "measurement_only (median, 2.5, 97.5)": {k: q(draws_meas, k) for k in det},
    "measurement_plus_sampling (median, 2.5, 97.5)": {k: q(draws_total, k) for k in det}}

# ---------------- R5 threshold sensitivity
thr = {}
D2 = primary.copy()
for c_ in range(10, 21):
    D2[f"ID_lt{c_}"] = (D2.fer_h < c_).astype(float)
    thr[f"ferritin <{c_}"] = {"cases": int(D2[f"ID_lt{c_}"].sum()), **{k: v for k, v in boot(D2, f"ID_lt{c_}").items() if k.endswith("_25")}}
D2["ID_le20"] = (D2.fer_h <= 20).astype(float)
thr["ferritin <=20 (AAP)"] = {"cases": int(D2.ID_le20.sum()), **{k: v for k, v in boot(D2, "ID_le20").items() if k.endswith("_25")}}
thr["WHO age-specific (primary)"] = {"cases": int(D2.ID.sum()), **{k: v for k, v in boot(D2, "ID").items() if k.endswith("_25")}}
OUT["R5_threshold_sensitivity"] = thr

# ---------------- R6 prespecified comparators (primary sample)
def extra(d):
    tod = (d.age_m < 36).values.astype(float)
    return {"age_then_poverty": 2 * tod + (d.pir < 1).fillna(False).values.astype(float),
            "finer_age": 2 * (d.age_m < 24).values.astype(float) + ((d.age_m >= 24) & (d.age_m < 36)).values.astype(float)}
D3 = primary.copy(); D3["ID20"] = (D3.fer_h <= 20).astype(float)
r6 = {"WHO": boot(D3, "ID", extra), "AAP": boot(D3, "ID20", extra)}
tb = D3[D3.ID_tbi.notna()]; r6["TBI"] = boot(tb, "ID_tbi", extra)
OUT["R6_comparators_primary"] = r6
json.dump(OUT, open("results/revision10.json", "w"), indent=1)
print(json.dumps({k: OUT[k] for k in ["R1_joint_missingness"]}, indent=1))
for k, v in OUT["R2_inflammation_targeting"].items():
    if isinstance(v, dict) and "age_minus_fi_25" in v: print(k, v["n"], "age-FI25", v["age_minus_fi_25"], "FI-rand25", v["fi_minus_random_25"])
print("R4", json.dumps(OUT["R4_assay_uncertainty_targeting"]["measurement_plus_sampling (median, 2.5, 97.5)"]), OUT["R4_assay_uncertainty_targeting"]["deterministic"])
for k, v in thr.items(): print(k, v["cases"], v["age_minus_fi_25"], v["fi_minus_random_25"])
for t, v in r6.items(): print(t, {k: v[k] for k in ["age_then_poverty_minus_age_25", "finer_age_minus_age_25", "finer_age_minus_age_35", "age_then_poverty_25", "finer_age_25"]})
