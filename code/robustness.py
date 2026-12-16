"""Reviewer-requested robustness analyses (supplement)."""
import sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "code"); from survey import svy_logit, or_table, svy_mean, tq
from scipy.special import expit
from scipy.stats import norm
RNG = np.random.default_rng(11)
OUT = {}
ALL = pd.read_csv("data/nhanes_kids_1to5_all.csv")
A = pd.read_csv("data/nhanes_analytic.csv")
REF = ["age_grp_3-5y", "reth4_NH White", "pir_grp_>=3.50", "cycle_2017-20"]
def design(df, terms):
    d = df.copy()
    for t in ["age_grp", "reth4", "pir_grp", "cycle"]:
        if t in d: d[t] = d[t].astype(str)
    X = pd.get_dummies(d[terms], dtype=float).drop(columns=REF, errors="ignore")
    for t in ["age_grp", "reth4", "pir_grp", "cycle"]:
        cols = [c for c in X if c.startswith(t + "_")]
        if cols and np.allclose(X[cols].sum(1), 1): X = X.drop(columns=cols[0])
    X = X.loc[:, X.std() > 0]; X.insert(0, "Intercept", 1.0); return X
def fit(df, terms, y="ID", w="w"):
    cc = df.dropna(subset=terms + [y, w]).reset_index(drop=True)
    X = design(cc, terms); b, V = svy_logit(X.values, cc[y].values, cc[w].values, cc.strata.values, cc.psu.values)
    return cc, X, b, V
fmt = lambda e, l, h, d=2: f"{e:.{d}f} ({l:.{d}f}-{h:.{d}f})"
C = ["age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured", "food_insecure"]

# S1. Included vs excluded (examined children 12-71 mo, weighted by MEC weight)
ALL["included"] = ALL.SEQN.isin(A.SEQN).astype(int)
E = ALL[ALL.w_mec > 0].copy(); wcol = "w_mec"
E["group"] = np.select([E.included == 1, E.LBXFER.isna() | E.LBXHGB.isna()], ["included", "no_blood"], "crp_gt5")
rows = []
for lab, f in [("Age 12-35 months", lambda d: (d.age_grp != "3-5y").astype(float)), ("Male", lambda d: d.male.astype(float)),
               ("Hispanic", lambda d: (d.reth4 == "Hispanic").astype(float)), ("Non-Hispanic Black", lambda d: (d.reth4 == "NH Black").astype(float)),
               ("Income below poverty", lambda d: (d.pir < 1).astype(float).where(d.pir.notna())), ("Household food insecurity (2005-2020)", lambda d: d.food_insecure),
               ("WIC", lambda d: d.wic), ("Insured", lambda d: d.insured)]:
    r = {"characteristic": lab}
    for g in ["included", "no_blood", "crp_gt5"]:
        s = E[E.group == g]; p, se, n = svy_mean(f(s), s[wcol], s.strata, s.psu); r[g] = round(100 * p, 1)
    rows.append(r)
S1 = pd.DataFrame(rows)
for g in ["included", "no_blood", "crp_gt5"]: S1["n_" + g] = int((E.group == g).sum())
# share lacking blood results by age group and food security (weighted)
OUT["missing_blood_by"] = {}
E["noblood"] = (E.group == "no_blood").astype(float)
for lab, sub in [("12-23 mo", E.age_grp == "1y"), ("24-35 mo", E.age_grp == "2y"), ("36-71 mo", E.age_grp == "3-5y"),
                 ("food secure", E.food_insecure == 0), ("food insecure", E.food_insecure == 1)]:
    s = E[sub]; OUT["missing_blood_by"][lab] = round(100 * svy_mean(s.noblood, s.w_mec, s.strata, s.psu)[0], 1)
OUT["missing_blood_overall_unweighted"] = round(100 * E.noblood.mean(), 1)
OUT["S1"] = S1
print(S1.to_string(index=False))

# S2. Adjusted prevalence (predictive margins) and prevalence ratio/difference for food insecurity, Model C
cc, X, b, V = fit(A, C)
draws = RNG.multivariate_normal(b, V, 4000)
X1, X0 = X.copy(), X.copy(); X1["food_insecure"] = 1; X0["food_insecure"] = 0
w = cc.w.values / cc.w.sum()
p1 = expit(draws @ X1.values.T) @ w; p0 = expit(draws @ X0.values.T) @ w
pe1 = float(expit(X1.values @ b) @ w); pe0 = float(expit(X0.values @ b) @ w)
q = lambda x: np.percentile(x, [2.5, 97.5])
OUT["S2"] = {"adj_prev_FI": fmt(100*pe1, *(100*q(p1)), 1), "adj_prev_FS": fmt(100*pe0, *(100*q(p0)), 1),
             "PR": fmt(pe1/pe0, *q(p1/p0)), "PD_pct_points": fmt(100*(pe1-pe0), *(100*q(p1-p0)), 1)}
print(OUT["S2"])

# S3. DAG-based adjustment sets
sets = {"Minimal confounder set (age, sex, race/ethnicity, income, cycle)": ["age_grp", "male", "reth4", "pir_grp", "cycle", "food_insecure"],
        "+ insurance (confounder or proxy)": ["age_grp", "male", "reth4", "pir_grp", "cycle", "insured", "food_insecure"],
        "+ WIC and insurance (Model C; WIC as possible mediator)": C,
        "Age, sex, race/ethnicity, cycle only (income omitted)": ["age_grp", "male", "reth4", "cycle", "food_insecure"]}
