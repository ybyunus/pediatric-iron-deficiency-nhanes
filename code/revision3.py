"""Third-round checks requested by the second external review.
1  Screening efficiency with Rao-Wu bootstrap CIs, paired contrasts, all accuracy measures, missing-milk handling,
   and period-split validation of the rules.
2  Food security scale agreement (household vs adult), weighted kappa; 2021-23 case locations.
3  Period interaction from the Model C specification, reconciled with period-stratified models.
4  Explanatory factors on identical samples with and without each factor, with standardized prevalence differences.
5  Nonresponse weights: distribution, effective n and covariate balance.
6  Effect modification: all six tests with Holm adjustment."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code")
import survey
from survey import svy_logit, or_table, svy_mean, tq
from scipy.special import expit
OUT = {}
D = pd.read_csv("data/nhanes_analytic.csv")
for c in ["age_grp", "reth4", "pir_grp", "cycle"]: D[c] = D[c].astype(str)
REF = {"age_grp": "3-5y", "reth4": "NH White", "pir_grp": ">=3.50", "cycle": "2017-20"}
C = ["food_insecure", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured"]
def X_of(df, terms):
    X = pd.DataFrame({"Intercept": 1.0}, index=df.index)
    for t in terms:
        if t in REF:
            lvls = sorted(df[t].dropna().unique()); ref = REF[t] if REF[t] in lvls else lvls[0]
            for lv in lvls:
                if lv != ref: X[f"{t}_{lv}"] = (df[t] == lv).astype(float)
        else: X[t] = df[t].astype(float)
    return X
def fit(df, terms, y="ID", w="w"):
    X = X_of(df, terms); b, V = svy_logit(X.values, df[y].values, df[w].values, df.strata.values, df.psu.values)
    return or_table(list(X.columns), b, V).set_index("term"), b, V, X
f2 = lambda t, k: f"{t.loc[k,'OR']:.2f} ({t.loc[k,'lo95']:.2f}-{t.loc[k,'hi95']:.2f})"
M = D.dropna(subset=C + ["ID"]).copy()

# ---------------------------------------------------------------- 1. screening
dt = pd.read_csv("data/diet_day1.csv")[["SEQN", "milk_g", "WTDRD1"]]
S = M.merge(dt, on="SEQN", how="left")
YRS = {"2005-06": 2.0, "2007-08": 2.0, "2009-10": 2.0, "2015-16": 2.0, "2017-20": 3.2, "2021-23": 2.0}
S["w_diet"] = S.WTDRD1 * S.cycle.map(YRS) / 13.2
S["toddler"] = (S.age_m < 36).astype(float); S["poor"] = (S.pir < 1).astype(float)
S["milk_hi"] = (S.milk_g >= 500).astype(float).where(S.milk_g.notna())
full = pd.read_csv("data/design_psus.csv"); full = full[full.cycle.isin(S.cycle.unique())]
by_h = full.groupby("strata").psu.apply(list)
rng = np.random.default_rng(42); R = 500
MULT = []
for r in range(R):
    m = {}
    for h, ps in by_h.items():
        nh = len(ps)
        for p_ in ps: m[p_] = 0.0
        for p_ in rng.choice(ps, size=nh - 1, replace=True): m[p_] += nh / (nh - 1)
    MULT.append(m)
from revision3_helpers import capture
def measures(df, wcol, rules):
    w = df[wcol].values; y = df.ID.values; out = {}
    for lab, (score, thr) in rules.items():
        sc = score(df); flag = sc >= thr if thr is not None else np.ones(len(df), bool)
        tp = (w * y)[flag].sum(); fp = (w * (1 - y))[flag].sum(); fn = (w * y)[~flag].sum(); tn = (w * (1 - y))[~flag].sum()
        out[lab] = {"flagged": flag @ w / w.sum(), "sens": tp / (tp + fn), "spec": tn / (tn + fp) if (tn + fp) > 0 else np.nan,
                    "ppv": tp / (tp + fp), "npv": tn / (tn + fn) if (tn + fn) > 0 else np.nan,
                    "cap25": capture(sc if thr is not None else np.zeros(len(df)), w, y, 0.25),
                    "cap35": capture(sc if thr is not None else np.zeros(len(df)), w, y, 0.35)}
    return out
RULES = {"Household food insecurity": (lambda d: d.food_insecure.values, 1),
         "Income below poverty": (lambda d: d.poor.values, 1),
         "Age 12-35 months": (lambda d: d.toddler.values, 1),
         "Age 12-35 months, then food insecurity": (lambda d: 2 * d.toddler.values + d.food_insecure.values, 2),
         "Random selection (no rule)": (lambda d: np.zeros(len(d)), None)}
RULES_MILK = dict(RULES); RULES_MILK["Age 12-35 months, then cow's milk >=500 g/day"] = (lambda d: 2 * d.toddler.values + d.milk_hi.values, 2)
CONTRASTS = [("Household food insecurity", "Random selection (no rule)"), ("Age 12-35 months", "Household food insecurity"),
             ("Age 12-35 months, then food insecurity", "Age 12-35 months"), ("Age 12-35 months, then cow's milk >=500 g/day", "Age 12-35 months")]
def run(df, wcol, rules, label):
    est = measures(df, wcol, rules); reps = []
    for m in MULT:
        mu = df.psu.map(m).values; d2 = df[mu > 0].copy(); d2["_w"] = d2[wcol] * mu[mu > 0]
        reps.append(measures(d2, "_w", rules))
    tab = []
    for lab in rules:
        row = {"rule": lab}
        for k in ["flagged", "sens", "spec", "ppv", "npv", "cap25", "cap35"]:
            v = np.array([r[lab][k] for r in reps], float)
            row[k] = f"{100*est[lab][k]:.1f} ({100*np.nanpercentile(v,2.5):.1f}-{100*np.nanpercentile(v,97.5):.1f})" if np.isfinite(est[lab][k]) else "-"
        tab.append(row)
    con = []
    for a, b in CONTRASTS:
        if a in rules and b in rules:
            for k in ["cap25", "cap35"]:
                v = np.array([r[a][k] - r[b][k] for r in reps]); e = est[a][k] - est[b][k]
                con.append({"contrast": f"{a} minus {b}", "capacity": k[-2:] + "%", "difference_pct_points": f"{100*e:+.1f} ({100*np.percentile(v,2.5):+.1f} to {100*np.percentile(v,97.5):+.1f})"})
    print(f"\n== screening, {label} (n = {len(df)})"); print(pd.DataFrame(tab).to_string(index=False)); print(pd.DataFrame(con).to_string(index=False))
    return {"n": len(df), "table": tab, "contrasts": con}
OUT["screening_main"] = run(S, "w", RULES, "all children 2005-2020, exam weights")
SD = S[S.milk_g.notna() & (S.w_diet > 0)].copy()
OUT["screening_diet"] = run(SD, "w_diet", RULES_MILK, "valid day-1 recall, dietary weights")
# missing milk assumptions (point estimates only)
mm = {}
for lab, fill in [("missing as low", 0.0), ("missing as high", 1.0)]:
    S2 = S.copy(); S2["milk_hi"] = S2.milk_hi.fillna(fill)
    e = measures(S2, "w", {"m": (lambda d: 2 * d.toddler.values + d.milk_hi.values, 2), "a": (lambda d: d.toddler.values, 1)})
    mm[lab] = {"age_then_milk_cap25": round(100 * e["m"]["cap25"], 1), "age_cap25": round(100 * e["a"]["cap25"], 1)}
OUT["milk_missing"] = {"n_missing_milk": int(S.milk_g.isna().sum()), **mm}; print(OUT["milk_missing"])
# period validation of rules (exam weights)
OUT["screening_by_period"] = {}
for per, cy in [("2005-2010", ["2005-06", "2007-08", "2009-10"]), ("2015-2020", ["2015-16", "2017-20"])]:
    e = measures(S[S.cycle.isin(cy)], "w", RULES)
    OUT["screening_by_period"][per] = {k: {"sens": round(100 * v["sens"], 1), "ppv": round(100 * v["ppv"], 1), "cap25": round(100 * v["cap25"], 1)} for k, v in e.items()}
print(json.dumps(OUT["screening_by_period"], indent=0))

# ---------------------------------------------------------------- 2. food security scales
F = D[D.cycle != "2021-23"].dropna(subset=["food_insecure", "fi_adult"])
w = F.w.values; a = F.food_insecure.values; b = F.fi_adult.values
po = np.average(a == b, weights=w); pa = np.average(a, weights=w); pb = np.average(b, weights=w)
pe = pa * pb + (1 - pa) * (1 - pb)
OUT["fs_agreement"] = {"n": len(F), "weighted_xtab_pct": {f"household {i}, adult {j}": round(100 * np.sum(w[(a == i) & (b == j)]) / w.sum(), 1) for i in (0, 1) for j in (0, 1)},
                       "kappa": round((po - pe) / (1 - pe), 3), "agreement_pct": round(100 * po, 1)}
L = D[(D.cycle == "2021-23") & (D.ID == 1)]
OUT["cases_2021_23"] = {"cases": len(L), "psus": int(L.psu.nunique()), "strata": int(L.strata.nunique()),
                        "weight_share_of_cycle_cases": round(float(L.w.max() / L.w.sum()), 3)}
print(OUT["fs_agreement"], OUT["cases_2021_23"])

# ---------------------------------------------------------------- 3. period interaction (Model C with cycle main effects)
P = M.copy(); P["early"] = P.cycle.isin(["2005-06", "2007-08", "2009-10"]).astype(float); P["fi_x_early"] = P.food_insecure * P.early
t, b, V, X = fit(P, C + ["fi_x_early"]); names = list(X.columns)
i, j = names.index("food_insecure"), names.index("fi_x_early"); q = tq()
g = np.zeros(len(b)); g[i] = g[j] = 1
OUT["period_interaction"] = {"interaction_OR": f2(t, "fi_x_early"), "interaction_log_OR": round(float(b[j]), 3), "p": round(float(t.loc["fi_x_early", "p"]), 3),
    "OR_2015_2020": f2(t, "food_insecure"),
    "OR_2005_2010": f"{np.exp(g@b):.2f} ({np.exp(g@b - q*np.sqrt(g@V@g)):.2f}-{np.exp(g@b + q*np.sqrt(g@V@g)):.2f})",
    "note": "Common covariate effects; period-stratified models (Table S5) let every covariate differ by period."}
print(OUT["period_interaction"])

# ---------------------------------------------------------------- 4. explanatory factors on identical samples
def margin_pd(df, terms, b, X):
    X1, X0 = X.copy(), X.copy(); X1["food_insecure"] = 1; X0["food_insecure"] = 0; ww = df.w.values / df.w.sum()
    return 100 * float(expit(X1.values @ b) @ ww - expit(X0.values @ b) @ ww)
EXP = []
bf = pd.read_csv("data/nhanes_analytic_bf.csv")[["SEQN", "bf_cat"]] if "bf_cat" in pd.read_csv("data/nhanes_analytic_bf.csv", nrows=1) else None
prog = pd.read_csv("data/programs.csv")
Mx = M.merge(bf, on="SEQN", how="left") if bf is not None else M.copy()
Mx = Mx.merge(prog[["SEQN", "snap"]], on="SEQN", how="left")
for lab, extra in [("Breastfeeding duration", ["bf_cat"]), ("SNAP receipt (income-screened)", ["snap"])]:
    sub = Mx.dropna(subset=extra).copy()
    for e in extra:
        if not pd.api.types.is_numeric_dtype(sub[e]): REF[e] = "never" if e == "bf_cat" else sorted(sub[e].unique())[0]
    t0, b0, _, X0 = fit(sub, C); t1, b1, _, X1 = fit(sub, C + extra)
    EXP.append({"factor": lab, "n": len(sub), "OR_without": f2(t0, "food_insecure"), "OR_with": f2(t1, "food_insecure"),
                "PD_without": round(margin_pd(sub, C, b0, X0), 2), "PD_with": round(margin_pd(sub, C + extra, b1, X1), 2)})
cf = pd.read_csv("data/nhanes_analytic_bf.csv")
if "FSDCH" not in cf: cf = cf.merge(pd.concat([pd.read_sas(f"raw/FSQ{s}.xpt", format="xport")[["SEQN", "FSDCH"]] for s in ["_D", "_E", "_F", "_I"]]), on="SEQN", how="left")
sub = M.merge(cf[["SEQN", "FSDCH"]], on="SEQN", how="inner").dropna(subset=["FSDCH"]).copy()
sub["child_fi"] = sub.FSDCH.isin([3, 4]).astype(float)                  # low or very low food security among children
t0, *_ = fit(sub, C); t1, *_ = fit(sub, C + ["child_fi"])
EXP.append({"factor": "Child-level food insecurity (2005-2016)", "n": len(sub), "OR_without": f2(t0, "food_insecure"), "OR_with": f2(t1, "food_insecure"),
            "child_fi_OR": f2(t1, "child_fi")})
OUT["explanatory_same_sample"] = EXP; print(pd.DataFrame(EXP).to_string(index=False))

# ---------------------------------------------------------------- 5. nonresponse weights
ALL = pd.read_csv("data/nhanes_kids_1to5_all.csv"); E = ALL[(ALL.w_mec > 0) & (ALL.cycle != "2021-23")].copy()
E["has_lab"] = (E.LBXFER.notna() & E.LBXHGB.notna()).astype(float)
E["pir_m"] = E.pir_grp.astype(str).where(E.pir_grp.notna(), "missing")
XR = pd.get_dummies(E[["age_grp", "reth4", "pir_m", "cycle"]].astype(str), drop_first=True, dtype=float); XR["male"] = E.male.values; XR.insert(0, "c", 1.0)
br, _ = svy_logit(XR.values, E.has_lab.values, E.w_mec.values, E.strata.values, E.psu.values)
E["p"] = expit(XR.values @ br); L = E[E.has_lab == 1].copy(); L["w_ipw"] = L.w_mec / L.p
bal = []
for lab, f in [("Age 12-35 months", lambda d: (d.age_grp != "3-5y").astype(float)), ("Hispanic", lambda d: (d.reth4 == "Hispanic").astype(float)),
               ("NH Black", lambda d: (d.reth4 == "NH Black").astype(float)), ("Income below poverty", lambda d: (d.pir < 1).astype(float).where(d.pir.notna())),
               ("Food insecure", lambda d: d.food_insecure)]:
    v = f(E); vl = f(L)
    bal.append({"characteristic": lab, "all_examined": round(100 * np.nansum(v * E.w_mec) / E.w_mec[v.notna()].sum(), 1),
                "with_blood_exam_weight": round(100 * np.nansum(vl * L.w_mec) / L.w_mec[vl.notna()].sum(), 1),
                "with_blood_ipw": round(100 * np.nansum(vl * L.w_ipw) / L.w_ipw[vl.notna()].sum(), 1)})
OUT["ipw"] = {"model": "survey-weighted logistic: age group, sex, race/ethnicity, income group (missing as category), cycle; 2005-2020",
              "p_range": [round(float(L.p.min()), 2), round(float(L.p.max()), 2)], "p_median": round(float(L.p.median()), 2),
              "weight_ratio_max_to_median": round(float((1 / L.p).max() / (1 / L.p).median()), 2), "truncation": "none",
              "kish_eff_n": int(L.w_ipw.sum()**2 / (L.w_ipw**2).sum()), "n": len(L), "balance": bal,
              "note": "food security was not in the response model; its balance is a check"}
print(json.dumps(OUT["ipw"], indent=0))

# ---------------------------------------------------------------- 6. effect modification, Holm
em = pd.read_csv("results/effect_modification.csv").sort_values("p_interaction").reset_index(drop=True)
k = len(em); em["p_holm"] = np.minimum(1, np.maximum.accumulate([(k - i) * p for i, p in enumerate(em.p_interaction)])).round(3)
OUT["effect_modification"] = em.to_dict("records"); print(em.to_string(index=False))
json.dump(OUT, open("results/revision3.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
