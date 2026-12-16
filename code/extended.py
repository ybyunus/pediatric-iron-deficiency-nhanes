"""Second-round checks: sparse data by cycle, influence, NCHS reliability, continuous age/income,
harmonization uncertainty and reclassification, food security dose-response, continuous ferritin,
and screening efficiency at equal capacity."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code")
from survey import svy_logit, or_table, svy_mean, _meat, tq
from scipy.stats import t as tdist, beta as betad, norm
from scipy.optimize import linprog
from patsy import dmatrix

D = pd.read_csv("data/nhanes_analytic.csv")
for c in ["age_grp", "reth4", "pir_grp", "cycle"]: D[c] = D[c].astype(str)
REF = {"age_grp": "3-5y", "reth4": "NH White", "pir_grp": ">=3.50", "cycle": "2017-20", "fs4": "high"}
OUT = {}

def X_of(df, terms, extra=None):
    X = pd.DataFrame({"Intercept": 1.0}, index=df.index)
    for t in terms:
        if t in REF:
            for lv in sorted(df[t].dropna().unique()):
                if lv != REF[t]: X[f"{t}_{lv}"] = (df[t] == lv).astype(float)
        else: X[t] = df[t].astype(float)
    if extra is not None: X = pd.concat([X, extra.set_index(df.index)], axis=1)
    return X
def fit(df, terms, y="ID", w="w", extra=None):
    X = X_of(df, terms, extra)
    b, V = svy_logit(X.values, df[y].values, df[w].values, df.strata.values, df.psu.values)
    return or_table(list(X.columns), b, V).set_index("term"), b, V, list(X.columns)
fmt = lambda o, l, h: f"{o:.2f} ({l:.2f}-{h:.2f})"
ror = lambda t, k: fmt(t.loc[k, "OR"], t.loc[k, "lo95"], t.loc[k, "hi95"])
C = ["food_insecure", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"]
M = D.dropna(subset=C + ["ID"]).copy()                                     # main association sample, 2005-2020

# 1. Cases by cycle and food security; NCHS reliability of cycle-specific prevalence
rows = []
for cyc, g in D.groupby("cycle"):
    p, se, n = svy_mean(g.ID, g.w, g.strata, g.psu)
    import survey as _sv; dfree = _sv.LAST_DF                                   # design df of this cycle
    neff = min(len(g), p * (1 - p) / se**2) if se > 0 else len(g)               # NCHS: capped at actual n
    tqr = tdist.ppf(0.975, dfree) / norm.ppf(0.975); na = min(neff / tqr**2, len(g)); x = na * p   # Korn-Graubard
    lo = betad.ppf(0.025, x, na - x + 1) if x > 0 else 0.0; hi = betad.ppf(0.975, x + 1, na - x)
    width = hi - lo
    unreliable = (neff < 30) or (width >= 0.30) or (width > 0.05 and width / p > 1.30) or (dfree < 8)
    r = {"cycle": cyc, "n": len(g), "cases": int(g.ID.sum()), "prev_pct": round(100 * p, 1), "KG_CI": f"{100*lo:.1f}-{100*hi:.1f}",
         "eff_n": round(neff), "df": dfree, "NCHS_reliable": not unreliable}
    for fi, lab in [(0, "food_secure"), (1, "food_insecure")]:
        h = g[g.food_insecure == fi]; r[f"cases_{lab}"] = f"{int(h.ID.sum())}/{len(h)}" if len(h) else "not measured"
    h = g[g.fi_adult == 1]; r["cases_FI_adult_scale"] = f"{int(h.ID.sum())}/{len(h)}"
    rows.append(r)
OUT["by_cycle"] = pd.DataFrame(rows); print(OUT["by_cycle"].to_string(index=False))

# 2. Influence of individual cases on the food insecurity estimate (delete-one, cases only)
t0, b0, V0, nm = fit(M, C); j = nm.index("food_insecure"); base_b = b0[j]
infl = []
for i in M.index[M.ID == 1]:
    _, b1, _, _ = fit(M.drop(index=i), C); infl.append((i, np.exp(b1[j])))
infl = pd.DataFrame(infl, columns=["row", "OR_without"])
OUT["influence"] = {"OR_main": round(float(np.exp(base_b)), 3), "min_OR_drop_one_case": round(infl.OR_without.min(), 3),
                    "max_OR_drop_one_case": round(infl.OR_without.max(), 3),
                    "max_weight_share_of_case_weight": round(float(M.loc[M.ID == 1, "w"].max() / M.loc[M.ID == 1, "w"].sum()), 3)}
print(OUT["influence"])

# 3. Continuous age and income (restricted cubic splines, 4 knots)
def rcs(x, name, df=3):
    B = dmatrix(f"cr(x, df={df}) - 1", {"x": x}, return_type="dataframe"); B.columns = [f"{name}{k}" for k in range(B.shape[1])]
    return B.iloc[:, 1:]                                                      # drop one basis column (intercept in model)
Mc = M.dropna(subset=["pir"]).copy()
sets = {
 "Age in months (linear) + income groups": (["food_insecure", "male", "reth4", "pir_grp", "cycle", "wic", "insured"], Mc[["age_m"]].assign(age_m=lambda d: d.age_m / 12)),
 "Age spline + income groups": (["food_insecure", "male", "reth4", "pir_grp", "cycle", "wic", "insured"], rcs(Mc.age_m.values, "age")),
 "Age groups + continuous income (linear)": (["food_insecure", "age_grp", "male", "reth4", "cycle", "wic", "insured"], Mc[["pir"]]),
 "Age spline + income spline": (["food_insecure", "male", "reth4", "cycle", "wic", "insured"], pd.concat([rcs(Mc.age_m.values, "age"), rcs(Mc.pir.values, "pir")], axis=1)),
}
OUT["continuous"] = []
for lab, (terms, ex) in sets.items():
    t, *_ = fit(Mc, terms, extra=ex.reset_index(drop=True)); OUT["continuous"].append({"model": lab, "n": len(Mc), "OR": ror(t, "food_insecure")})
print(pd.DataFrame(OUT["continuous"]).to_string(index=False))

# 4. Ferritin harmonization: reclassification and uncertainty in the bridging equations
Dh = D.copy(); old = Dh.cycle.isin(["2005-06", "2007-08", "2009-10"])
rc = Dh[old]
OUT["reclass"] = {"n_2005_10": int(len(rc)), "ID_unharmonized": int((rc.ID_raw == 1).sum()), "ID_harmonized": int((rc.ID == 1).sum()),
                  "moved_ID_to_not": int(((rc.ID_raw == 1) & (rc.ID == 0)).sum()), "moved_not_to_ID": int(((rc.ID_raw == 0) & (rc.ID == 1)).sum())}
p_raw = svy_mean(rc.ID_raw, rc.w, rc.strata, rc.psu)[0]; p_h = svy_mean(rc.ID, rc.w, rc.strata, rc.psu)[0]
OUT["reclass"].update({"prev_unharmonized_pct": round(100 * p_raw, 1), "prev_harmonized_pct": round(100 * p_h, 1)})
print(OUT["reclass"])
# parameter uncertainty: e601 equation 95% CIs from FERTIN_I (slope 1.070-1.088, intercept -0.0069-0.4554);
# Hitachi->E170 log-scale Deming fit (n=773, r=0.986) has no published CI: slope SE approximated as b*sqrt((1-r^2)/(n-2))/r,
# intercept drawn so the fitted value at the mean log10 ferritin keeps its approximate SE (sd*sqrt(1-r^2)/sqrt(n)).
rng = np.random.default_rng(2026); K = 1000
s1, s2 = (1.088 - 1.070) / 3.92, (0.4554 + 0.0069) / 3.92
r, n_b = 0.986, 773; se_b = 0.989 * np.sqrt((1 - r**2) / (n_b - 2)) / r
lh = np.log10(D.loc[D.cycle.isin(["2005-06", "2007-08"]), "LBXFER"]); mx, sdx = lh.mean(), lh.std()
se_mean = sdx * np.sqrt(1 - r**2) / np.sqrt(n_b)
is_int = old & (D.LBXFER % 1 == 0)
def harmonize(raw, bL, aL, bE, aE):
    e170 = np.where(D.cycle.isin(["2005-06", "2007-08"]), 10 ** (bL * np.log10(raw) + aL), raw)
    return np.where(old, aE + bE * e170, D.fer_h)
def prev_old(fh): return svy_mean(pd.Series((fh < D.fer_cut).astype(float))[old], D.w[old], D.strata[old], D.psu[old])[0]
def scen(K, params=True, rounding=True, correlated=True, refit=0):
    pv, ors = [], []
    for k in range(K):
        if params:
            bL = rng.normal(0.989, se_b)
            aL = (rng.normal(0.989 * mx + 0.049, se_mean) - bL * mx) if correlated else rng.normal(0.049, se_b * mx)
            bE, aE = rng.normal(1.079, s1), rng.normal(0.2243, s2)
        else: bL, aL, bE, aE = 0.989, 0.049, 1.079, 0.2243
        raw = D.LBXFER.values.copy()
        if rounding: raw = np.where(is_int, np.clip(raw + rng.uniform(-0.5, 0.5, len(raw)), 0.25, None), raw)
        fh = harmonize(raw, bL, aL, bE, aE); pv.append(prev_old(fh))
        if k < refit:
            tk, *_ = fit(D.assign(ID=(fh < D.fer_cut).astype(float)).loc[M.index], C); ors.append(tk.loc["food_insecure", "OR"])
    return np.array(pv), np.array(ors)
q = lambda a, s=1: f"{np.median(a)*s:.1f} ({np.quantile(a,0.025)*s:.1f}-{np.quantile(a,0.975)*s:.1f})"
qo = lambda a: f"{np.median(a):.2f} ({np.quantile(a,0.025):.2f}-{np.quantile(a,0.975):.2f})"
p_par, o_par = scen(K, True, False, True, 200)
p_rnd, o_rnd = scen(K, False, True, True, 200)
p_both, o_both = scen(K, True, True, True, 200)
p_ind, _ = scen(K, True, False, False, 0)
near = old & ((D.fer_h - D.fer_cut).abs() < 0.3)
OUT["harm_uncert"] = {"deterministic_prev_pct": round(100 * prev_old(D.fer_h.values), 1),
    "params_only": {"prev": q(p_par, 100), "OR": qo(o_par)}, "rounding_only": {"prev": q(p_rnd, 100), "OR": qo(o_rnd)},
    "params_and_rounding": {"prev": q(p_both, 100), "OR": qo(o_both)}, "params_independent_intercept": {"prev": q(p_ind, 100)},
    "n_within_0.3_of_cutoff": int(near.sum()), "raw_values_of_those": D.loc[near, "LBXFER"].value_counts().to_dict(),
    "integer_reported_share_2005_10": round(float(is_int[old].mean()), 3), "slope_SE_hitachi_approx": round(se_b, 4)}
print(json.dumps(OUT["harm_uncert"], indent=1, default=str))

# 5. Food security dose-response (4 categories) with linear trend
M4 = M.dropna(subset=["fs4"]).copy()
t4, *_ = fit(M4, ["fs4", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"])
M4["fs_score"] = M4.fs_cat - 1
tt, *_ = fit(M4, ["fs_score", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"])
OUT["dose"] = {lv: {"n": int((M4.fs4 == lv).sum()), "cases": int(M4[M4.fs4 == lv].ID.sum()),
                    "prev_pct": round(100 * svy_mean(M4[M4.fs4 == lv].ID, M4[M4.fs4 == lv].w, M4[M4.fs4 == lv].strata, M4[M4.fs4 == lv].psu)[0], 1),
                    "OR": "1.00 (reference)" if lv == "high" else ror(t4, f"fs4_{lv}")} for lv in ["high", "marginal", "low", "very low"]}
OUT["dose"]["trend_p"] = round(float(tt.loc["fs_score", "p"]), 3); OUT["dose"]["trend_OR_per_level"] = ror(tt, "fs_score")
print(json.dumps(OUT["dose"], indent=1))

# 6. Continuous ferritin: geometric mean ratio (survey linear model) and weighted quantile regression
def svy_ols(X, y, w, h, c):
    X = np.asarray(X, float); W = np.asarray(w, float)
    XtWX = (X * W[:, None]).T @ X; b = np.linalg.solve(XtWX, (X * W[:, None]).T @ y)
    e = y - X @ b; Bm = _meat(X * (W * e)[:, None], pd.Series(h), pd.Series(c)); Hi = np.linalg.inv(XtWX)
    return b, Hi @ Bm @ Hi
Xc = X_of(M, C); j = list(Xc.columns).index("food_insecure")
b, V = svy_ols(Xc.values, np.log(M.fer_h.values), M.w.values, M.strata.values, M.psu.values)
OUT["gmr"] = fmt(np.exp(b[j]), np.exp(b[j] - tq() * np.sqrt(V[j, j])), np.exp(b[j] + tq() * np.sqrt(V[j, j])))
print("geometric mean ratio, FI vs FS:", OUT["gmr"])
# 8. Apparent trend: 2005-2010 vs 2015-2023, unharmonized vs harmonized ferritin (all six cycles, no food security needed)
T = D.copy(); T["early"] = T.cycle.isin(["2005-06", "2007-08", "2009-10"]).astype(float)
T = T.dropna(subset=["pir_grp"]); T = T[T.pir_grp != "nan"]
OUT["trend"] = {}
for y in ["ID_raw", "ID"]:
    pe = svy_mean(T[T.early == 1][y], T[T.early == 1].w, T[T.early == 1].strata, T[T.early == 1].psu)[0]
    pl = svy_mean(T[T.early == 0][y], T[T.early == 0].w, T[T.early == 0].strata, T[T.early == 0].psu)[0]
    tr, *_ = fit(T, ["early", "age_grp", "male", "reth4", "pir_grp"], y=y)
    OUT["trend"][y] = {"prev_2005_10": round(100 * pe, 1), "prev_2015_23": round(100 * pl, 1), "OR_early_vs_late": ror(tr, "early"), "n": len(T)}
print(OUT["trend"])
json.dump({k: (v.to_dict("records") if isinstance(v, pd.DataFrame) else v) for k, v in OUT.items()}, open("results/extended.json", "w"), indent=2, default=str)
