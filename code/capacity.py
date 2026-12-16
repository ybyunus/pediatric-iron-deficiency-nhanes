"""Revision 9: screening capacity curves (1-100%) and scenarios per 100,000 children aged 1-5 years.
Plan: docs/ANALYSIS_PLAN_REVISION9.md, sections B and C (written before this script was run).
Rules are ranked flags; ties are filled at random (proportional allocation), so a binary rule is linear once its
flagged group is exhausted. Pointwise percentile intervals and sup-t simultaneous bands (5-95%) come from 500 Rao-Wu
replicates (seed 42, the same replicates as revision3.py and screening_ipw.py); the nonresponse model is refitted in each replicate for the IPW results."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code")
from scipy.special import expit
B_REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 500
C = ["food_insecure", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"]
D = pd.read_csv("data/nhanes_analytic.csv")
M = D.dropna(subset=C + ["ID"]).copy().reset_index(drop=True)            # 3,302 children 2005-2020
M["ID20"] = (M.fer_h <= 20).astype(float); M["toddler"] = (M.age_m < 36).astype(float); M["poor"] = (M.pir < 1).astype(float)
dt = pd.read_csv("data/diet_day1.csv")[["SEQN", "milk_g", "WTDRD1"]]
M = M.merge(dt, on="SEQN", how="left")
YRS = {"2005-06": 2.0, "2007-08": 2.0, "2009-10": 2.0, "2015-16": 2.0, "2017-20": 3.2}
M["w_diet"] = M.WTDRD1 * M.cycle.map(YRS) / 13.2
M["milk_hi"] = (M.milk_g >= 500).astype(float).where(M.milk_g.notna())
ALL = pd.read_csv("data/nhanes_kids_1to5_all.csv")
E = ALL[(ALL.w_mec > 0) & (ALL.cycle != "2021-23")].copy().reset_index(drop=True)
E["has_lab"] = (E.LBXFER.notna() & E.LBXHGB.notna()).astype(float)
E["pir_m"] = E.pir_grp.astype(str).where(E.pir_grp.notna(), "missing")
E["fs_m"] = np.where(E.food_insecure.isna(), "missing", np.where(E.food_insecure == 1, "insecure", "secure"))
XR = pd.get_dummies(E[["age_grp", "reth4", "pir_m", "cycle", "fs_m"]].astype(str), drop_first=True, dtype=float)
XR["male"] = E.male.values; XR.insert(0, "c", 1.0); XR = XR.values; yR = E.has_lab.values
def resp_prob(w):
    b = np.zeros(XR.shape[1])
    for _ in range(30):
        p = expit(XR @ b); g = XR.T @ (w * (yR - p)); H = (XR * (w * p * (1 - p))[:, None]).T @ XR
        s = np.linalg.solve(H, g); b += s
        if np.abs(s).max() < 1e-10: break
    return expit(XR @ b)
idx = pd.Series(np.arange(len(E)), index=E.SEQN.values).loc[M.SEQN.values].values

def curve(score, w, y, caps):
    u, inv = np.unique(-score, return_inverse=True)
    W = np.bincount(inv, w); WY = np.bincount(inv, w * y); prev = np.cumsum(W) - W
    take = np.clip((np.asarray(caps)[:, None] * W.sum() - prev) / W, 0, 1)
    return (take * WY).sum(1) / WY.sum()

RULES = {"Random selection": lambda d: np.zeros(len(d)), "Household food insecurity": lambda d: d.food_insecure.values,
         "Income below poverty": lambda d: d.poor.values, "Age 12-35 months": lambda d: d.toddler.values,
         "Age 12-35 months, then food insecurity": lambda d: 2 * d.toddler.values + d.food_insecure.values}
MILK = {"Age 12-35 months": lambda d: d.toddler.values, "Age 12-35 months, then cow's milk >=500 g/day": lambda d: 2 * d.toddler.values + d.milk_hi.values}
TARGETS = {"WHO": "ID", "AAP": "ID20", "TBI": "ID_tbi"}
CAP_PT = np.round(np.arange(1, 101) / 100, 2); CAP_B = np.round(np.arange(5, 101, 5) / 100, 2)
SD = M[M.milk_g.notna() & (M.w_diet > 0)].copy()

def compute(w_exam, w_ipw, w_diet, caps):
    out = {}
    for wl, w in [("exam", w_exam), ("ipw", w_ipw)]:
        for tl, yc in TARGETS.items():
            ok = M[yc].notna().values; d = M[ok]; ww = w[ok]; yy = d[yc].values.astype(float)
            out[(wl, tl, "prev")] = (ww * yy).sum() / ww.sum()
            for rl, f in RULES.items(): out[(wl, tl, rl)] = curve(f(d), ww, yy, caps)
    sd_ok = SD.index.values
    for tl, yc in TARGETS.items():
        d = SD[SD[yc].notna()]; ww = w_diet[d.index.values]; yy = d[yc].values.astype(float)
        out[("diet", tl, "prev")] = (ww * yy).sum() / ww.sum()
        for rl, f in MILK.items(): out[("diet", tl, rl)] = curve(f(d), ww, yy, caps)
    return out

wE = M.w.values; p0 = resp_prob(E.w_mec.values); wI = E.w_mec.values[idx] / p0[idx]; wD = M.w_diet.fillna(0).values
EST_PT = compute(wE, wI, wD, CAP_PT); EST_B = compute(wE, wI, wD, CAP_B)
full = pd.read_csv("data/design_psus.csv"); full = full[full.cycle.isin(E.cycle.unique())]
by_h = full.groupby("strata").psu.apply(list); rng = np.random.default_rng(42); REPS = []
for r in range(B_REPS):
    m = {}
    for h, ps in by_h.items():
        nh = len(ps)
        for p_ in ps: m[p_] = 0.0
        for p_ in rng.choice(ps, size=nh - 1, replace=True): m[p_] += nh / (nh - 1)
    muE = E.psu.map(m).values; wEr = E.w_mec.values * muE; pr = resp_prob(wEr)
    muM = M.psu.map(m).values
    REPS.append(compute(wE * muM, wEr[idx] / pr[idx], wD * muM, CAP_B))
pct = lambda a: (np.percentile(a, 2.5, axis=0), np.percentile(a, 97.5, axis=0))
OUT = {"n": len(M), "n_diet": len(SD), "replicates": B_REPS, "seed": 42, "caps_point": CAP_PT.tolist(), "caps_boot": CAP_B.tolist()}
# share of the weighted population flagged by each binary rule (where binary rules become linear)
OUT["flagged_share_pct"] = {wl: {k: round(100 * float(np.average(M[c].values, weights=w)), 1) for k, c in [("food insecurity", "food_insecure"), ("income below poverty", "poor"), ("age 12-35 months", "toddler")]}
                            for wl, w in [("exam", wE), ("ipw", wI)]}
OUT["flagged_share_pct"]["diet"] = {"age 12-35 months": round(100 * float(np.average(SD.toddler, weights=SD.w_diet)), 1),
                                    "age 12-35 months and milk >=500 g/day": round(100 * float(np.average(SD.toddler * SD.milk_hi, weights=SD.w_diet)), 1)}
curves = {}
for key, v in EST_PT.items():
    if key[2] == "prev": continue
    curves["|".join(key)] = np.round(100 * v, 6).tolist()
OUT["curves_point_1pct"] = curves
bands = {}
for key, v in EST_B.items():
    if key[2] == "prev": continue
    a = np.array([R[key] for R in REPS]); lo, hi = pct(a)
    bands["|".join(key)] = {"est": np.round(100 * v, 6).tolist(), "lo": np.round(100 * lo, 6).tolist(), "hi": np.round(100 * hi, 6).tolist()}
OUT["curves_boot_5pct"] = bands
# contrasts with pointwise and sup-t simultaneous bands over 5-95%
inner = (CAP_B >= 0.05) & (CAP_B <= 0.95)
CON = [("Household food insecurity", "Random selection"), ("Age 12-35 months", "Household food insecurity"),
       ("Age 12-35 months", "Random selection"), ("Age 12-35 months, then food insecurity", "Age 12-35 months"),
       ("Income below poverty", "Random selection")]
cons = {}
for wl in ["exam", "ipw"]:
    for tl in TARGETS:
        for a, b in CON:
            e = EST_B[(wl, tl, a)] - EST_B[(wl, tl, b)]; R = np.array([x[(wl, tl, a)] - x[(wl, tl, b)] for x in REPS])
            sd = R.std(0, ddof=1); lo, hi = pct(R)
            ok = inner & (sd > 1e-12); tmax = np.max(np.abs((R[:, ok] - e[ok]) / sd[ok]), axis=1); crit = float(np.percentile(tmax, 95))
            cons[f"{wl}|{tl}|{a} minus {b}"] = {"est": np.round(100 * e, 6).tolist(), "lo": np.round(100 * lo, 6).tolist(), "hi": np.round(100 * hi, 6).tolist(),
                "sim_lo": np.round(100 * (e - crit * sd), 6).tolist(), "sim_hi": np.round(100 * (e + crit * sd), 6).tolist(), "sup_t_crit": round(crit, 3),
                "max_at_cap_pct": int(100 * CAP_B[int(np.argmax(e))]), "max_pct_points": round(float(100 * e.max()), 2)}
for tl in TARGETS:
    a, b = "Age 12-35 months, then cow's milk >=500 g/day", "Age 12-35 months"
    e = EST_B[("diet", tl, a)] - EST_B[("diet", tl, b)]; R = np.array([x[("diet", tl, a)] - x[("diet", tl, b)] for x in REPS]); lo, hi = pct(R)
    cons[f"diet|{tl}|{a} minus {b}"] = {"est": np.round(100 * e, 6).tolist(), "lo": np.round(100 * lo, 6).tolist(), "hi": np.round(100 * hi, 6).tolist()}
OUT["contrasts"] = cons
# point-curve location of the largest age advantage over food insecurity (1% grid)
OUT["age_minus_fi_peak_1pct"] = {f"{wl}|{tl}": {"cap_pct": int(np.argmax(EST_PT[(wl, tl, 'Age 12-35 months')] - EST_PT[(wl, tl, 'Household food insecurity')]) + 1),
                                                "pct_points": round(float(100 * np.max(EST_PT[(wl, tl, 'Age 12-35 months')] - EST_PT[(wl, tl, 'Household food insecurity')])), 2)}
                                 for wl in ["exam", "ipw"] for tl in TARGETS}

# ---- scenarios per 100,000 children (same weights, definition and replicates)
SC_CAPS = [0.10, 0.25, 0.35, 0.50, 0.75]; N = 100000
def scen(est, wl, tl):
    prev = est[(wl, tl, "prev")]; cases = prev * N; rows = {}
    for rl in RULES:
        cp = est[(wl, tl, rl)]
        for c in SC_CAPS:
            j = int(np.where(np.isclose(CAP_B, c))[0][0]); found = cp[j] * cases
            fi_found = est[(wl, tl, "Household food insecurity")][j] * cases
            rows[(rl, c)] = {"tested": c * N, "cases_in_population": cases, "found": found, "missed": cases - found,
                             "tested_without_ID": c * N - found, "tests_per_case_found": c * N / found if found > 0 else np.nan,
                             "extra_vs_random": found - c * cases, "extra_vs_FI": found - fi_found}
    return rows
scen_tab = []
for wl in ["exam", "ipw"]:
    for tl in TARGETS:
        e = scen(EST_B, wl, tl); reps = [scen(R, wl, tl) for R in REPS]
        for (rl, c), vals in e.items():
            row = {"weights": wl, "definition": tl, "rule": rl, "capacity_pct": int(100 * c)}
            for k, v in vals.items():
                if k == "tested": row[k] = int(v); continue
                a = np.array([x[(rl, c)][k] for x in reps], float); lo, hi = np.nanpercentile(a, [2.5, 97.5])
                row[k] = [round(float(v), 1 if k == "tests_per_case_found" else 0), round(float(lo), 1 if k == "tests_per_case_found" else 0), round(float(hi), 1 if k == "tests_per_case_found" else 0)]
            scen_tab.append(row)
OUT["scenarios_per_100000"] = scen_tab
OUT["scenario_assumptions"] = ["hypothetical screening capacity", "rule flags known without error", "no further nonresponse or loss to follow-up",
                               "no treatment effect modelled", "historical NHANES 2005-2020 prevalence and population structure", "not forecasts"]
json.dump(OUT, open("results/capacity.json", "w"), indent=1)
for k in ["exam|WHO|Age 12-35 months minus Household food insecurity", "ipw|WHO|Age 12-35 months minus Household food insecurity",
          "exam|WHO|Household food insecurity minus Random selection"]:
    c = cons[k]; print(k, "peak", c["max_pct_points"], "at", c["max_at_cap_pct"], "crit", c["sup_t_crit"])
    for j, cp in enumerate(CAP_B):
        if int(100 * cp) in (10, 25, 35, 50, 75): print(f"  {int(100*cp)}%: {c['est'][j]:+.1f} ({c['lo'][j]:+.1f},{c['hi'][j]:+.1f}) sim ({c['sim_lo'][j]:+.1f},{c['sim_hi'][j]:+.1f})")
print(OUT["flagged_share_pct"], OUT["age_minus_fi_peak_1pct"])
