"""Day-1 24-h recall dietary iron pathways for the analytic sample."""
import pandas as pd, numpy as np
RAW = "raw"
CYC = {"2005-06": "_D", "2007-08": "_E", "2009-10": "_F", "2015-16": "_I", "2017-20": "P_", "2021-23": "_L"}
A = pd.read_csv("data/nhanes_analytic.csv"); ids = set(A.SEQN)
out = []
for cyc, s in CYC.items():
    nm = lambda b: (s + b) if s == "P_" else (b + s)
    tot = pd.read_sas(f"{RAW}/{nm('DR1TOT')}.xpt", format="xport")
    tot = tot.rename(columns={"WTDRD1PP": "WTDRD1"})
    tot = tot[tot.SEQN.isin(ids)][["SEQN", "WTDRD1", "DR1DRSTZ", "DRABF", "DR1TKCAL", "DR1TIRON", "DR1TCALC", "DR1TVC"]]
    it = pd.read_sas(f"{RAW}/{nm('DR1IFF')}.xpt", format="xport", chunksize=200000)
    parts = []
    for ch in it:
        ch = ch[ch.SEQN.isin(ids)][["SEQN", "DR1IFDCD", "DR1IGRMS", "DR1IIRON"]]
        parts.append(ch)
    f = pd.concat(parts); code = f.DR1IFDCD.astype("Int64").astype(str)
    f["milk_g"] = np.where(code.str[:3].isin(["111", "115"]), f.DR1IGRMS, 0)          # fluid & flavored cow's milk
    f["formula"] = code.str[:3].eq("117").astype(int)                                     # infant/toddler formula
    f["formula_fe"] = np.where(code.str[:3].eq("117"), f.DR1IIRON, 0)
    f["cereal_fe"] = np.where(code.str[:2].eq("57"), f.DR1IIRON, 0)                       # FNDDS 57: cereals not cooked or NS as to cooked (RTE, infant); fortification not identified
    f["meat_g"] = np.where(code.str[:1].eq("2"), f.DR1IGRMS, 0)                          # meat, poultry, fish
    g = f.groupby("SEQN").agg(milk_g=("milk_g", "sum"), formula_any=("formula", "max"), formula_fe=("formula_fe", "sum"),
                               cereal_fe=("cereal_fe", "sum"), meat_g=("meat_g", "sum"))
    t = tot.merge(g, on="SEQN", how="left"); t["cycle"] = cyc; out.append(t)
d = pd.concat(out)
d = d[d.DR1DRSTZ.isin([1, 4])]                                                           # reliable recalls (4 = breastfed)
d["breastfed_day1"] = (d.DRABF == 1).astype(int)
d.to_csv("data/diet_day1.csv", index=False)
print(len(d), "children with reliable day-1 recall of", len(ids))
print(d.describe().T[["mean", "50%"]].round(2))
