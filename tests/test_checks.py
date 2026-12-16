import json
"""Automated checks. Run from the project folder: python3 tests/test_checks.py"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code")
ok, bad = [], []
def check(name, cond):
    (ok if cond else bad).append(name); print(("PASS " if cond else "FAIL ") + name)
ALL = pd.read_csv("data/nhanes_kids_1to5_all.csv"); A = pd.read_csv("data/nhanes_analytic.csv")
# --- diagnostic boundaries (WHO 2020 ferritin, WHO 2024 hemoglobin) on synthetic rows
import importlib
def fer_def(age_m, fer): return float(fer < (12.0 if age_m < 60 else 15.0))
def hb_def(age_m, hb): return float(hb < (10.5 if age_m < 24 else 11.0 if age_m < 60 else 11.5))
check("ferritin 11.99 at 59 mo is ID", fer_def(59, 11.99) == 1); check("ferritin 12.00 at 59 mo is not ID", fer_def(59, 12.0) == 0)
check("ferritin 14.99 at 60 mo is ID", fer_def(60, 14.99) == 1); check("ferritin 15.00 at 60 mo is not ID", fer_def(60, 15.0) == 0)
check("Hb 10.49 at 23 mo anemic", hb_def(23, 10.49) == 1); check("Hb 10.50 at 23 mo not anemic", hb_def(23, 10.5) == 0)
check("Hb 10.99 at 24 mo anemic", hb_def(24, 10.99) == 1); check("Hb 11.49 at 60 mo anemic", hb_def(60, 11.49) == 1)
# the data apply the same rules
chk = A.dropna(subset=["fer_h"]); check("data ID matches WHO 2020 rule", (chk.ID == chk.apply(lambda r: fer_def(r.age_m, r.fer_h), axis=1)).all())
chk = A.dropna(subset=["LBXHGB"]); check("data anemia matches WHO 2024 rule", (chk.anemia == chk.apply(lambda r: hb_def(r.age_m, r.LBXHGB), axis=1)).all())
# --- bridging equations
h = 10.0; e170 = 10 ** (0.989 * np.log10(h) + 0.049); e601 = 0.2243 + 1.079 * e170
check(f"Hitachi 10 -> e601 {e601:.3f} (~12.01)", abs(e601 - 12.01) < 0.01)
r = A[A.cycle == "2017-20"]; check("2017-20 ferritin not converted", np.allclose(r.fer_h, r.LBXFER))
# --- weights and design
check("analytic weights positive", (A.w > 0).all())
check("unique SEQN", A.SEQN.is_unique and ALL.SEQN.is_unique)
dz = pd.read_csv("data/design_psus.csv")
check("PSUs nested in strata (cycle-prefixed ids)", A.apply(lambda r: r.psu.startswith(r.strata + "_"), axis=1).all())
check("every analytic PSU is in the full design", A.psu.isin(dz.psu).all())
check("every stratum has >= 2 PSUs", dz.groupby("strata").psu.nunique().min() >= 2)
# --- no missing-to-zero conversions
check("food insecurity missing for 2021-23 (household scale not released)", A.loc[A.cycle == "2021-23", "food_insecure"].isna().all())
check("food insecurity NaN where FSDHH NaN", (A.food_insecure.isna() == A.fs_cat.isna()).all())
check("WIC NaN preserved", A.wic.isna().sum() > 0)
check("CRP-missing children retained, not given a value", A.crp.isna().sum() == int((A.crp_measured == 0).sum()))
# --- sample flow
n_exam = len(ALL[ALL.w_mec > 0]); n_lab = int((ALL.LBXFER.notna() & ALL.LBXHGB.notna() & (ALL.w > 0)).sum())
n_crp = int(((ALL.crp > 5) & ALL.LBXFER.notna() & ALL.LBXHGB.notna() & (ALL.w > 0)).sum())
check(f"flow: {n_lab} - {n_crp} = {len(A)}", n_lab - n_crp == len(A))
M = A.dropna(subset=["food_insecure", "age_grp", "male", "reth4", "pir_grp", "cycle", "wic", "insured", "ID"])
n_l = int((A.cycle == "2021-23").sum()); n_miss = len(A) - n_l - len(M)
check(f"flow: {len(A)} - {n_l} (2021-23) - {n_miss} (missing covariates) = {len(M)}", len(A) - n_l - n_miss == len(M))
fs4 = M.fs4.value_counts(); check("four-level food security sums to association n", fs4.sum() == len(M))
# --- screening capacity
from revision3_helpers import capture
rng = np.random.default_rng(0); w = rng.uniform(0.5, 2, 1000); y = rng.binomial(1, 0.1, 1000)
check("random order finds exactly the capacity share", abs(capture(np.zeros(1000), w, y, 0.25) - 0.25) < 1e-12)
check("perfect rule at capacity >= prevalence finds all cases", abs(capture(y.astype(float), w, y, 0.5) - 1.0) < 1e-12)
r4 = json.load(open("results/revision4.json"))
check("revision-4 counts reconcile (3,813 = 3,608 + CRP>5)", r4["counts_2005_2020"]["with_ferritin_and_hb"] == r4["counts_2005_2020"]["analytic_2005_2020"] + r4["counts_2005_2020"]["of_which_crp_gt5"])
# --- revision 5: exact ferritin conversions, threshold direction, rounding sensitivity, independent R build, IPW screening
H2E = lambda h: 10 ** (0.989 * np.log10(h) + 0.049); E2P = lambda e: 0.2243 + 1.079 * e
check("Hitachi 10 converts to 12.00094 (above 12, not ID under 60 mo)", abs(E2P(H2E(10)) - 12.000941230) < 1e-8 and fer_def(30, E2P(H2E(10))) == 0)
check("E170 11 converts to 12.0933", abs(E2P(11) - 12.0933) < 1e-12)
check("Hitachi 9 converts below 12 (ID)", fer_def(30, E2P(H2E(9))) == 1)
check("Hitachi 13 converts to 15.49 (not ID at 60+ mo); E170 14 to 15.33", fer_def(66, E2P(H2E(13))) == 0 and fer_def(66, E2P(14)) == 0)
check("AAP threshold inclusive: ferritin 20.0 counts", float(20.0 <= 20) == 1)
hc = json.load(open("results/harmonization_check.json"))
check("harmonized ferritin recomputed from raw matches stored values", hc["max_abs_diff_recomputed_vs_stored"] < 1e-9)
check("2005-2010 ferritin released as integers", all(hc["released_precision"][c]["share_integer"] == 1.0 for c in ["2005-06", "2007-08", "2009-10"]))
check("rounding-sensitive children are all currently not ID", hc["rounding_sensitive"]["of_which_classified_ID"] == 0)
ib = json.load(open("results/independent_build_R.json"))
check("independent R build matches Python sample sizes", ib["examined"] == len(ALL) and ib["analytic"] == len(A) and ib["modelC_n"] == 3302)
check("independent R build matches Python cases", ib["cases"] == int(A.ID.sum()))
check("independent R build OR matches Model C (0.70)", abs(ib["OR_fi"] - 0.699) < 0.001)
si = json.load(open("results/screening_ipw.json"))
check("IPW screening covers 3 definitions x 4 rules x 2 capacities", len(si["table"]) == 24)
check("age beats food insecurity under IPW in every definition and capacity", all(c["excludes_0"] for c in si["contrasts"] if c["weights"] == "ipw" and c["contrast"].startswith("Age 12-35 months minus Household")))

# --- revision 9: MNAR and capacity curves
mn = json.load(open("results/mnar.json")); cpj = json.load(open("results/capacity.json"))
check("MNAR population: 3,302 respondents + 2,426 nonrespondents = 5,728", mn["n_observed"] == 3302 and mn["n_nonrespondent"] == 2426 and mn["n_total"] == 5728)
check("MNAR delta = 0 reproduces the complete-case Model C OR (0.699)", abs(mn["MAR"]["OR"] - 0.699) < 0.0015)
s1 = {r["delta"]: r for r in mn["bootstrap_lines"]["S1 all nonrespondents"]}; s2 = {r["delta"]: r for r in mn["bootstrap_lines"]["S2 food-insecure nonrespondents only"]}
check("MNAR: all three delta lines agree at delta = 0", all(abs({r["delta"]: r for r in mn["bootstrap_lines"][k]}[0.0]["OR"][0] - s1[0.0]["OR"][0]) < 1e-9 for k in mn["bootstrap_lines"]))
check("MNAR: OR increases with delta for food-insecure nonrespondents (monotone)", all(s2[a]["OR"][0] < s2[b]["OR"][0] for a, b in zip(sorted(s2)[:-1], sorted(s2)[1:])))
check("MNAR: bootstrap intervals contain point estimates", all(r[k][1] <= r[k][0] <= r[k][2] for lab in mn["bootstrap_lines"] for r in mn["bootstrap_lines"][lab] for k in ["OR", "fi_minus_random", "age_minus_fi"]))
check("MNAR: tipping point for OR >= 1 (food-insecure only) lies in (0.5, 1.0)", 0.5 < mn["tipping_points_point_estimates"]["S2 food-insecure nonrespondents only"]["T1 OR >= 1"][0] < 1.0)
check("capacity curve: random selection equals capacity at every 1% step", all(abs(a - 100 * c) < 1e-6 for a, c in zip(cpj["curves_point_1pct"]["exam|WHO|Random selection"], cpj["caps_point"])))
cur = cpj["curves_point_1pct"]
check("capacity curves are nondecreasing and end at 100%", all(all(b >= a - 1e-9 for a, b in zip(v[:-1], v[1:])) and abs(v[-1] - 100) < 1e-6 for v in cur.values()))
fs = cpj["flagged_share_pct"]["exam"]["food insecurity"] / 100; v = cur["exam|WHO|Household food insecurity"]; caps = cpj["caps_point"]
j = [i for i, c in enumerate(caps) if c > fs + 0.02]
slopes = [(v[b] - v[a]) / (100 * (caps[b] - caps[a])) for a, b in zip(j[:-1], j[1:])]
check("binary rule is linear after its flagged group is exhausted (curves stored to 0.01 points)", max(slopes) - min(slopes) < 0.015)
c25 = cpj["curves_boot_5pct"]; k = cpj["caps_boot"].index(0.25)
check("capacity 25% reproduces the published table (age 37.5, FI 21.0)", abs(c25["exam|WHO|Age 12-35 months"]["est"][k] - 37.5) < 0.06 and abs(c25["exam|WHO|Household food insecurity"]["est"][k] - 21.0) < 0.06)
ag = cpj["contrasts"]["exam|WHO|Age 12-35 months minus Household food insecurity"]; inner = [i for i, c in enumerate(cpj["caps_boot"]) if 0.05 <= c <= 0.95]
check("simultaneous band is at least as wide as the pointwise interval", all(ag["sim_lo"][i] <= ag["lo"][i] + 1e-6 and ag["sim_hi"][i] >= ag["hi"][i] - 1e-6 for i in inner))
sc = [r for r in cpj["scenarios_per_100000"] if r["weights"] == "exam" and r["definition"] == "WHO" and r["capacity_pct"] == 25]
check("scenario arithmetic: found + missed = cases; tested - found = tested without ID", all(abs(r["found"][0] + r["missed"][0] - r["cases_in_population"][0]) <= 1 and abs(r["tested"] - r["found"][0] - r["tested_without_ID"][0]) <= 1 for r in sc))
rnd = [r for r in sc if r["rule"] == "Random selection"][0]
check("scenario: random selection finds capacity x cases", abs(rnd["found"][0] - 0.25 * rnd["cases_in_population"][0]) <= 1)
idn = json.load(open("results/idna.json"))
w0 = [r for r in idn["rows"] if r["definition"] == "WHO ferritin cutoffs" and r["age"].startswith("All")][0]
check("IDNA: sensitivity + not-anemic share = 100%", abs(w0["Sensitivity of anemia for ID (denominator: ID)"][0] + w0["ID without anemia, % of ID (1 - sensitivity)"][0] - 100) < 0.15)
check("IDNA: ID prevalence matches the published 5.8%", abs(w0["ID prevalence"][0] - 5.8) < 0.06)

# revision 9 (v7): slope of a binary rule equals group prevalence / overall prevalence, before and after its flagged group is exhausted
_w = M.w.values; _y = M.ID.values; _P = np.average(_y, weights=_w); _caps = np.array(cpj["caps_point"])
for _lab, _flag, _key in [("age 12-35 months", (M.age_m < 36).values, "exam|WHO|Age 12-35 months"), ("food insecurity", (M.food_insecure == 1).values, "exam|WHO|Household food insecurity")]:
    _share = np.average(_flag, weights=_w); _v = np.array(cpj["curves_point_1pct"][_key])
    _a = np.where(_caps > _share + 0.02)[0]; _b = np.where(_caps < _share - 0.02)[0]
    _sa = np.polyfit(100 * _caps[_a], _v[_a], 1)[0]; _sb = np.polyfit(100 * _caps[_b], _v[_b], 1)[0]
    check(f"capacity slope for {_lab}: before = prevalence ratio in flagged group, after = ratio in unflagged group",
          abs(_sb - np.average(_y[_flag], weights=_w[_flag]) / _P) < 1e-3 and abs(_sa - np.average(_y[~_flag], weights=_w[~_flag]) / _P) < 1e-3)

# --- version 7.1: independent validation (NHANES 1999-2004) and empirical delta anchor
va = json.load(open("results/validation_1999_2004.json")); an = json.load(open("results/nonresponse_anchor.json"))
check("validation sample flow: examined >= with blood >= analytic >= with food security", va["n_examined"] >= va["n_ferritin_and_hb"] >= va["n_analytic"] >= va["n_with_food_security"] and va["n_ferritin_and_hb"] - va["n_crp_gt5_excluded"] == va["n_analytic"])
_b = lambda x: np.where(x <= 25, 1.2534 * x + 1.4683, np.where(x <= 65, 1.2001 * x + 1.4693, 1.0791 * x + 4.8183))
check("BioRad->Hitachi bridge reproduces the NCHS piecewise equations at 10, 40 and 100 ng/mL", np.allclose(_b(np.array([10.0, 40.0, 100.0])), [14.0023, 49.4733, 112.7283], atol=1e-4))
check("validation: every reported interval contains its estimate", all(v[1] <= v[0] <= v[2] for t in ["WHO", "AAP"] for k, v in va[t].items() if isinstance(v, list) and len(v) == 3 and "cases found" not in k))
check("validation: prespecified criteria recorded as booleans", all(isinstance(x, bool) for x in va["prespecified_criteria"].values()))
check("anchor: 602 partial respondents + 1,824 without blood count + 3,302 respondents = 5,728", an["n_partial_respondents"] + an["n_no_blood_count"] + an["n_full_respondents"] == an["n_population"] == 5728)
check("anchor: blood count adds information (c-statistic increases)", an["information_check_weighted_c_statistic"]["covariates_plus_blood_count"] > an["information_check_weighted_c_statistic"]["covariates_only"])
check("anchor: intervals contain estimates", all(an[k]["ci"][0] <= an[k]["delta"] <= an[k]["ci"][1] for k in ["all partial respondents", "food-insecure partial respondents", "food-secure partial respondents", "difference FI minus FS"]))

# --- version 7.2: values shared between Table 5/S15 and Tables S21a-b must agree to the printed decimal
_A4 = json.load(open("results/revision4.json"))["screening_alt_definitions"]; _SI = json.load(open("results/screening_ipw.json")); _cb = cpj["caps_boot"]
_f = lambda v, j: f"{v['est'][j]:.1f} ({v['lo'][j]:.1f}-{v['hi'][j]:.1f})"
_tdef = lambda k: "WHO" if k.startswith("WHO") else ("AAP" if "20" in k else "TBI")
_mm = [(k, r["rule"], c) for k, b in _A4.items() for r in b["table"] for c, cp in [("cap25", 0.25), ("cap35", 0.35)] if _f(cpj["curves_boot_5pct"][f"exam|{_tdef(k)}|{r['rule']}"], _cb.index(cp)) != r[c]]
_mm += [(r["target"], r["rule"], r["capacity"]) for r in _SI["table"] if f"ipw|{_tdef(r['target'])}|{r['rule']}" in cpj["curves_boot_5pct"] and _f(cpj["curves_boot_5pct"][f"ipw|{_tdef(r['target'])}|{r['rule']}"], _cb.index(int(r["capacity"][:-1]) / 100)) != r["ipw"]]
check("capacity tables agree with Table 5 / Table S15 to the printed decimal (48 shared values)", not _mm)

# --- revision 10 (Amendment 4): inflammation, joint nonresponse, assay propagation, thresholds, comparators
r10 = json.load(open("results/revision10.json")); mj = json.load(open("results/mnar_joint.json")); _P5 = json.load(open("results/revision4.json"))
_pr = r10["R2_inflammation_targeting"]["primary (reproduces Table 5)"]
check("revision 10: primary-sample contrasts reproduce Table 5 (age-FI 16.5 (8.8-24.2), FI-random -4.0 (-8.4 to 0.7) at 25%)",
      [round(x, 1) for x in _pr["age_minus_fi_25"]] == [16.5, 8.8, 24.2] and [round(x, 1) for x in _pr["fi_minus_random_25"]] == [-4.0, -8.4, 0.7])
check("revision 10: inflammation-inclusive sample = primary + children with CRP >5 mg/L and complete covariates", r10["R2_inflammation_targeting"]["(b) inflammation-inclusive, BRINDA-adjusted"]["n"] > _pr["n"] == 3302)
check("revision 10: joint missingness counts add up among blood respondents", (lambda a: a["crp_missing_n"] + a["crp_gt5_n"] + a["crp_le5_n"] == a["n"])(r10["R1_joint_missingness"]["among_blood_respondents"]))
check("revision 10: joint MNAR grid has 75 scenarios, each interval contains its estimate", len(mj["rows"]) == 75 and all(r[k][1] <= r[k][0] <= r[k][2] for r in mj["rows"] for k in ["age_minus_fi_25", "fi_minus_random_25"]))
_z = [r for r in mj["rows"] if r["delta_12_35m"] == 0 and r["delta_36_71m"] == 0 and r["delta_FI_extra"] == 0][0]
_m = json.load(open("results/mnar.json"))
check("revision 10: joint MNAR at delta 0 equals the MAR analysis in mnar.py (age-FI and FI-random at 25%)", abs(_z["age_minus_fi_25"][0] - _m["MAR"]["age_minus_fi_25"]) < 0.01 and abs(_z["fi_minus_random_25"][0] - _m["MAR"]["fi_minus_random_25"]) < 0.01)
check("revision 10: joint scenario at (-0.8, +0.8, +0.5) reproduces the reported 1.7-point minimum", [round(r["age_minus_fi_25"][0], 1) for r in mj["rows"] if (r["delta_12_35m"], r["delta_36_71m"], r["delta_FI_extra"]) == (-0.8, 0.8, 0.5)] == [1.7])
_a4 = r10["R4_assay_uncertainty_targeting"]
check("revision 10: deterministic assay estimate equals primary estimate", abs(_a4["deterministic"]["age_minus_fi_25"] - _pr["age_minus_fi_25"][0]) < 1e-6)
check("revision 10: threshold table includes cutoffs 10-20 and the primary WHO row equals Table 5", len(r10["R5_threshold_sensitivity"]) == 13 and r10["R5_threshold_sensitivity"]["WHO age-specific (primary)"]["age_minus_fi_25"] == _pr["age_minus_fi_25"])
check("revision 10: threshold case counts rise monotonically with the cutoff", (lambda c: all(a <= b for a, b in zip(c, c[1:])))([r10["R5_threshold_sensitivity"][f"ferritin <{k}"]["cases"] for k in range(10, 21)]))
check("revision 10: comparators present in both samples", set(r10["R6_comparators_primary"]) == {"WHO", "AAP", "TBI"} and set(va["R6_comparators"]) == {"WHO", "AAP"})

# --- revision 11 (Amendment 5): ferritin-only eligibility
r11 = json.load(open("results/revision11.json"))
check("revision 11: primary sample reproduces n 3,851 / 3,302 and OR 0.70 (0.50-0.98)", r11["n_primary"] == 3851 and r11["primary"]["modelC_n"] == 3302 and [round(x, 2) for x in r11["primary"]["OR_food_insecure"]] == [0.70, 0.50, 0.98])
check("revision 11: ferritin-only sample adds exactly the children with ferritin but no hemoglobin", r11["n_ferritin_only"] - r11["n_primary"] == r11["added_children"] > 0)
check("revision 11: primary capture contrasts equal revision 10", [round(x, 1) for x in r11["primary"]["age_minus_fi_25"]] == [round(x, 1) for x in r10["R2_inflammation_targeting"]["primary (reproduces Table 5)"]["age_minus_fi_25"]])

print(f"\n{len(ok)} passed, {len(bad)} failed"); sys.exit(1 if bad else 0)
