"""Revision 9: delta-adjusted pattern-mixture (MNAR) sensitivity analysis for blood-draw nonresponse.
Plan: docs/ANALYSIS_PLAN_REVISION9.md, section A (written before this script was run).
Children examined 2005-2020 with complete Model C covariates; observed children with CRP >5 mg/L excluded as in the
main analysis. Nonrespondents (no ferritin and/or hemoglobin) receive P(ID) = expit(eta_MAR + delta) from an imputation
model fitted to respondents; fractional outcomes give the infinite-imputation point estimate. Uncertainty: Rao-Wu
bootstrap (seed 909) with the imputation model refitted in every replicate."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code")
from scipy.special import expit
import survey
from survey import svy_logit, tq

B_REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 500
C = ["food_insecure", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"]
REF = {"age_grp": "3-5y", "reth4": "NH White", "pir_grp": ">=3.50", "cycle": "2017-20"}
A = pd.read_csv("data/nhanes_kids_1to5_all.csv")
E = A[(A.w_mec > 0) & (A.cycle != "2021-23")].dropna(subset=C).copy()
E["blood"] = E.LBXFER.notna() & E.LBXHGB.notna()
E = E[~(E.blood & (E.crp > 5))].reset_index(drop=True)               # same CRP exclusion as the main analysis
for c in ["age_grp", "reth4", "pir_grp", "cycle"]: E[c] = E[c].astype(str)
obs = E.blood.values; mis = ~obs
assert obs.sum() == 3302 and len(E) == 5728, (obs.sum(), len(E))
y_obs = E.ID.values.astype(float)
X = pd.DataFrame({"Intercept": 1.0}, index=E.index)
for t in C:
    if t in REF:
        for lv in sorted(E[t].unique()):
            if lv != REF[t]: X[f"{t}_{lv}"] = (E[t] == lv).astype(float)
    else: X[t] = E[t].astype(float)
names = list(X.columns); Xv = X.values; jFI = names.index("food_insecure")
fi = E.food_insecure.values == 1; young = E.age_m.values < 36
early = E.cycle.isin(["2005-06", "2007-08", "2009-10"]).values
w0 = E.w_mec.values

def irls(Xm, y, w, iters=40):
    b = np.zeros(Xm.shape[1])
    for _ in range(iters):
        p = expit(Xm @ b); g = Xm.T @ (w * (y - p)); H = (Xm * (w * p * (1 - p))[:, None]).T @ Xm
        s = np.linalg.solve(H, g); b += s
        if np.abs(s).max() < 1e-9: break
    return b

def capture_curve(score, w, y, caps):
    """Expected share of (fractional) cases found screening `caps` of the weighted population in rule order;
    ties filled proportionally (= random order within a score level)."""
    u, inv = np.unique(-score, return_inverse=True)
    W = np.bincount(inv, w); WY = np.bincount(inv, w * y); cw = np.cumsum(W); prev = cw - W
    caps = np.atleast_1d(caps)[:, None]
    take = np.clip((caps * W.sum() - prev) / W, 0, 1)
    return (take * WY).sum(1) / WY.sum()

S_FI = fi.astype(float); S_AGE = young.astype(float)

def estimands(w, eta_mis, delta_vec):
    y = y_obs.copy(); y[mis] = expit(eta_mis + delta_vec[mis])
    b = irls(Xv, y, w)
    c_fi = capture_curve(S_FI, w, y, 0.25)[0]; c_age = capture_curve(S_AGE, w, y, 0.25)[0]
    return {"OR": float(np.exp(b[jFI])), "fi_minus_random": float(c_fi - 0.25), "age_minus_fi": float(c_age - c_fi),
            "prev": float((w * y).sum() / w.sum()), "_b": b, "_y": y}

def imput(w):
    b = irls(Xv[obs], y_obs[obs], w[obs]); return Xv[mis] @ b, b

eta0, bimp = imput(w0)
GRID = np.round(np.arange(-2.0, 2.0001, 0.1), 2)
def dvec(kind, d, d2=0.0):
    v = np.zeros(len(E))
    if kind == "all": v[:] = d
    elif kind == "fi": v[fi] = d
    elif kind == "fs": v[~fi] = d
    elif kind == "early": v[early] = d
    elif kind == "late": v[~early] = d
    elif kind == "fs_fi": v[~fi] = d; v[fi] = d2
    return v
LINES = {"S1 all nonrespondents": "all", "S2 food-insecure nonrespondents only": "fi", "S3 food-secure nonrespondents only": "fs",
         "S6a 2005-2010 nonrespondents only": "early", "S6b 2015-2020 nonrespondents only": "late"}
OUT = {"n_total": len(E), "n_observed": int(obs.sum()), "n_nonrespondent": int(mis.sum()),
       "n_nonrespondent_FI": int((mis & fi).sum()), "n_nonrespondent_12_35m": int((mis & young).sum()),
       "nonresponse_pct_weighted": round(100 * w0[mis].sum() / w0.sum(), 1),
       "imputation_model": dict(zip(names, np.round(bimp, 4).tolist()))}
# measured-predictor benchmark: largest |log OR| among non-intercept covariates of the imputation model
bench = {k: abs(v) for k, v in zip(names, bimp) if k != "Intercept"}
OUT["benchmark_strongest_measured_predictor"] = {"term": max(bench, key=bench.get), "abs_logOR": round(max(bench.values()), 3)}
BIG = max(bench.values())
plaus = lambda d: "MAR (reference)" if abs(d) < 1e-9 else "modest" if abs(d) <= np.log(1.5) + 1e-9 else ("large" if abs(d) <= BIG + 1e-9 else "extreme")

# ---- point estimates on the 1-D lines
pts = {}
for lab, kind in LINES.items():
    pts[lab] = [{"delta": float(d), "OR_delta": round(float(np.exp(d)), 2), "plausibility": plaus(d),
                 **{k: v for k, v in estimands(w0, eta0, dvec(kind, d)).items() if not k.startswith("_")}} for d in GRID]
mar = estimands(w0, eta0, np.zeros(len(E)))
# Taylor CI for the MAR OR (ignores imputation-model uncertainty; bootstrap below includes it)
b, V = svy_logit(Xv, mar["_y"], w0, E.strata.values, E.psu.values); se = np.sqrt(V[jFI, jFI])
OUT["MAR"] = {"OR": round(mar["OR"], 3), "OR_naive_taylor_ci_NOT_REPORTED_ignores_imputation_uncertainty": [round(float(np.exp(b[jFI] - tq() * se)), 3), round(float(np.exp(b[jFI] + tq() * se)), 3)],
              "prevalence_pct": round(100 * mar["prev"], 2), "fi_minus_random_25": round(100 * mar["fi_minus_random"], 2),
              "age_minus_fi_25": round(100 * mar["age_minus_fi"], 2)}
print("MAR:", OUT["MAR"])

# ---- heatmaps (point estimates)
HG = np.round(np.arange(-2.0, 2.0001, 0.1), 2)
heat = {"S4 (delta_FS, delta_FI)": [], "S5 (delta_12-35m, delta_36-71m), delta_FI_extra=0": [],
        "S5 (delta_12-35m, delta_36-71m), delta_FI_extra=0.5": [], "S5 (delta_12-35m, delta_36-71m), delta_FI_extra=1.0": []}
for a in HG:
    for c in HG:
        r = estimands(w0, eta0, dvec("fs_fi", a, c))
        heat["S4 (delta_FS, delta_FI)"].append([float(a), float(c), r["OR"], r["fi_minus_random"], r["age_minus_fi"]])
        for ex in [0.0, 0.5, 1.0]:
            v = np.where(young, a, c) + ex * fi
            r = estimands(w0, eta0, v)
            heat[f"S5 (delta_12-35m, delta_36-71m), delta_FI_extra={ex if ex else 0}"].append([float(a), float(c), r["OR"], r["fi_minus_random"], r["age_minus_fi"]])
OUT["heatmaps_columns"] = ["delta_row", "delta_col", "OR", "fi_minus_random_25", "age_minus_fi_25"]
OUT["heatmaps"] = heat

# ---- tipping points along lines (linear interpolation on the 0.1 grid)
def tip(xs, ys, thr, direction):
    xs, ys = np.asarray(xs), np.asarray(ys); ok = (ys >= thr) if direction == "ge" else (ys <= thr) if direction == "le" else (ys > thr)
    if ok[GRID == 0][0]: return "already at MAR"
    hits = []
    for side in [1, -1]:
        idx = np.where(GRID * side > 0)[0][::side]
        prev = np.where(GRID == 0)[0][0]
        for i in idx:
            if ok[i]:
                x0, x1, y0, y1 = xs[prev], xs[i], ys[prev], ys[i]
                hits.append(round(float(x0 + (thr - y0) * (x1 - x0) / (y1 - y0)) if y1 != y0 else float(x1), 2)); break
            prev = i
    return hits if hits else "not reached in [-2, 2]"

TIPS = {}
for lab in LINES:
    p = pts[lab]; xs = [q["delta"] for q in p]
    TIPS[lab] = {"T1 OR >= 1": tip(xs, [q["OR"] for q in p], 1.0, "ge"),
                 "T2 FI capture exceeds random": tip(xs, [q["fi_minus_random"] for q in p], 0.0, "gt"),
                 "T3 FI capture exceeds age": tip(xs, [-q["age_minus_fi"] for q in p], 0.0, "gt"),
                 "T4 age advantage <= 2 points": tip(xs, [q["age_minus_fi"] for q in p], 0.02, "le")}
OUT["tipping_points_point_estimates"] = TIPS
print(json.dumps(TIPS, indent=1))

# ---- bootstrap along lines at 0.25 steps
BG = np.round(np.arange(-2.0, 2.0001, 0.25), 2)
full = pd.read_csv("data/design_psus.csv"); full = full[full.cycle.isin(E.cycle.unique())]
by_h = full.groupby("strata").psu.apply(list); rng = np.random.default_rng(909)
reps = {lab: {k: np.zeros((B_REPS, len(BG))) for k in ["OR", "fi_minus_random", "age_minus_fi"]} for lab in LINES}
for r in range(B_REPS):
    m = {}
    for h, ps in by_h.items():
        nh = len(ps)
        for p_ in ps: m[p_] = 0.0
        for p_ in rng.choice(ps, size=nh - 1, replace=True): m[p_] += nh / (nh - 1)
    wr = w0 * E.psu.map(m).values
    eta_r, _ = imput(wr)
    for lab, kind in LINES.items():
        for j, d in enumerate(BG):
            e = estimands(wr, eta_r, dvec(kind, d))
            for k in reps[lab]: reps[lab][k][r, j] = e[k]
boot = {}
for lab, kind in LINES.items():
    rows = []
    for j, d in enumerate(BG):
        e = estimands(w0, eta0, dvec(kind, d)); row = {"delta": float(d), "plausibility": plaus(d)}
        for k in ["OR", "fi_minus_random", "age_minus_fi"]:
            lo, hi = np.percentile(reps[lab][k][:, j], [2.5, 97.5]); row[k] = [round(e[k], 6), round(float(lo), 6), round(float(hi), 6)]
        rows.append(row)
    boot[lab] = rows
OUT["bootstrap_lines"] = boot; OUT["bootstrap_replicates"] = B_REPS; OUT["bootstrap_seed"] = 909
# interval-based tipping points (first grid delta, moving away from 0, at which the criterion holds)
def first(rows, f):
    res = []
    for side in [1, -1]:
        for row in sorted(rows, key=lambda q: side * q["delta"]):
            if side * row["delta"] < 0: continue
            if f(row): res.append(row["delta"]); break
    return res if res else "not reached"
OUT["tipping_points_intervals"] = {lab: {
    "OR upper bound >= 1": first(rows, lambda q: q["OR"][2] >= 1),
    "OR lower bound >= 1 (reversal confirmed)": first(rows, lambda q: q["OR"][1] >= 1),
    "FI minus random lower bound > 0": first(rows, lambda q: q["fi_minus_random"][1] > 0),
    "age minus FI lower bound <= 0": first(rows, lambda q: q["age_minus_fi"][1] <= 0),
    "age minus FI upper bound <= 0 (FI confirmed better)": first(rows, lambda q: q["age_minus_fi"][2] <= 0)} for lab, rows in boot.items()}
print(json.dumps(OUT["tipping_points_intervals"], indent=1))
json.dump(OUT, open("results/mnar.json", "w"), indent=1)
