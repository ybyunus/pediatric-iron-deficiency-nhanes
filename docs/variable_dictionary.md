# Variable dictionary

NHANES source variables used, by cycle (same content as Supplementary Table S17).

| Construct | NHANES variable (file) | Cycles |
|---|---|---|
| Age (years; months at exam) | RIDAGEYR; RIDAGEEX (2005–10), RIDEXAGM (2015–16, 2021–23), RIDAGEMN (2017–20, <24 mo) | All |
| Sex; race and Hispanic origin | RIAGENDR; RIDRETH1 | All |
| Income-to-poverty ratio | INDFMPIR | All |
| Weights | WTMEC2YR; WTMECPRP (2017–20); WTPH2YR (2021–23 labs); WTDRD1 / WTDRD1PP (diet) | All |
| Design | SDMVSTRA, SDMVPSU | All |
| Ferritin | LBXFER (FERTIN) | 2005–10, 2015–23 |
| Hemoglobin | LBXHGB (CBC) | All |
| sTfR | LBXTFR (TFR) | All |
| CRP | LBXCRP (CRP, 2005–10); LBXHSCRP (HSCRP, 2015–23) | All |
| Household food security | FSDHH (FSQ) | 2005–20 |
| Adult food security | FSDAD (FSQ) | All |
| Child food security | FSDCH (FSQ) | 2005–16 |
| WIC | FSQ162 / FSD162 | All |
| SNAP | FSQ170 (2005–06), FSQ171 (2007–10), FSQ012 (2015–23) | All (income-screened) |
| Insurance | HIQ011 | All |
| Supplements | DSD010 (DSQ1 2005–06; DSQTOT 2007–23); DSQTIRON (2007–23) | All |
| Anemia treatment | MCQ053 | All |
| Diet | DR1TOT (DR1DRSTZ, DR1TIRON); DR1IFF food codes and grams | All |
| Breastfeeding | DBD030 (DBQ) | All |

File suffixes: _D 2005–06, _E 2007–08, _F 2009–10, _I 2015–16, P_ prefix 2017–March 2020, _L 2021–23.

Derived definitions: iron deficiency is harmonized ferritin <12 µg/L at 12–59 months and <15 µg/L from 60 months (WHO 2020). Ferritin ≤20 µg/L (AAP 2026, inclusive). Total body iron <0 mg/kg (Cook 2003, sTfR on the Flowers scale). Anemia uses WHO 2024 hemoglobin cutoffs. Food insecurity is FSDHH 3–4. Cow's milk is FNDDS codes 111 and 115. Cereal iron is FNDDS 57 (fortification not identified). Meat, poultry and fish are FNDDS major group 2. Code: `code/build.py`, `code/diet.py`, `code/independent_build.R`.
