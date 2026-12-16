"""Build pooled NHANES analytic file: children 12-71 months with ferritin + hemoglobin."""
import pandas as pd, numpy as np, os
RAW = "raw"; OUT = "data"; os.makedirs(OUT, exist_ok=True)
CYCLES = {  # cycle: (suffix style, years, MEC weight var, crp file, crp var, crp unit factor to mg/L)
 "2005-06": ("_D", 2.0, "WTMEC2YR", "CRP", "LBXCRP", 10.0),
 "2007-08": ("_E", 2.0, "WTMEC2YR", "CRP", "LBXCRP", 10.0),
 "2009-10": ("_F", 2.0, "WTMEC2YR", "CRP", "LBXCRP", 10.0),
 "2015-16": ("_I", 2.0, "WTMEC2YR", "HSCRP", "LBXHSCRP", 1.0),
 "2017-20": ("P_", 3.2, "WTMECPRP", "HSCRP", "LBXHSCRP", 1.0),
 "2021-23": ("_L", 2.0, "WTMEC2YR", "HSCRP", "LBXHSCRP", 1.0),
}
TOTAL_YEARS = sum(v[1] for v in CYCLES.values())
def rd(base, suf):
    name = (suf + base) if suf == "P_" else (base + suf)
    return pd.read_sas(f"{RAW}/{name}.xpt", format="xport")
rows = []
for cyc, (suf, yrs, wvar, crpf, crpv, crpk) in CYCLES.items():
    demo = rd("DEMO", suf)
    # age in months at the examination: RIDAGEEX (2005-10), RIDEXAGM (2015-16, 2021-23);
    # 2017-20 releases only RIDAGEMN (age at screening, mostly suppressed after 24 months) -> filled below from years
    if "RIDEXAGM" in demo: age_m, src = demo["RIDEXAGM"], "exam"
    elif "RIDAGEEX" in demo: age_m, src = demo["RIDAGEEX"], "exam"
    else: age_m, src = demo["RIDAGEMN"], "screening"
    d = pd.DataFrame({"SEQN": demo.SEQN, "cycle": cyc, "age_m": age_m,
        "age_y": demo.RIDAGEYR, "male": (demo.RIAGENDR == 1).astype(int),
        "reth": demo.RIDRETH1, "pir": demo.INDFMPIR,
        "w": demo[wvar] * yrs / TOTAL_YEARS,
        "strata": cyc + "_" + demo.SDMVSTRA.astype(int).astype(str),
        "psu": cyc + "_" + demo.SDMVSTRA.astype(int).astype(str) + "_" + demo.SDMVPSU.astype(int).astype(str),
        "examined": demo.RIDSTATR == 2, "age_src": np.where(age_m.notna(), src, "years")})
    d = d[(d.age_y >= 1) & (d.age_y <= 5) & d.examined]
    fer = rd("FERTIN", suf)
    if "WTPH2YR" in fer: d = d.merge(fer[["SEQN", "WTPH2YR"]], on="SEQN", how="left")
    fer = fer[["SEQN", "LBXFER"]]
    tfr = rd("TFR", suf)[["SEQN", "LBXTFR"]]
    cbc = rd("CBC", suf)[["SEQN", "LBXHGB"]]
    crp = rd(crpf, suf)[["SEQN", crpv]].rename(columns={crpv: "crp"}); crp["crp"] *= crpk
    fsq = rd("FSQ", suf)
    # household food security scale (FSDHH) is not released for 2021-23, which has only the adult scale (FSDAD)
    fs = fsq["FSDHH"] if "FSDHH" in fsq else pd.Series(np.nan, index=fsq.index)
    wic = fsq["FSQ162"] if "FSQ162" in fsq else fsq["FSD162"]
    fsq = pd.DataFrame({"SEQN": fsq.SEQN, "fs_cat": fs, "fs_adult": fsq["FSDAD"], "wic": wic.map({1: 1, 2: 0})})
    hiq = rd("HIQ", suf)[["SEQN", "HIQ011"]]; hiq["insured"] = hiq.HIQ011.map({1: 1, 2: 0})
    # supplement use in the past 30 days and current anemia treatment (reverse-causation checks)
    if suf == "_D":
        ds = pd.read_sas("raw2/DSQ1_D.xpt", format="xport")[["SEQN", "DSD010"]]; ds["DSQTIRON"] = np.nan
    else:
        ds = pd.read_sas(f"raw2/{'P_DSQTOT' if suf == 'P_' else 'DSQTOT' + suf}.xpt", format="xport")[["SEQN", "DSD010", "DSQTIRON"]]
    ds["supp_any"] = ds.DSD010.map({1: 1, 2: 0})
    ds["supp_iron"] = np.where(ds.supp_any == 0, 0, np.where(ds.DSQTIRON.notna(), (ds.DSQTIRON > 0).astype(float), np.nan))
    mcq = pd.read_sas(f"raw2/{'P_MCQ' if suf == 'P_' else 'MCQ' + suf}.xpt", format="xport")[["SEQN", "MCQ053"]]
    mcq["anemia_tx"] = mcq.MCQ053.map({1: 1, 2: 0})
    for t in (fer, tfr, cbc, crp, fsq, hiq[["SEQN", "insured"]], ds[["SEQN", "supp_any", "supp_iron"]], mcq[["SEQN", "anemia_tx"]]):
        d = d.merge(t, on="SEQN", how="left")
    rows.append(d)