S3 = []
for k, t in sets.items():
    c2, X2, b2, V2 = fit(A, t); i = list(X2.columns).index("food_insecure"); se = np.sqrt(V2[i, i])
    S3.append({"adjustment set": k, "n": len(c2), "OR": fmt(np.exp(b2[i]), np.exp(b2[i]-tq()*se), np.exp(b2[i]+tq()*se))})
OUT["S3"] = pd.DataFrame(S3); print(OUT["S3"].to_string(index=False))

# S4. E-values (rare outcome: OR approximates RR)
def evalue(rr):
    rr = 1/rr if rr < 1 else rr
    return rr + np.sqrt(rr * (rr - 1))
pr_pt = pe1 / pe0; pr_hi = float(q(p1 / p0)[1])                     # E-values from the adjusted prevalence ratio
OUT["S4"] = {"PR": round(float(pr_pt), 3), "PR_upper": round(pr_hi, 3), "E_value_point": round(float(evalue(pr_pt)), 2),
             "E_value_CI_limit": round(float(evalue(pr_hi)), 2) if pr_hi < 1 else 1.0}
print(OUT["S4"])

# S5. Leave-one-cycle-out and period-stratified estimates
S5 = []
for cyc in sorted(A[A.food_insecure.notna()].cycle.unique()):
    c2, X2, b2, V2 = fit(A[A.cycle != cyc], C); j = list(X2.columns).index("food_insecure"); se = np.sqrt(V2[j, j])
    S5.append({"analysis": f"Excluding {cyc}", "n": len(c2), "OR": fmt(np.exp(b2[j]), np.exp(b2[j]-tq()*se), np.exp(b2[j]+tq()*se))})
for lab, cy in [("2005-2010 only", ["2005-06", "2007-08", "2009-10"]), ("2015-2020 only", ["2015-16", "2017-20"])]:
    c2, X2, b2, V2 = fit(A[A.cycle.isin(cy)], C); j = list(X2.columns).index("food_insecure"); se = np.sqrt(V2[j, j])
    S5.append({"analysis": lab, "n": len(c2), "OR": fmt(np.exp(b2[j]), np.exp(b2[j]-tq()*se), np.exp(b2[j]+tq()*se))})
OUT["S5"] = pd.DataFrame(S5); print(OUT["S5"].to_string(index=False))

# S6. Multiple imputation (20 imputations, chained equations incl. outcome, design and weight), Rubin's rules
from sklearn.experimental import enable_iterative_imputer  # noqa
from sklearn.impute import IterativeImputer
M = A[A.cycle != "2021-23"].reset_index(drop=True).copy(); M["agec"] = M.age_m; M["hisp"] = (M.reth4 == "Hispanic") * 1.0; M["blk"] = (M.reth4 == "NH Black") * 1.0; M["oth"] = (M.reth4 == "Other") * 1.0
cyc_d = pd.get_dummies(M.cycle, prefix="cy", dtype=float)
cols = ["agec", "male", "hisp", "blk", "oth", "pir", "food_insecure", "wic", "insured", "ID", "w"] + list(cyc_d.columns)
base = pd.concat([M, cyc_d], axis=1)[cols]
ests, vars_ = [], []
for m in range(20):
    imp = IterativeImputer(sample_posterior=True, random_state=m, max_iter=15, min_value=0, max_value=[np.inf]*5 + [5, 1, 1, 1, 1, np.inf] + [1]*cyc_d.shape[1])
    Z = pd.DataFrame(imp.fit_transform(base), columns=cols)
    rng = np.random.default_rng(100 + m)
    for c in ["food_insecure", "wic", "insured"]:          # binary: observed kept, missing drawn as Bernoulli(imputed probability)
        miss = base[c].isna().values
        Z.loc[miss, c] = rng.binomial(1, Z.loc[miss, c].clip(0, 1).values); Z.loc[~miss, c] = base.loc[~miss, c].values
    Mi = M.copy(); Mi[["pir", "food_insecure", "wic", "insured"]] = Z[["pir", "food_insecure", "wic", "insured"]].values
    Mi["pir_grp"] = pd.cut(Mi.pir, [-1, 0.999, 1.849, 3.499, 10], labels=["<1.00", "1.00-1.84", "1.85-3.49", ">=3.50"]).astype(str)
    c2, X2, b2, V2 = fit(Mi, C); j = list(X2.columns).index("food_insecure"); ests.append(b2[j]); vars_.append(V2[j, j])
qbar = np.mean(ests); W = np.mean(vars_); Bv = np.var(ests, ddof=1); T = W + (1 + 1/20) * Bv
from survey import LAST_DF as _unused
import survey as _sv
nu_com = _sv.LAST_DF; lam = (1 + 1/20) * Bv / T                                   # Barnard-Rubin df
nu_old = (20 - 1) / lam**2 if lam > 0 else np.inf; nu_obs = (nu_com + 1) / (nu_com + 3) * nu_com * (1 - lam)
nu = 1 / (1/nu_old + 1/nu_obs); q_mi = tq(nu)
OUT["S6"] = {"n": len(M), "OR_MI": fmt(np.exp(qbar), np.exp(qbar - q_mi*np.sqrt(T)), np.exp(qbar + q_mi*np.sqrt(T))),
             "fraction_missing_info": round(float(lam), 3), "df": round(float(nu), 1), "imputations": 20, "iterations": 15,
             "missing_pct": {c: round(100*float(M[c].isna().mean()), 1) for c in ["pir", "food_insecure", "wic", "insured"]}}
print(OUT["S6"])
json.dump({k: (v.to_dict("records") if isinstance(v, pd.DataFrame) else v) for k, v in OUT.items()}, open("results/robustness.json", "w"), indent=2)
