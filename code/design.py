"""Full NHANES design structure (every stratum and PSU in each cycle, from the complete DEMO files, in order of first
appearance) for full-design domain variance estimation and Rao-Wu bootstrap replicates. Writes data/design_psus.csv."""
import pandas as pd
CY = {"2005-06": "DEMO_D", "2007-08": "DEMO_E", "2009-10": "DEMO_F", "2015-16": "DEMO_I", "2017-20": "P_DEMO", "2021-23": "DEMO_L"}
rows = []
for c, f in CY.items():
    x = pd.read_sas(f"raw/{f}.xpt", format="xport")
    s = c + "_" + x.SDMVSTRA.astype(int).astype(str); p = s + "_" + x.SDMVPSU.astype(int).astype(str)
    rows.append(pd.DataFrame({"cycle": c, "strata": s, "psu": p}).drop_duplicates())
D = pd.concat(rows).reset_index(drop=True)
D.to_csv("data/design_psus.csv", index=False)
print(f"design: {len(D)} PSUs in {D.strata.nunique()} strata")
