"""Fourth-round checks requested by the third external review.
M2  Blood-draw nonresponse weights with household food security in the response model (2005-2020).
M4  Children examined at >=72 months (eligible by age at screening) excluded.
M5  Screening comparison repeated with ferritin <=20 ug/L (AAP 2026) and total body iron <0 mg/kg.
R   Reporting checks: unrounded adjusted prevalence difference; sample counts behind Table S13.
(M3, multiple imputation with logistic and predictive-mean-matching models, is in mi_mice.R.)"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code")
from survey import svy_logit, or_table, tq
from scipy.special import expit
from revision3_helpers import capture
OUT = {}
D = pd.read_csv("data/nhanes_analytic.csv")
for c in ["age_grp", "reth4", "pir_grp", "cycle"]: D[c] = D[c].astype(str)
D["ID20"] = np.where(D.fer_h.isna(), np.nan, (D.fer_h <= 20).astype(float))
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

# ------------------------------------------------ R. reporting checks
t, b, V, X = fit(M, C); ww = M.w.values / M.w.sum()
X1, X0 = X.copy(), X.copy(); X1["food_insecure"] = 1; X0["food_insecure"] = 0
p1 = float(expit(X1.values @ b) @ ww); p0 = float(expit(X0.values @ b) @ ww)
OUT["margins_unrounded"] = {"adj_prev_FI": round(100 * p1, 3), "adj_prev_FS": round(100 * p0, 3), "PD": round(100 * (p1 - p0), 3)}
ALL = pd.read_csv("data/nhanes_kids_1to5_all.csv")
E = ALL[(ALL.w_mec > 0) & (ALL.cycle != "2021-23")].copy()
E["has_lab"] = (E.LBXFER.notna() & E.LBXHGB.notna()).astype(float)
OUT["counts_2005_2020"] = {"examined": len(E), "with_ferritin_and_hb": int(E.has_lab.sum()),
                           "of_which_crp_gt5": int(((E.has_lab == 1) & (E.crp > 5)).sum()),
                           "analytic_2005_2020": int(((E.has_lab == 1) & ~(E.crp > 5)).sum()),
                           "complete_covariates_model_C": len(M)}
print(OUT["margins_unrounded"], OUT["counts_2005_2020"])

# ------------------------------------------------ M2. nonresponse weights including food security
E["pir_m"] = E.pir_grp.astype(str).where(E.pir_grp.notna(), "missing")
E["fs_m"] = np.where(E.food_insecure.isna(), "missing", np.where(E.food_insecure == 1, "insecure", "secure"))
E["fs4_m"] = E.fs4.astype(str).where(E.fs4.notna(), "missing")
E["wic_m"] = E.wic.astype(str).where(E.wic.notna(), "missing"); E["ins_m"] = E.insured.astype(str).where(E.insured.notna(), "missing")
SPECS = {"Original (age, sex, race/ethnicity, income, cycle)": ["age_grp", "reth4", "pir_m", "cycle"],
         "+ household food security (secure, insecure, missing)": ["age_grp", "reth4", "pir_m", "cycle", "fs_m"],
         "+ four-level food security, WIC and insurance (missing as categories)": ["age_grp", "reth4", "pir_m", "cycle", "fs4_m", "wic_m", "ins_m"]}
bal_vars = [("Age 12-35 months", lambda d: (d.age_grp != "3-5y").astype(float)), ("Hispanic", lambda d: (d.reth4 == "Hispanic").astype(float)),
            ("NH Black", lambda d: (d.reth4 == "NH Black").astype(float)), ("Income below poverty", lambda d: (d.pir < 1).astype(float).where(d.pir.notna())),
            ("Household food insecure", lambda d: d.food_insecure), ("Very low food security", lambda d: (d.fs4.astype(str) == "very low").astype(float).where(d.fs4.notna())),
            ("WIC", lambda d: d.wic), ("Insured", lambda d: d.insured)]
def wpct(v, w): m = v.notna(); return round(100 * float(np.sum(v[m] * w[m]) / np.sum(w[m])), 1)
rows, balance = [], []
for lab, terms in SPECS.items():
    XR = pd.get_dummies(E[terms].astype(str), drop_first=True, dtype=float); XR["male"] = E.male.values; XR.insert(0, "c", 1.0)
    br, _ = svy_logit(XR.values, E.has_lab.values, E.w_mec.values, E.strata.values, E.psu.values)
    E["p"] = expit(XR.values @ br); L = E[E.has_lab == 1][["SEQN", "p", "w_mec"]].copy(); L["w_ipw"] = L.w_mec / L.p
    Mi = M.merge(L[["SEQN", "w_ipw"]], on="SEQN", how="left")
    ti, *_ = fit(Mi, C, w="w_ipw")
    rows.append({"response model": lab, "p_range": f"{L.p.min():.2f}-{L.p.max():.2f}", "max_to_median_weight_ratio": round(float((1 / L.p).max() / (1 / L.p).median()), 2),
                 "kish_eff_n": int(L.w_ipw.sum() ** 2 / (L.w_ipw ** 2).sum()), "n_model_C": len(Mi), "OR_food_insecurity": f2(ti, "food_insecure")})
    Lf = E[E.has_lab == 1].merge(L[["SEQN", "w_ipw"]], on="SEQN")
    for vl, f in bal_vars:
        balance.append({"response model": lab, "characteristic": vl, "all_examined": wpct(f(E), E.w_mec), "with_blood_exam_weight": wpct(f(Lf), Lf.w_mec),
                        "with_blood_ipw": wpct(f(Lf), Lf.w_ipw)})
t0, *_ = fit(M, C)
OUT["ipw_fs"] = {"exam_weight_OR": f2(t0, "food_insecure"), "models": rows, "balance": balance,
                 "fs_missing_examined": int(E.food_insecure.isna().sum())}
print(pd.DataFrame(rows).to_string(index=False)); print(pd.DataFrame(balance).to_string(index=False))

# ------------------------------------------------ M4. exclude children examined at >=72 months
from survey import svy_mean
Dx = D[D.exam_ge72 != 1]; Mx = M[M.exam_ge72 != 1]
tx, *_ = fit(Mx, C)
p, se, _ = svy_mean(Dx.ID, Dx.w, Dx.strata, Dx.psu); q = tq()
s3 = Dx[Dx.age_grp == "3-5y"]; p3, se3, _ = svy_mean(s3.ID, s3.w, s3.strata, s3.psu)
OUT["exclude_ge72"] = {"n_ge72_analytic": int((D.exam_ge72 == 1).sum()), "cases_ge72": int(D.loc[D.exam_ge72 == 1, "ID"].sum()),
                       "n_ge72_model_C": int((M.exam_ge72 == 1).sum()), "n_model_C": len(Mx), "OR": f2(tx, "food_insecure"),
                       "prev_all": f"{100*p:.1f} ({100*(p-q*se):.1f}-{100*(p+q*se):.1f})",
                       "prev_36_71": f"{100*p3:.1f} ({100*(p3-q*se3):.1f}-{100*(p3+q*se3):.1f})",
                       "age_source_counts": D.age_src.value_counts().to_dict(),
                       "age_source_2017_20": D[D.cycle == "2017-20"].age_src.value_counts().to_dict()}
print(OUT["exclude_ge72"])

# ------------------------------------------------ M5. screening under alternative definitions
S = M.copy(); S["toddler"] = (S.age_m < 36).astype(float); S["poor"] = (S.pir < 1).astype(float)
full = pd.read_csv("data/design_psus.csv"); full = full[full.cycle.isin(S.cycle.unique())]
by_h = full.groupby("strata").psu.apply(list)
rng = np.random.default_rng(42); MULT = []
for r in range(500):
    m = {}
    for h, ps in by_h.items():
        nh = len(ps)
        for p_ in ps: m[p_] = 0.0
        for p_ in rng.choice(ps, size=nh - 1, replace=True): m[p_] += nh / (nh - 1)
    MULT.append(m)
RULES = {"Household food insecurity": lambda d: d.food_insecure.values, "Income below poverty": lambda d: d.poor.values,
         "Age 12-35 months": lambda d: d.toddler.values, "Age 12-35 months, then food insecurity": lambda d: 2 * d.toddler.values + d.food_insecure.values}
def meas(df, w, y):
    out = {k: {"cap25": capture(f(df), w, y, 0.25), "cap35": capture(f(df), w, y, 0.35)} for k, f in RULES.items()}
    return out
CON = [("Household food insecurity", None), ("Age 12-35 months", "Household food insecurity"), ("Age 12-35 months, then food insecurity", "Age 12-35 months")]
alt = {}
for lab, y in [("WHO age-specific ferritin cutoffs (main)", "ID"), ("Ferritin <=20 ug/L (AAP 2026)", "ID20"), ("Total body iron <0 mg/kg", "ID_tbi")]:
    d = S.dropna(subset=[y]).copy(); est = meas(d, d.w.values, d[y].values); reps = []
    for m in MULT:
        mu = d.psu.map(m).values; k = mu > 0; d2 = d[k]; reps.append(meas(d2, d2.w.values * mu[k], d2[y].values))
    tab = []
    for rule in RULES:
        row = {"rule": rule}
        for c in ["cap25", "cap35"]:
            v = np.array([r[rule][c] for r in reps]); row[c] = f"{100*est[rule][c]:.1f} ({100*np.percentile(v,2.5):.1f}-{100*np.percentile(v,97.5):.1f})"
        tab.append(row)
    con = []
    for a, b_ in CON:
        for c in ["cap25"]:
            ref = (lambda r: float(c[-2:]) / 100) if b_ is None else (lambda r, b_=b_: r[b_][c])
            v = np.array([r[a][c] - ref(r) for r in reps]); e = est[a][c] - ref(est)
            con.append({"contrast": f"{a} minus {'random selection' if b_ is None else b_}", "capacity": "25%",
                        "difference": f"{100*e:+.1f} ({100*np.percentile(v,2.5):+.1f} to {100*np.percentile(v,97.5):+.1f})"})
    w = d.w.values; yy = d[y].values
    alt[lab] = {"n": len(d), "cases": int(yy.sum()), "prevalence": round(100 * float(np.sum(w * yy) / w.sum()), 1), "table": tab, "contrasts": con}
    print("\n==", lab, alt[lab]["n"], alt[lab]["cases"], alt[lab]["prevalence"]); print(pd.DataFrame(tab).to_string(index=False)); print(pd.DataFrame(con).to_string(index=False))
OUT["screening_alt_definitions"] = alt
json.dump(OUT, open("results/revision4.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
