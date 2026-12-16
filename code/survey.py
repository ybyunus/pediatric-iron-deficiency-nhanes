"""Design-based (Taylor linearization) estimation for NHANES: stratified, clustered, weighted.

Domain estimation: analyses run on a subset of children (a domain). Variance is computed over the FULL
NHANES design of the cycles involved: every PSU of every stratum in those cycles enters the variance
with its score total (zero if no domain member falls in it), as in R's survey::subset().
Degrees of freedom = number of PSUs - number of strata in those cycles; CIs use t(df) critical values.
"""
import numpy as np, pandas as pd
from scipy.special import expit
from scipy.stats import norm, t as tdist

_DESIGN = pd.read_csv("data/design_psus.csv")
LAST_DF = None

def design_df(strata):
    cyc = pd.Series(pd.Series(strata).astype(str).str.split("_").str[0].unique())
    d = _DESIGN[_DESIGN.cycle.isin(cyc)]
    return d.psu.nunique() - d.strata.nunique()

def tq(df=None):
    """Two-sided 95% t critical value for the design df of the last estimate (or a given df)."""
    return tdist.ppf(0.975, df if df is not None else LAST_DF)

def _meat(scores, strata, psu):
    """Between-PSU variance of PSU score totals within strata (with-replacement), over the full design."""
    global LAST_DF
    scores = np.asarray(scores, float); k = scores.shape[1]
    strata = pd.Series(np.asarray(strata)).astype(str); psu = pd.Series(np.asarray(psu)).astype(str)
    cyc = strata.str.split("_").str[0].unique()
    full = _DESIGN[_DESIGN.cycle.isin(cyc)]
    df = pd.DataFrame(scores); df["c"] = psu.values
    tot = df.groupby("c").sum()
    tot = tot.reindex(full.psu.values, fill_value=0.0)              # zero totals for PSUs with no domain members
    tot.index = pd.MultiIndex.from_arrays([full.strata.values, full.psu.values])
    B = np.zeros((k, k))
    for h, g in tot.groupby(level=0):
        n = len(g)
        if n < 2: continue
        x = g.values - g.values.mean(0)
        B += n / (n - 1) * x.T @ x
    LAST_DF = full.psu.nunique() - full.strata.nunique()
    return B

def svy_mean(y, w, strata, psu):
    y = np.asarray(y, float); w = np.asarray(w, float)
    strata = np.asarray(strata); psu = np.asarray(psu)
    m = np.isfinite(y); y, w, strata, psu = y[m], w[m], strata[m], psu[m]
    p = np.sum(w * y) / np.sum(w)
    sc = (w * (y - p) / np.sum(w)).reshape(-1, 1)
    se = np.sqrt(_meat(sc, strata, psu)[0, 0])
    return p, se, int(m.sum())

def svy_logit(X, y, w, strata, psu, iters=50):
    X = np.asarray(X, float); y = np.asarray(y, float); w = np.asarray(w, float)
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        p = expit(X @ beta)
        g = X.T @ (w * (y - p)); H = (X * (w * p * (1 - p))[:, None]).T @ X
        step = np.linalg.solve(H, g); beta += step
        if np.max(np.abs(step)) < 1e-10: break
    p = expit(X @ beta); H = (X * (w * p * (1 - p))[:, None]).T @ X
    Hinv = np.linalg.inv(H)
    B = _meat(X * (w * (y - p))[:, None], strata, psu)
    V = Hinv @ B @ Hinv
    return beta, V

def or_table(names, beta, V, df=None):
    se = np.sqrt(np.diag(V)); z = beta / se; q = tq(df)
    d = df if df is not None else LAST_DF
    return pd.DataFrame({"term": names, "OR": np.exp(beta), "lo95": np.exp(beta - q * se),
                         "hi95": np.exp(beta + q * se), "se": se, "p": 2 * tdist.sf(np.abs(z), d), "df": d})
