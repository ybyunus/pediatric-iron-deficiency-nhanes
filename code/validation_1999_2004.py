"""Independent-sample validation of the targeting findings in NHANES 1999-2004 (children never used in the primary analyses).
Plan: docs/ANALYSIS_PLAN_REVISION9.md, Amendment 2 (written before any 1999-2004 outcome data were analysed).
Ferritin: 1999-2002 BioRad -> Hitachi with the CDC piecewise equations (L06TFR_C analytic note); 2003-04 released values are
already on the Hitachi scale; then Hitachi -> E170 -> e601 as in the primary analysis. Weights: WTMEC4YR*2/3 (1999-2002),
WTMEC2YR*1/3 (2003-04). Rao-Wu bootstrap, 500 replicates, seed 2004. Files are read from raw3/ (downloaded by run_all.sh)."""
import sys, json, numpy as np, pandas as pd
from scipy.special import expit
B = int(sys.argv[1]) if len(sys.argv) > 1 else 500
R = "raw3/"
def rd(f, cols=None):
    d = pd.read_sas(R + f); return d[cols] if cols else d
parts = []
for per, demo, fer, fcol, cbc, crp, fsq, fscol, wcol, wfac in [
        ("1999-2002", "DEMO.xpt", "LAB06.xpt", "LBXFER", "LAB25.xpt", "LAB11.xpt", "FSQ.xpt", "HHFDSEC", "WTMEC4YR", 2 / 3),
        ("1999-2002", "DEMO_B.xpt", "L06_B.xpt", "LBXFER", "L25_B.xpt", "L11_B.xpt", "FSQ_B.xpt", "HHFDSEC", "WTMEC4YR", 2 / 3),
        ("2003-04", "DEMO_C.xpt", "L06TFR_C.xpt", "LBDFER", "L25_C.xpt", "L11_C.xpt", "FSQ_C.xpt", "FSDHH", "WTMEC2YR", 1 / 3)]:
    d = rd(demo, ["SEQN", "RIDAGEYR", "RIDAGEEX", "RIDSTATR", "RIAGENDR", "RIDRETH1", "INDFMPIR", "SDMVSTRA", "SDMVPSU", wcol]).rename(columns={wcol: "wraw"})
    d = d.merge(rd(fer, ["SEQN", fcol]).rename(columns={fcol: "fer_raw"}), on="SEQN", how="left")
    d = d.merge(rd(cbc, ["SEQN", "LBXHGB"]), on="SEQN", how="left").merge(rd(crp, ["SEQN", "LBXCRP"]), on="SEQN", how="left")
    d = d.merge(rd(fsq, ["SEQN", fscol]).rename(columns={fscol: "hfs"}), on="SEQN", how="left")
    d["period"] = per; d["src"] = demo; d["w"] = d.wraw * wfac; parts.append(d)
D = pd.concat(parts, ignore_index=True)
D = D[(D.RIDAGEYR.between(1, 5)) & (D.RIDSTATR == 2) & (D.w > 0)].copy()
n_exam = len(D)
D = D[D.fer_raw.notna() & D.LBXHGB.notna()]; n_blood = len(D)
D["crp"] = D.LBXCRP * 10                                                        # mg/dL -> mg/L
n_crp = int((D.crp > 5).sum()); D = D[~(D.crp > 5)].copy()
def biorad_to_hitachi(x):
    return np.where(x <= 25, 1.2534 * x + 1.4683, np.where(x <= 65, 1.2001 * x + 1.4693, 1.0791 * x + 4.8183))