df = pd.concat(rows, ignore_index=True)
# 2021-23: CDC says use the phlebotomy weight for blood analytes
df["w_mec"] = df.w                                   # examination (MEC) weight, all cycles
ph = df.cycle.eq("2021-23")
df.loc[ph, "w"] = df.loc[ph, "WTPH2YR"].fillna(0) * 2.0 / TOTAL_YEARS
# Harmonize ferritin to the Roche Cobas e601 scale (CDC bridging equations, FERTIN_F and FERTIN_I notes)
e170 = np.where(df.cycle.isin(["2005-06", "2007-08"]), 10 ** (0.989 * np.log10(df.LBXFER) + 0.049), df.LBXFER)   # Hitachi 912 -> E170
df["fer_h"] = np.where(df.cycle.isin(["2005-06", "2007-08", "2009-10"]), 0.2243 + 1.079 * e170, df.LBXFER)        # E170 -> e601
# sTfR converted to the Flowers ELISA scale used by the Cook body-iron model (Flowers = 1.5 x Roche + 0.35; Pfeiffer 2007)
df["stfr_flowers"] = 1.5 * df.LBXTFR + 0.35
df["tbi"] = -(np.log10(df.stfr_flowers * 1000 / df.fer_h) - 2.8229) / 0.1207
# age in months: fill from years if missing
df["age_m_filled"] = df.age_m.isna()
df["age_m"] = df.age_m.fillna(df.age_y * 12 + 6)          # midpoint of the year of age; year-based groups are exact
# population: children aged 1-5 years at screening (the NHANES ferritin eligibility domain); exam age sets groups and cutoffs.
df["exam_ge72"] = df.age_m >= 72
df["age_grp"] = np.select([df.age_m < 24, df.age_m < 36], ["1y", "2y"], "3-5y")
assert df.SEQN.is_unique
df["reth4"] = df.reth.map({1: "Hispanic", 2: "Hispanic", 3: "NH White", 4: "NH Black", 5: "Other"})
df["poor"] = np.where(df.pir.isna(), np.nan, (df.pir < 1).astype(float))
df["pir_grp"] = pd.cut(df.pir, [-1, 0.999, 1.849, 3.499, 10], labels=["<1.00", "1.00-1.84", "1.85-3.49", ">=3.50"])
df["food_insecure"] = np.where(df.fs_cat.isna(), np.nan, df.fs_cat.isin([3, 4]).astype(float))          # household scale, 2005-2020
df["fi_adult"] = np.where(df.fs_adult.isna(), np.nan, df.fs_adult.isin([3, 4]).astype(float))           # adult scale, all six cycles
df["fs4"] = df.fs_cat.map({1: "high", 2: "marginal", 3: "low", 4: "very low"})
# outcomes
df["inflam"] = df.crp > 5                       # CRP not measured -> retained (flagged in crp_measured)
df["crp_measured"] = df.crp.notna().astype(float)
# WHO 2020 ferritin cutoffs: <12 ug/L under 5 years, <15 ug/L at 5 years
fcut = np.where(df.age_m < 60, 12.0, 15.0); df["fer_cut"] = fcut
df["ID"] = np.where(df.fer_h.isna(), np.nan, (df.fer_h < fcut).astype(float))
df["ID12"] = np.where(df.fer_h.isna(), np.nan, (df.fer_h < 12).astype(float))         # <12 at all ages (earlier definition)
df["ID_raw"] = np.where(df.LBXFER.isna(), np.nan, (df.LBXFER < fcut).astype(float))   # unharmonized, sensitivity
df["ID_tbi"] = np.where(df.tbi.isna(), np.nan, (df.tbi < 0).astype(float))
# WHO 2024 hemoglobin cutoffs: <10.5 g/dL at 6-23 months, <11.0 at 24-59 months, <11.5 at 5 years
hb_cut = np.select([df.age_m < 24, df.age_m < 60], [10.5, 11.0], 11.5)
df["anemia"] = np.where(df.LBXHGB.isna(), np.nan, (df.LBXHGB < hb_cut).astype(float))
hb_old = np.where(df.age_m < 60, 11.0, 11.5)
df["anemia_2011"] = np.where(df.LBXHGB.isna(), np.nan, (df.LBXHGB < hb_old).astype(float))
df["IDA"] = np.where(df.ID.isna() | df.anemia.isna(), np.nan, ((df.ID == 1) & (df.anemia == 1)).astype(float))
df.to_csv(f"{OUT}/nhanes_kids_1to5_all.csv", index=False)
an = df[df.LBXFER.notna() & df.LBXHGB.notna() & (df.w > 0)]
print("examined 12-71 mo:", len(df), "| with ferritin+Hb:", len(an), "| CRP>5 excluded:", int(an.inflam.sum()))
an = an[~an.inflam.fillna(False)]
an.to_csv(f"{OUT}/nhanes_analytic.csv", index=False)
print("analytic n:", len(an)); print(an.groupby("cycle").size())
print(an[["food_insecure","wic","insured","pir"]].isna().mean().round(3))
print("CRP not measured, retained:", int((an.crp_measured == 0).sum()))