hit = np.where(D.period == "1999-2002", biorad_to_hitachi(D.fer_raw.values), D.fer_raw.values)
e170 = 10 ** (0.989 * np.log10(hit) + 0.049); D["fer_h"] = 0.2243 + 1.079 * e170
D["age_m"] = D.RIDAGEEX.where(D.RIDAGEEX.notna(), D.RIDAGEYR * 12 + 6)
D["ID"] = np.where(D.age_m < 60, D.fer_h < 12, D.fer_h < 15).astype(float)
D["ID20"] = (D.fer_h <= 20).astype(float)
D["fi"] = D.hfs.map({1: 0.0, 2: 0.0, 3: 1.0, 4: 1.0})
D["toddler"] = (D.age_m < 36).astype(float); D["poor"] = (D.INDFMPIR < 1).astype(float)
D["age_grp"] = np.select([D.age_m < 24, D.age_m < 36], ["1y", "2y"], "3-5y")
D["reth4"] = D.RIDRETH1.map({1: "Hispanic", 2: "Hispanic", 3: "NH White", 4: "NH Black", 5: "Other"})
D["pir_grp"] = pd.cut(D.INDFMPIR, [-1, 0.999, 1.849, 3.499, 10], labels=["<1.00", "1.00-1.84", "1.85-3.49", ">=3.50"]).astype(str)
D["male"] = (D.RIAGENDR == 1).astype(float)
D["strata"] = D.period + "_" + D.SDMVSTRA.astype(int).astype(str); D["psu"] = D.strata + "_" + D.SDMVPSU.astype(int).astype(str)
V = D.dropna(subset=["fi"]).reset_index(drop=True)
Vc = V[V.INDFMPIR.notna()].reset_index(drop=True)
def curve(score, w, y, caps):
    u, inv = np.unique(-score, return_inverse=True)
    W = np.bincount(inv, w); WY = np.bincount(inv, w * y); prev = np.cumsum(W) - W
    take = np.clip((np.asarray(caps)[:, None] * W.sum() - prev) / W, 0, 1)
    return (take * WY).sum(1) / WY.sum()
CAPS = np.round(np.arange(5, 100, 5) / 100, 2)
def X_or(d):
    X = pd.DataFrame({"c": 1.0, "fi": d.fi.values, "male": d.male.values}, index=d.index)
    for t, ref in [("age_grp", "3-5y"), ("reth4", "NH White"), ("pir_grp", ">=3.50")]:
        for lv in sorted(d[t].unique()):
            if lv != ref: X[f"{t}_{lv}"] = (d[t] == lv).astype(float)
    return X.values
XO = X_or(Vc)
def irls(Xm, yy, w):
    b = np.zeros(Xm.shape[1])
    for _ in range(50):
        p = expit(Xm @ b); g = Xm.T @ (w * (yy - p)); H = (Xm * (w * p * (1 - p))[:, None]).T @ Xm
        s = np.linalg.solve(H, g); b += s
        if np.abs(s).max() < 1e-9: break
    return b
def stats(wV, wVc):
    o = {}
    for t in ["ID", "ID20"]:
        y = V[t].values
        o[(t, "prev")] = np.average(y, weights=wV)
        o[(t, "fi")] = curve(V.fi.values, wV, y, CAPS); o[(t, "age")] = curve(V.toddler.values, wV, y, CAPS)
        o[(t, "poor")] = curve(V.poor.fillna(0).values, wV, y, CAPS)
        o[(t, "agepov")] = curve(2 * V.toddler.values + V.poor.fillna(0).values, wV, y, CAPS)          # Amendment 4 comparators
        o[(t, "finer")] = curve(2 * (V.age_m < 24).values + ((V.age_m >= 24) & (V.age_m < 36)).values, wV, y, CAPS)
        o[(t, "OR")] = float(np.exp(irls(XO, Vc[t].values, wVc)[1]))
    o["fi_share"] = np.average(V.fi, weights=wV); o["toddler_share"] = np.average(V.toddler, weights=wV)
    return o
est = stats(V.w.values, Vc.w.values)
dz = V[["strata", "psu"]].drop_duplicates(); by_h = dz.groupby("strata").psu.apply(list)
rng = np.random.default_rng(2004); reps = []
for r in range(B):
    m = {}
    for h, ps in by_h.items():
        nh = len(ps)
        for p_ in ps: m[p_] = 0.0
        if nh > 1:
            for p_ in rng.choice(ps, size=nh - 1, replace=True): m[p_] += nh / (nh - 1)
        else: m[ps[0]] = 1.0
    reps.append(stats(V.w.values * V.psu.map(m).values, Vc.w.values * Vc.psu.map(m).values))
pc = lambda a: [round(float(np.percentile(a, 2.5)), 2), round(float(np.percentile(a, 97.5)), 2)]
res = {"n_examined": n_exam, "n_ferritin_and_hb": n_blood, "n_crp_gt5_excluded": n_crp, "n_analytic": len(D), "n_with_food_security": len(V),
       "n_or_model": len(Vc), "cases_WHO": int(V.ID.sum()), "cases_AAP": int(V.ID20.sum()),
       "strata": int(by_h.size), "psus": int(dz.psu.nunique()), "replicates": B, "seed": 2004,
       "fi_share_pct": round(100 * est["fi_share"], 1), "toddler_share_pct": round(100 * est["toddler_share"], 1)}
j25, j35 = list(CAPS).index(0.25), list(CAPS).index(0.35)
for t in ["ID", "ID20"]:
    r = {"prevalence_pct": [round(100 * est[(t, "prev")], 1)] + [round(100 * x, 1) for x in pc([x[(t, "prev")] for x in reps])],
         "OR_FI_adjusted": [round(est[(t, "OR")], 2)] + pc([x[(t, "OR")] for x in reps])}
    for cap, j in [("25%", j25), ("35%", j35)]:
        for lab, a, b in [("FI minus random", "fi", None), ("age minus FI", "age", "fi"), ("poverty minus random", "poor", None)]:
            f = lambda o: 100 * (o[(t, a)][j] - (o[(t, b)][j] if b else CAPS[j]))
            r[f"{lab} at {cap}"] = [round(f(est), 1)] + [round(x, 1) for x in pc([f(x) for x in reps])]
        r[f"cases found at {cap}: FI / age / random"] = [round(100 * est[(t, "fi")][j], 1), round(100 * est[(t, "age")][j], 1), int(round(100 * CAPS[j]))]
    for lab, a, b in [("age minus FI", "age", "fi"), ("FI minus random", "fi", None)]:
        e = 100 * (est[(t, a)] - (est[(t, b)] if b else CAPS)); R_ = np.array([100 * (x[(t, a)] - (x[(t, b)] if b else CAPS)) for x in reps])
        sd = R_.std(0, ddof=1); crit = float(np.percentile(np.max(np.abs((R_ - e) / sd), axis=1), 95))
        r[f"{lab} simultaneous band 5-95%"] = {"sup_t": round(crit, 3), "excludes_0_at_all_caps": bool(np.all((e - crit * sd > 0) | (e + crit * sd < 0))),
                                               "lower_min": round(float((e - crit * sd).min()), 1), "upper_max": round(float((e + crit * sd).max()), 1),
                                               "point_estimates_range": [round(float(e.min()), 1), round(float(e.max()), 1)]}
    res[{"ID": "WHO", "ID20": "AAP"}[t]] = r
res["R6_comparators"] = {}
for t in ["ID", "ID20"]:
    r = {}
    for cap, j in [("25%", j25), ("35%", j35)]:
        for lab, a, b in [("age then poverty minus age", "agepov", "age"), ("finer age minus age", "finer", "age"), ("age then poverty minus FI", "agepov", "fi"), ("finer age minus FI", "finer", "fi")]:
            f = lambda o: 100 * (o[(t, a)][j] - o[(t, b)][j])
            r[f"{lab} at {cap}"] = [round(f(est), 1)] + [round(x, 1) for x in pc([f(x) for x in reps])]
    res["R6_comparators"][{"ID": "WHO", "ID20": "AAP"}[t]] = r
res["prespecified_criteria"] = {"age advantage replicates (WHO, 25%, lower limit > 0)": res["WHO"]["age minus FI at 25%"][1] > 0,
                                "FI finding replicates (WHO, 25%, interval includes or below 0)": res["WHO"]["FI minus random at 25%"][1] <= 0}
json.dump(res, open("results/validation_1999_2004.json", "w"), indent=1)
print(json.dumps(res, indent=1))
