# Execution log: clean-room run of run_all.sh

- Started (UTC): 2026-12-14 05:08 UTC
- Command: `SKIP_QR=1 bash run_all.sh`, run in a fresh copy of this repository (no data/ or results/ folders). The raw NHANES XPT files were copied in beforehand, so the download step was skipped, not exercised. The 1,000-replicate quantile bootstrap was skipped (SKIP_QR=1); its saved output was reused.
- Wall time: 4 min 15 s. Exit status: 0. Automated checks: 40 passed, 0 failed.
- All 18 generated table files and all figures were byte-identical to the frozen results behind the manuscript.

```
== build
examined 12-71 mo: 7150 | with ferritin+Hb: 4074 | CRP>5 excluded: 223
analytic n: 3851
cycle
2005-06    631
2007-08    638
2009-10    746
2015-16    705
2017-20    888
2021-23    243
dtype: int64
food_insecure    0.083
wic              0.024
insured          0.001
pir              0.082
dtype: float64
CRP not measured, retained: 868
== design
design: 202 PSUs in 100 strata
== analyze
        group     level outcome    n   prev   lo95   hi95
          All       All      ID 3851 0.0583 0.0469 0.0697
      age_grp        1y      ID  753 0.0870 0.0581 0.1159
      age_grp        2y      ID  835 0.0978 0.0613 0.1344
      age_grp      3-5y      ID 2263 0.0409 0.0294 0.0524
        reth4  Hispanic      ID 1303 0.0709 0.0462 0.0956
        reth4  NH Black      ID  899 0.0323 0.0159 0.0488
        reth4  NH White      ID 1259 0.0537 0.0389 0.0686
        reth4     Other      ID  390 0.0852 0.0402 0.1302
      pir_grp 1.00-1.84      ID  859 0.0651 0.0271 0.1032
      pir_grp 1.85-3.49      ID  718 0.0687 0.0375 0.1000
      pir_grp     <1.00      ID 1340 0.0531 0.0411 0.0650
      pir_grp    >=3.50      ID  619 0.0491 0.0251 0.0731
food_insecure       0.0      ID 2561 0.0619 0.0499 0.0739
food_insecure       1.0      ID  971 0.0501 0.0352 0.0649
          wic       0.0      ID 2001 0.0634 0.0460 0.0808
          wic       1.0      ID 1757 0.0495 0.0399 0.0590
      insured       0.0      ID  322 0.0874 0.0458 0.1290
      insured       1.0      ID 3527 0.0562 0.0447 0.0677
        cycle   2005-06      ID  631 0.0626 0.0263 0.0989
        cycle   2007-08      ID  638 0.0645 0.0370 0.0920
        cycle   2009-10      ID  746 0.0660 0.0550 0.0770
        cycle   2015-16      ID  705 0.0527 0.0341 0.0713
        cycle   2017-20      ID  888 0.0549 0.0331 0.0766
        cycle   2021-23      ID  243 0.0535 0.0072 0.0999
        group level outcome    n   prev   lo95   hi95
          All   All  anemia 3851 0.0344 0.0271 0.0418
          All   All     IDA 3851 0.0103 0.0059 0.0148
      age_grp    1y  anemia  753 0.0165 0.0045 0.0284
      age_grp    1y     IDA  753 0.0081 0.0013 0.0149
      age_grp    2y  anemia  835 0.0475 0.0317 0.0632
      age_grp    2y     IDA  835 0.0204 0.0098 0.0310
      age_grp  3-5y  anemia 2263 0.0352 0.0263 0.0441
      age_grp  3-5y     IDA 2263 0.0081 0.0024 0.0138
food_insecure   0.0  anemia 2561 0.0314 0.0230 0.0397
food_insecure   0.0     IDA 2561 0.0102 0.0053 0.0150
food_insecure   1.0  anemia  971 0.0356 0.0214 0.0497
food_insecure   1.0     IDA  971 0.0100 0.0017 0.0183

== ID A_demographic (n=3536)
             term    OR  lo95  hi95    se     p  df         model    n
             male 0.923 0.601 1.416 0.216 0.710 102 A_demographic 3536
       age_grp_1y 2.069 1.267 3.379 0.247 0.004 102 A_demographic 3536
       age_grp_2y 2.474 1.467 4.173 0.264 0.001 102 A_demographic 3536
   reth4_Hispanic 1.394 0.866 2.246 0.240 0.170 102 A_demographic 3536
   reth4_NH Black 0.613 0.317 1.185 0.332 0.144 102 A_demographic 3536
      reth4_Other 1.700 0.835 3.460 0.358 0.142 102 A_demographic 3536
pir_grp_1.00-1.84 1.315 0.591 2.925 0.403 0.498 102 A_demographic 3536
pir_grp_1.85-3.49 1.452 0.686 3.073 0.378 0.326 102 A_demographic 3536
    pir_grp_<1.00 1.045 0.548 1.993 0.325 0.893 102 A_demographic 3536
    cycle_2005-06 1.423 0.684 2.960 0.369 0.341 102 A_demographic 3536
    cycle_2007-08 1.303 0.688 2.469 0.322 0.413 102 A_demographic 3536
    cycle_2009-10 1.279 0.796 2.057 0.239 0.306 102 A_demographic 3536
    cycle_2015-16 0.934 0.492 1.772 0.323 0.833 102 A_demographic 3536
    cycle_2021-23 1.161 0.447 3.019 0.482 0.757 102 A_demographic 3536

== ID B_plus_food_insecurity (n=3314)
             term    OR  lo95  hi95    se     p  df                  model    n
             male 1.054 0.748 1.485 0.173 0.763  87 B_plus_food_insecurity 3314
    food_insecure 0.717 0.517 0.993 0.164 0.046  87 B_plus_food_insecurity 3314
       age_grp_1y 2.044 1.412 2.958 0.186 0.000  87 B_plus_food_insecurity 3314
       age_grp_2y 2.239 1.388 3.612 0.241 0.001  87 B_plus_food_insecurity 3314
   reth4_Hispanic 1.298 0.915 1.841 0.176 0.141  87 B_plus_food_insecurity 3314
   reth4_NH Black 0.495 0.279 0.877 0.288 0.017  87 B_plus_food_insecurity 3314
      reth4_Other 1.502 0.792 2.848 0.322 0.210  87 B_plus_food_insecurity 3314
pir_grp_1.00-1.84 1.020 0.544 1.910 0.316 0.951  87 B_plus_food_insecurity 3314
pir_grp_1.85-3.49 1.348 0.644 2.819 0.371 0.424  87 B_plus_food_insecurity 3314
    pir_grp_<1.00 1.331 0.731 2.421 0.301 0.345  87 B_plus_food_insecurity 3314
    cycle_2005-06 1.367 0.655 2.852 0.370 0.400  87 B_plus_food_insecurity 3314
    cycle_2007-08 1.265 0.657 2.438 0.330 0.477  87 B_plus_food_insecurity 3314
    cycle_2009-10 1.262 0.780 2.043 0.242 0.338  87 B_plus_food_insecurity 3314
    cycle_2015-16 0.939 0.493 1.787 0.324 0.845  87 B_plus_food_insecurity 3314

== ID C_plus_WIC_insurance (n=3302)
             term    OR  lo95  hi95    se     p  df                model    n
             male 1.046 0.743 1.472 0.172 0.794  87 C_plus_WIC_insurance 3302
    food_insecure 0.699 0.500 0.976 0.168 0.036  87 C_plus_WIC_insurance 3302
              wic 0.893 0.585 1.363 0.213 0.597  87 C_plus_WIC_insurance 3302
          insured 0.773 0.384 1.556 0.352 0.466  87 C_plus_WIC_insurance 3302
       age_grp_1y 2.122 1.450 3.106 0.192 0.000  87 C_plus_WIC_insurance 3302
       age_grp_2y 2.289 1.416 3.700 0.242 0.001  87 C_plus_WIC_insurance 3302
   reth4_Hispanic 1.305 0.918 1.854 0.177 0.136  87 C_plus_WIC_insurance 3302
   reth4_NH Black 0.507 0.287 0.894 0.286 0.019  87 C_plus_WIC_insurance 3302
      reth4_Other 1.505 0.792 2.858 0.323 0.209  87 C_plus_WIC_insurance 3302
pir_grp_1.00-1.84 1.047 0.523 2.095 0.349 0.896  87 C_plus_WIC_insurance 3302
pir_grp_1.85-3.49 1.375 0.642 2.943 0.383 0.408  87 C_plus_WIC_insurance 3302
    pir_grp_<1.00 1.417 0.713 2.816 0.345 0.315  87 C_plus_WIC_insurance 3302
    cycle_2005-06 1.323 0.627 2.795 0.376 0.458  87 C_plus_WIC_insurance 3302
    cycle_2007-08 1.225 0.626 2.398 0.338 0.550  87 C_plus_WIC_insurance 3302
    cycle_2009-10 1.220 0.746 1.994 0.247 0.424  87 C_plus_WIC_insurance 3302
    cycle_2015-16 0.925 0.483 1.768 0.326 0.810  87 C_plus_WIC_insurance 3302

Unadjusted FI->ID: {'term': 'FI', 'OR': 0.7991102121735602, 'lo95': 0.5707209812889167, 'hi95': 1.118895488576413, 'se': 0.16934847576047393, 'p': 0.18889500453194985, 'df': 87}
== diet
3395 children with reliable day-1 recall of 3851
                    mean       50%
SEQN            74264.34  59244.00
WTDRD1          18972.44  12802.94
DR1DRSTZ            1.06      1.00
DRABF               1.98      2.00
DR1TKCAL         1514.16   1431.00
DR1TIRON           10.92      9.70
DR1TCALC          954.07    887.00
DR1TVC             88.89     67.40
milk_g            354.02    274.50
formula_any         0.02      0.00
formula_fe          0.10      0.00
cereal_fe           2.96      0.00
meat_g             99.59     74.50
breastfed_day1      0.02      0.00
== mediation
          var  food_insecure     mean       lo       hi    n
        fe_mg              0   10.847   10.526   11.168 2254
        fe_mg              1   11.719   10.884   12.553  840
       milk_g              0  346.646  327.696  365.596 2299
       milk_g              1  367.983  334.895  401.072  855
      milk_hi              0    0.238    0.209    0.268 2299
      milk_hi              1    0.274    0.230    0.318  855
    cereal_fe              0    2.906    2.595    3.217 2299
    cereal_fe              1    3.459    2.878    4.040  855
cereal_fe_any              0    0.429    0.399    0.458 2299
cereal_fe_any              1    0.483    0.436    0.530  855
  formula_any              0    0.012    0.007    0.017 2299
  formula_any              1    0.014    0.006    0.021  855
       meat_g              0   94.214   89.053   99.376 2299
       meat_g              1  111.336   98.448  124.223  855
     DR1TKCAL              0 1507.660 1475.962 1539.357 2254
     DR1TKCAL              1 1585.360 1509.752 1660.968  840
     DR1TCALC              0  969.478  934.178 1004.778 2254
     DR1TCALC              1 1011.820  950.957 1072.684  840

12-35 months:
fe_mg [np.float64(9.586), np.float64(9.67)]
milk_g [np.float64(420.359), np.float64(409.247)]
milk_hi [np.float64(0.325), np.float64(0.334)]
cereal_fe [np.float64(2.581), np.float64(2.374)]
formula_any [np.float64(0.027), np.float64(0.034)]

 C (diet subsample) n= 2918
                  OR   lo95   hi95      p
term                                     
male           1.180  0.781  1.784  0.427
wic            0.922  0.539  1.578  0.765
insured        0.590  0.283  1.230  0.157
food_insecure  0.709  0.480  1.046  0.082

 C + diet n= 2918
                  OR   lo95   hi95      p
term                                     
male           1.203  0.791  1.829  0.383
wic            0.987  0.594  1.641  0.960
insured        0.613  0.302  1.243  0.172
food_insecure  0.712  0.477  1.062  0.095
milk_100g      1.161  1.093  1.233  0.000
fe_mg          0.963  0.914  1.015  0.158
cereal_fe_any  0.721  0.419  1.240  0.233
meat_50g       0.983  0.884  1.095  0.758
== breastfeeding
missing bf: 0.006 | DBD030 codes sample: {182.0: 305, 91.0: 265, 365.0: 239, 121.0: 188}
FI 0 bf>=12m: 0.221  mean bf months: 6.21
FI 1 bf>=12m: 0.161  mean bf months: 5.04
ID by bf never 1169 0.048 0.034 0.062
ID by bf <6m 1509 0.059 0.043 0.074
ID by bf 6-11m 434 0.083 0.033 0.132
ID by bf >=12m 716 0.05 0.028 0.072

n= 3302
                      OR   lo95   hi95      p
term                                         
wic                0.893  0.585  1.363  0.597
food_insecure      0.699  0.500  0.976  0.036
pir_grp_1.00-1.84  1.047  0.523  2.095  0.896
pir_grp_1.85-3.49  1.375  0.642  2.943  0.408
pir_grp_<1.00      1.417  0.713  2.816  0.315

n= 3284
                      OR   lo95   hi95      p
term                                         
wic                0.923  0.609  1.399  0.704
food_insecure      0.693  0.495  0.970  0.033
pir_grp_1.00-1.84  1.019  0.508  2.045  0.957
pir_grp_1.85-3.49  1.328  0.627  2.810  0.454
pir_grp_<1.00      1.355  0.680  2.696  0.383
bf_cat_6-11m       1.108  0.579  2.120  0.754
bf_cat_<6m         1.053  0.643  1.722  0.836
bf_cat_>=12m       1.083  0.572  2.054  0.804
== childfs
secure 1962 0.061 0.048 0.074
adult_only_FI 384 0.066 0.034 0.099
child_FI 336 0.055 0.031 0.079
n= 2513
                      OR   lo95   hi95      p
term                                         
fs3_adult_only_FI  0.846  0.446  1.607  0.605
fs3_child_FI       0.907  0.564  1.459  0.682
anemia {'fs3_adult_only_FI': {'OR': 1.85, 'lo95': 0.88, 'hi95': 3.89}, 'fs3_child_FI': {'OR': 1.17, 'lo95': 0.47, 'hi95': 2.94}}
== programs
SNAP missing: 0.377
FI 0 SNAP %: 0.507 WIC %: 0.293
FI 1 SNAP %: 0.78 WIC %: 0.6
Model C same sample: 3302 {'OR': 0.7, 'lo95': 0.5, 'hi95': 0.98}
+SNAP: 2137 {'food_insecure': {'OR': 0.76, 'lo95': 0.49, 'hi95': 1.16}, 'snap': {'OR': 0.79, 'lo95': 0.47, 'hi95': 1.33}, 'wic': {'OR': 0.65, 'lo95': 0.41, 'hi95': 1.01}}
secure_noprog 401 0.08
secure_prog 1076 0.049
FI_noprog 86 0.052
FI_prog 706 0.045
joint, n= 2137
                   OR  lo95  hi95     p
term                                   
grp_FI_noprog    0.69  0.24  2.01  0.49
grp_FI_prog      0.34  0.18  0.63  0.00
grp_secure_prog  0.43  0.23  0.80  0.01
== sensitivity
IPW: P(lab) range 0.33-0.77, median 0.61; Kish effective n 2406 of 3813
BRINDA: CRP ref 0.10 mg/L, slope 0.114
                                        analysis    n  cases    food_insecure           fi_any          fi_vlow         fi_adult
Main (Model C): WHO ferritin cutoffs, harmonized 3302    202 0.70 (0.50-0.98)              NaN              NaN              NaN
                   Ferritin <12 ug/L at all ages 3302    185 0.73 (0.52-1.02)              NaN              NaN              NaN
                   Ferritin <15 ug/L at all ages 3302    341 0.75 (0.54-1.03)              NaN              NaN              NaN
                   Ferritin <=20 ug/L (AAP 2026) 3302    687 0.90 (0.68-1.19)              NaN              NaN              NaN
                        Total body iron <0 mg/kg 3244    190 0.71 (0.49-1.02)              NaN              NaN              NaN
                           Unharmonized ferritin 3302    258 0.78 (0.57-1.08)              NaN              NaN              NaN
      BRINDA CRP-adjusted ferritin, all children 2703    189 0.82 (0.56-1.20)              NaN              NaN              NaN
 Keep children with CRP >5 (unadjusted ferritin) 3483    205 0.70 (0.50-0.97)              NaN              NaN              NaN
                 Only children with measured CRP 2522    127 0.76 (0.50-1.15)              NaN              NaN              NaN
                    Nonresponse-adjusted weights 3302    202 0.70 (0.51-0.96)              NaN              NaN              NaN
                    Missing income as a category 3520    220 0.72 (0.52-1.01)              NaN              NaN              NaN
                  FI including marginal security 3302    202              NaN 0.80 (0.59-1.10)              NaN              NaN
                     Very low food security only 3302    202              NaN              NaN 0.84 (0.47-1.52)              NaN
            Adult food security scale, 2005-2020 3302    202              NaN              NaN              NaN 0.70 (0.50-1.00)
       Adult food security scale, all six cycles 3523    210              NaN              NaN              NaN 0.56 (0.36-0.85)
  Excluding supplement users or anemia treatment 2155    142 0.80 (0.53-1.21)              NaN              NaN              NaN
                               Ages 12-35 months 1393    130 0.69 (0.47-1.00)              NaN              NaN              NaN
                    Income below 185% of poverty 2097    134 0.84 (0.56-1.24)              NaN              NaN              NaN
                      Outcome: anemia (WHO 2024) 3302    117 1.04 (0.60-1.79)              NaN              NaN              NaN
                 Outcome: iron deficiency anemia 3302     32 0.62 (0.23-1.68)              NaN              NaN              NaN

Effect modification of FI -> ID:
            modifier    OR_FI_without       OR_FI_with  p_interaction
        age 12-35 mo 0.65 (0.36-1.16) 0.75 (0.49-1.15)          0.704
income <100% poverty 0.45 (0.26-0.76) 1.14 (0.71-1.84)          0.010
            Hispanic 0.40 (0.22-0.73) 1.25 (0.78-2.01)          0.006
                 WIC 0.68 (0.38-1.24) 0.71 (0.46-1.11)          0.916
      period 2005-10 0.52 (0.29-0.93) 0.90 (0.60-1.34)          0.144
           uninsured 0.63 (0.42-0.93) 1.31 (0.36-4.74)          0.317
== table1
{'all': 3532, 'secure': 2561, 'insecure': 971}
                        characteristic  all secure insecure
                      Age 12-23 months 16.0   16.0     16.3
                      Age 24-35 months 18.2   18.2     18.2
                      Age 36-71 months 65.8   65.8     65.5
                                  Male 51.6   52.2     49.4
                              Hispanic 25.6   21.0     41.6
                              NH White 51.0   56.0     33.9
                              NH Black 14.2   13.4     16.9
                                 Other  9.1    9.5      7.6
          Income below 100% of poverty 28.5   21.1     54.7
            Income 100-184% of poverty 22.0   20.5     27.4
            Income 185-349% of poverty 24.1   26.4     16.2
        Income 350% or more of poverty 25.3   32.0      1.8
                   WIC, past 12 months 36.2   29.3     60.0
SNAP, past 12 months (asked subsample) 59.4   50.7     78.0
                      Health insurance 92.1   92.7     90.1
Iron deficiency (WHO ferritin cutoffs)  5.9    6.2      5.0
             Anemia (WHO 2024 cutoffs)  3.2    3.1      3.6
                Iron deficiency anemia  1.0    1.0      1.0
weighted FI prevalence 0.2247
== figures
== fig_prevalence
[np.float64(9.5), np.float64(11.5), np.float64(7.8), np.float64(5.3), np.float64(5.5), np.float64(5.4)] [np.float64(6.3), np.float64(6.5), np.float64(6.6), np.float64(5.3), np.float64(5.5), np.float64(5.4)]
== robustness
                       characteristic  included  no_blood  crp_gt5  n_included  n_no_blood  n_crp_gt5
                     Age 12-35 months      33.5      47.8     21.8        3851        3076        223
                                 Male      51.9      50.3     50.7        3851        3076        223
                             Hispanic      25.8      22.5     37.3        3851        3076        223
                   Non-Hispanic Black      14.0      12.7     11.5        3851        3076        223
                 Income below poverty      27.9      22.8     31.4        3851        3076        223
Household food insecurity (2005-2020)      22.5      16.7     28.4        3851        3076        223
                                  WIC      35.7      31.8     35.4        3851        3076        223
                              Insured      92.7      93.9     89.9        3851        3076        223
{'adj_prev_FI': '4.5 (3.4-6.5)', 'adj_prev_FS': '6.2 (5.5-7.9)', 'PR': '0.72 (0.53-0.97)', 'PD_pct_points': '-1.8 (-3.3--0.1)'}
                                                  adjustment set    n               OR
Minimal confounder set (age, sex, race/ethnicity, income, cycle) 3314 0.72 (0.52-0.99)
                               + insurance (confounder or proxy) 3312 0.71 (0.51-0.98)
         + WIC and insurance (Model C; WIC as possible mediator) 3302 0.70 (0.50-0.98)
           Age, sex, race/ethnicity, cycle only (income omitted) 3532 0.78 (0.57-1.08)
{'PR': 0.716, 'PR_upper': 0.975, 'E_value_point': 2.14, 'E_value_CI_limit': 1.19}
         analysis    n               OR
Excluding 2005-06 2704 0.62 (0.42-0.90)
Excluding 2007-08 2699 0.61 (0.42-0.90)
Excluding 2009-10 2624 0.72 (0.49-1.07)
Excluding 2015-16 2665 0.72 (0.50-1.03)
Excluding 2017-20 2516 0.88 (0.60-1.28)
   2005-2010 only 1879 1.00 (0.67-1.50)
   2015-2020 only 1423 0.48 (0.27-0.84)
{'n': 3608, 'OR_MI': '0.76 (0.54-1.07)', 'fraction_missing_info': 0.111, 'df': 72.0, 'imputations': 20, 'iterations': 15, 'missing_pct': {'pir': 8.1, 'food_insecure': 2.1, 'wic': 2.3, 'insured': 0.1}}
== dag
== extended
  cycle   n  cases  prev_pct    KG_CI  eff_n  df  NCHS_reliable cases_food_secure cases_food_insecure cases_FI_adult_scale
2005-06 631     42       6.3 3.1-11.0    202  15           True            28/482              14/146               12/125
2007-08 638     45       6.5  4.0-9.8    360  16           True            31/479              13/158                9/125
2009-10 746     55       6.6  4.8-8.8    746  16           True            36/507              18/229               16/213
2015-16 705     39       5.3  3.6-7.5    657  15           True            29/499               9/187                9/171
2017-20 888     46       5.5  3.5-8.1    464  25           True            35/594               8/251                7/223
2021-23 243      8       5.4 1.7-12.2    107  15          False      not measured        not measured                 0/52
{'OR_main': 0.699, 'min_OR_drop_one_case': np.float64(0.665), 'max_OR_drop_one_case': np.float64(0.724), 'max_weight_share_of_case_weight': 0.022}
                                  model    n               OR
 Age in months (linear) + income groups 3302 0.70 (0.50-0.98)
             Age spline + income groups 3302 0.70 (0.50-0.98)
Age groups + continuous income (linear) 3302 0.71 (0.50-1.00)
             Age spline + income spline 3302 0.72 (0.51-1.01)
{'n_2005_10': 2015, 'ID_unharmonized': 202, 'ID_harmonized': 142, 'moved_ID_to_not': 60, 'moved_not_to_ID': 0, 'prev_unharmonized_pct': np.float64(9.5), 'prev_harmonized_pct': np.float64(6.4)}
{
 "deterministic_prev_pct": 6.4,
 "params_only": {
  "prev": "7.3 (6.4-7.6)",
  "OR": "0.76 (0.70-0.76)"
 },
 "rounding_only": {
  "prev": "7.1 (6.8-7.4)",
  "OR": "0.73 (0.69-0.79)"
 },
 "params_and_rounding": {
  "prev": "7.1 (6.6-7.6)",
  "OR": "0.73 (0.68-0.80)"
 },
 "params_independent_intercept": {
  "prev": "7.3 (6.4-7.9)"
 },
 "n_within_0.3_of_cutoff": 30,
 "raw_values_of_those": {
  "10.0": 21,
  "11.0": 9
 },
 "integer_reported_share_2005_10": 1.0,
 "slope_SE_hitachi_approx": 0.006
}
{
 "high": {
  "n": 1857,
  "cases": 111,
  "prev_pct": 6.1,
  "OR": "1.00 (reference)"
 },
 "marginal": {
  "n": 547,
  "cases": 37,
  "prev_pct": 6.1,
  "OR": "0.97 (0.64-1.48)"
 },
 "low": {
  "n": 620,
  "cases": 36,
  "prev_pct": 4.6,
  "OR": "0.67 (0.43-1.03)"
 },
 "very low": {
  "n": 278,
  "cases": 18,
  "prev_pct": 5.1,
  "OR": "0.75 (0.41-1.37)"
 },
 "trend_p": 0.073,
 "trend_OR_per_level": "0.87 (0.75-1.01)"
}
geometric mean ratio, FI vs FS: 1.05 (1.00-1.11)
{'ID_raw': {'prev_2005_10': np.float64(9.5), 'prev_2015_23': np.float64(5.4), 'OR_early_vs_late': '1.95 (1.29-2.96)', 'n': 3536}, 'ID': {'prev_2005_10': np.float64(6.5), 'prev_2015_23': np.float64(5.4), 'OR_early_vs_late': '1.29 (0.83-2.00)', 'n': 3536}}
== revision3

== screening, all children 2005-2020, exam weights (n = 3302)
                                  rule             flagged                sens             spec            ppv              npv            cap25            cap35
             Household food insecurity    22.1 (20.2-24.3)    18.0 (13.3-23.7) 77.6 (75.4-79.6)  4.7 (3.3-6.1) 93.9 (92.7-95.1) 21.0 (16.6-25.7) 31.5 (27.7-35.6)
                  Income below poverty    28.5 (25.8-31.4)    29.8 (23.1-38.2) 71.6 (68.9-74.3)  6.1 (4.8-7.4) 94.3 (93.1-95.7) 26.1 (21.1-32.9) 36.2 (30.8-43.2)
                      Age 12-35 months    34.1 (32.0-35.9)    51.2 (42.6-59.9) 67.0 (65.0-69.1) 8.8 (6.9-10.5) 95.7 (94.5-96.9) 37.5 (31.4-44.1) 51.8 (43.5-60.1)
Age 12-35 months, then food insecurity    34.1 (32.0-35.9)    51.2 (42.6-59.9) 67.0 (65.0-69.1) 8.8 (6.9-10.5) 95.7 (94.5-96.9) 37.1 (31.1-43.8) 51.7 (43.3-60.1)
            Random selection (no rule) 100.0 (100.0-100.0) 100.0 (100.0-100.0)    0.0 (0.0-0.0)  5.8 (4.7-6.8)                - 25.0 (25.0-25.0) 35.0 (35.0-35.0)
                                                     contrast capacity  difference_pct_points
   Household food insecurity minus Random selection (no rule)      25%    -4.0 (-8.4 to +0.7)
   Household food insecurity minus Random selection (no rule)      35%    -3.5 (-7.3 to +0.6)
             Age 12-35 months minus Household food insecurity      25%  +16.5 (+8.8 to +24.2)
             Age 12-35 months minus Household food insecurity      35% +20.3 (+10.9 to +29.1)
Age 12-35 months, then food insecurity minus Age 12-35 months      25%    -0.5 (-1.5 to +0.7)
Age 12-35 months, then food insecurity minus Age 12-35 months      35%    -0.2 (-0.9 to +0.1)

== screening, valid day-1 recall, dietary weights (n = 2970)
                                         rule             flagged                sens             spec           ppv              npv            cap25            cap35
                    Household food insecurity    22.1 (20.0-24.5)    18.5 (12.8-24.8) 77.6 (75.3-79.8) 4.8 (2.8-6.9) 94.0 (92.5-95.4) 21.5 (15.5-26.9) 31.9 (26.7-36.6)
                         Income below poverty    28.8 (25.5-31.7)    32.4 (24.3-41.7) 71.4 (68.4-74.6) 6.5 (4.5-8.4) 94.5 (93.0-96.1) 28.1 (22.0-35.2) 38.3 (31.9-45.5)
                             Age 12-35 months    35.3 (33.2-37.3)    48.1 (39.9-58.3) 65.5 (63.3-67.8) 7.8 (6.0-9.7) 95.4 (93.8-97.0) 34.0 (28.3-42.1) 47.7 (39.6-58.6)
       Age 12-35 months, then food insecurity    35.3 (33.2-37.3)    48.1 (39.9-58.3) 65.5 (63.3-67.8) 7.8 (6.0-9.7) 95.4 (93.8-97.0) 34.4 (28.2-42.8) 47.7 (39.4-58.5)
                   Random selection (no rule) 100.0 (100.0-100.0) 100.0 (100.0-100.0)    0.0 (0.0-0.0) 5.8 (4.4-7.1)                - 25.0 (25.0-25.0) 35.0 (35.0-35.0)
Age 12-35 months, then cow's milk >=500 g/day    35.3 (33.2-37.3)    48.1 (39.9-58.3) 65.5 (63.3-67.8) 7.8 (6.0-9.7) 95.4 (93.8-97.0) 38.2 (31.7-46.0) 47.8 (39.8-58.7)
                                                            contrast capacity difference_pct_points
          Household food insecurity minus Random selection (no rule)      25%   -3.5 (-9.5 to +1.9)
          Household food insecurity minus Random selection (no rule)      35%   -3.1 (-8.3 to +1.6)
                    Age 12-35 months minus Household food insecurity      25% +12.6 (+6.3 to +20.9)
                    Age 12-35 months minus Household food insecurity      35% +15.7 (+7.8 to +25.8)
       Age 12-35 months, then food insecurity minus Age 12-35 months      25%   +0.4 (-1.3 to +2.2)
       Age 12-35 months, then food insecurity minus Age 12-35 months      35%   +0.0 (-0.8 to +0.2)
Age 12-35 months, then cow's milk >=500 g/day minus Age 12-35 months      25%   +4.2 (+1.7 to +6.7)
Age 12-35 months, then cow's milk >=500 g/day minus Age 12-35 months      35%   +0.1 (+0.0 to +1.3)
{'n_missing_milk': 332, 'missing as low': {'age_then_milk_cap25': np.float64(41.1), 'age_cap25': np.float64(37.5)}, 'missing as high': {'age_then_milk_cap25': np.float64(41.8), 'age_cap25': np.float64(37.5)}}
{
"2005-2010": {
"Household food insecurity": {
"sens": 18.3,
"ppv": 6.4,
"cap25": 24.9
},
"Income below poverty": {
"sens": 26.2,
"ppv": 6.1,
"cap25": 23.5
},
"Age 12-35 months": {
"sens": 54.3,
"ppv": 10.8,
"cap25": 41.7
},
"Age 12-35 months, then food insecurity": {
"sens": 54.3,
"ppv": 10.8,
"cap25": 41.7
},
"Random selection (no rule)": {
"sens": 100.0,
"ppv": 6.5,
"cap25": 25.0
}
},
"2015-2020": {
"Household food insecurity": {
"sens": 17.5,
"ppv": 3.4,
"cap25": 16.7
},
"Income below poverty": {
"sens": 34.8,
"ppv": 6.1,
"cap25": 29.9
},
"Age 12-35 months": {
"sens": 46.7,
"ppv": 6.7,
"cap25": 32.7
},
"Age 12-35 months, then food insecurity": {
"sens": 46.7,
"ppv": 6.7,
"cap25": 31.8
},
"Random selection (no rule)": {
"sens": 100.0,
"ppv": 5.1,
"cap25": 25.0
}
}
}
{'n': 3532, 'weighted_xtab_pct': {'household 0, adult 0': np.float64(77.5), 'household 0, adult 1': np.float64(0.0), 'household 1, adult 0': np.float64(2.6), 'household 1, adult 1': np.float64(19.9)}, 'kappa': np.float64(0.923), 'agreement_pct': np.float64(97.4)} {'cases': 8, 'psus': 7, 'strata': 7, 'weight_share_of_cycle_cases': 0.278}
{'interaction_OR': '1.73 (0.83-3.59)', 'interaction_log_OR': 0.546, 'p': 0.142, 'OR_2015_2020': '0.52 (0.29-0.93)', 'OR_2005_2010': '0.90 (0.60-1.35)', 'note': 'Common covariate effects; period-stratified models (Table S5) let every covariate differ by period.'}
                                 factor    n       OR_without          OR_with  PD_without  PD_with      child_fi_OR
                 Breastfeeding duration 3284 0.69 (0.50-0.97) 0.69 (0.50-0.97)       -1.79    -1.78              NaN
         SNAP receipt (income-screened) 2137 0.74 (0.49-1.13) 0.76 (0.49-1.16)       -1.42    -1.33              NaN
Child-level food insecurity (2005-2016) 2513 0.87 (0.60-1.27) 0.85 (0.45-1.60)         NaN      NaN 1.06 (0.45-2.46)
{
"model": "survey-weighted logistic: age group, sex, race/ethnicity, income group (missing as category), cycle; 2005-2020",
"p_range": [
0.33,
0.78
],
"p_median": 0.61,
"weight_ratio_max_to_median": 1.86,
"truncation": "none",
"kish_eff_n": 2374,
"n": 3813,
"balance": [
{
"characteristic": "Age 12-35 months",
"all_examined": 40.0,
"with_blood_exam_weight": 33.5,
"with_blood_ipw": 39.7
},
{
"characteristic": "Hispanic",
"all_examined": 24.6,
"with_blood_exam_weight": 26.7,
"with_blood_ipw": 24.6
},
{
"characteristic": "NH Black",
"all_examined": 13.6,
"with_blood_exam_weight": 13.9,
"with_blood_ipw": 13.7
},
{
"characteristic": "Income below poverty",
"all_examined": 26.2,
"with_blood_exam_weight": 28.7,
"with_blood_ipw": 26.1
},
{
"characteristic": "Food insecure",
"all_examined": 20.3,
"with_blood_exam_weight": 22.8,
"with_blood_ipw": 21.2
}
],
"note": "food security was not in the response model; its balance is a check"
}
            modifier    OR_FI_without       OR_FI_with  p_interaction  p_holm
            Hispanic 0.40 (0.22-0.73) 1.25 (0.78-2.01)          0.006   0.036
income <100% poverty 0.45 (0.26-0.76) 1.14 (0.71-1.84)          0.010   0.050
      period 2005-10 0.52 (0.29-0.93) 0.90 (0.60-1.34)          0.144   0.576
           uninsured 0.63 (0.42-0.93) 1.31 (0.36-4.74)          0.317   0.951
        age 12-35 mo 0.65 (0.36-1.16) 0.75 (0.49-1.15)          0.704   1.000
                 WIC 0.68 (0.38-1.24) 0.71 (0.46-1.11)          0.916   1.000
== revision4
{'adj_prev_FI': 4.467, 'adj_prev_FS': 6.243, 'PD': -1.776} {'examined': 6491, 'with_ferritin_and_hb': 3813, 'of_which_crp_gt5': 205, 'analytic_2005_2020': 3608, 'complete_covariates_model_C': 3302}
                                                       response model   p_range  max_to_median_weight_ratio  kish_eff_n  n_model_C OR_food_insecurity
                   Original (age, sex, race/ethnicity, income, cycle) 0.33-0.78                        1.86        2374       3302   0.70 (0.51-0.96)
                + household food security (secure, insecure, missing) 0.33-0.79                        1.86        2370       3302   0.70 (0.51-0.97)
+ four-level food security, WIC and insurance (missing as categories) 0.14-0.81                        4.34        2368       3302   0.71 (0.51-0.97)
                                                       response model          characteristic  all_examined  with_blood_exam_weight  with_blood_ipw
                   Original (age, sex, race/ethnicity, income, cycle)        Age 12-35 months          40.0                    33.5            39.7
                   Original (age, sex, race/ethnicity, income, cycle)                Hispanic          24.6                    26.7            24.6
                   Original (age, sex, race/ethnicity, income, cycle)                NH Black          13.6                    13.9            13.7
                   Original (age, sex, race/ethnicity, income, cycle)    Income below poverty          26.2                    28.7            26.1
                   Original (age, sex, race/ethnicity, income, cycle) Household food insecure          20.3                    22.8            21.2
                   Original (age, sex, race/ethnicity, income, cycle)  Very low food security           6.0                     7.1             6.5
                   Original (age, sex, race/ethnicity, income, cycle)                     WIC          34.2                    36.3            34.9
                   Original (age, sex, race/ethnicity, income, cycle)                 Insured          92.4                    92.1            92.2
                + household food security (secure, insecure, missing)        Age 12-35 months          40.0                    33.5            39.7
                + household food security (secure, insecure, missing)                Hispanic          24.6                    26.7            24.6
                + household food security (secure, insecure, missing)                NH Black          13.6                    13.9            13.7
                + household food security (secure, insecure, missing)    Income below poverty          26.2                    28.7            26.1
                + household food security (secure, insecure, missing) Household food insecure          20.3                    22.8            20.3
                + household food security (secure, insecure, missing)  Very low food security           6.0                     7.1             6.3
                + household food security (secure, insecure, missing)                     WIC          34.2                    36.3            34.8
                + household food security (secure, insecure, missing)                 Insured          92.4                    92.1            92.3
+ four-level food security, WIC and insurance (missing as categories)        Age 12-35 months          40.0                    33.5            39.7
+ four-level food security, WIC and insurance (missing as categories)                Hispanic          24.6                    26.7            24.6
+ four-level food security, WIC and insurance (missing as categories)                NH Black          13.6                    13.9            13.7
+ four-level food security, WIC and insurance (missing as categories)    Income below poverty          26.2                    28.7            26.1
+ four-level food security, WIC and insurance (missing as categories) Household food insecure          20.3                    22.8            20.3
+ four-level food security, WIC and insurance (missing as categories)  Very low food security           6.0                     7.1             6.0
+ four-level food security, WIC and insurance (missing as categories)                     WIC          34.2                    36.3            34.4
+ four-level food security, WIC and insurance (missing as categories)                 Insured          92.4                    92.1            92.3
{'n_ge72_analytic': 39, 'cases_ge72': 1, 'n_ge72_model_C': 32, 'n_model_C': 3270, 'OR': '0.70 (0.50-0.98)', 'prev_all': '5.9 (4.7-7.0)', 'prev_36_71': '4.1 (3.0-5.3)', 'age_source_counts': {'exam': 2963, 'years': 707, 'screening': 181}, 'age_source_2017_20': {'years': 707, 'screening': 181}}

== WHO age-specific ferritin cutoffs (main) 3302 202 5.8
                                  rule            cap25            cap35
             Household food insecurity 21.0 (16.6-25.7) 31.5 (27.7-35.6)
                  Income below poverty 26.1 (21.1-32.9) 36.2 (30.8-43.2)
                      Age 12-35 months 37.5 (31.4-44.1) 51.8 (43.5-60.1)
Age 12-35 months, then food insecurity 37.1 (31.1-43.8) 51.7 (43.3-60.1)
                                                     contrast capacity            difference
             Household food insecurity minus random selection      25%   -4.0 (-8.4 to +0.7)
             Age 12-35 months minus Household food insecurity      25% +16.5 (+8.8 to +24.2)
Age 12-35 months, then food insecurity minus Age 12-35 months      25%   -0.5 (-1.5 to +0.7)

== Ferritin <=20 ug/L (AAP 2026) 3302 687 21.0
                                  rule            cap25            cap35
             Household food insecurity 23.6 (20.7-26.7) 33.8 (31.3-36.5)
                  Income below poverty 24.2 (21.1-27.2) 34.2 (31.0-37.3)
                      Age 12-35 months 36.6 (33.5-39.7) 50.5 (46.3-54.8)
Age 12-35 months, then food insecurity 36.1 (32.9-39.4) 50.5 (46.4-54.7)
                                                     contrast capacity            difference
             Household food insecurity minus random selection      25%   -1.4 (-4.3 to +1.7)
             Age 12-35 months minus Household food insecurity      25% +12.9 (+8.9 to +17.5)
Age 12-35 months, then food insecurity minus Age 12-35 months      25%   -0.5 (-1.1 to +0.2)

== Total body iron <0 mg/kg 3244 190 5.1
                                  rule            cap25            cap35
             Household food insecurity 22.0 (17.4-27.7) 32.4 (28.4-37.3)
                  Income below poverty 31.2 (25.5-38.7) 41.5 (35.5-49.7)
                      Age 12-35 months 45.2 (38.9-52.7) 62.3 (53.4-71.7)
Age 12-35 months, then food insecurity 44.6 (38.6-52.0) 62.2 (53.1-71.7)
                                                     contrast capacity             difference
             Household food insecurity minus random selection      25%    -3.0 (-7.6 to +2.7)
             Age 12-35 months minus Household food insecurity      25% +23.2 (+14.8 to +30.7)
Age 12-35 months, then food insecurity minus Age 12-35 months      25%    -0.6 (-1.8 to +0.7)
== harmonization_check
{
 "instrument_by_cycle": {
  "2005-06": "Hitachi 912",
  "2007-08": "Hitachi 912",
  "2009-10": "Elecsys E170",
  "2015-16": "E170 (adjusted to e601 by NCHS) / e601",
  "2017-20": "Cobas e601",
  "2021-23": "Cobas e601"
 },
 "equations": {
  "hitachi_to_e170": "E170 = 10^(0.989*log10(H) + 0.049)",
  "e170_to_e601": "e601 = 0.2243 + 1.079*E170"
 },
 "released_precision": {
  "2005-06": {
   "n": 631,
   "share_integer": 1.0,
   "min": 2.0
  },
  "2007-08": {
   "n": 638,
   "share_integer": 1.0,
   "min": 2.0
  },
  "2009-10": {
   "n": 746,
   "share_integer": 1.0,
   "min": 2.0
  },
  "2015-16": {
   "n": 705,
   "share_integer": 0.096,
   "min": 2.49
  },
  "2017-20": {
   "n": 888,
   "share_integer": 0.125,
   "min": 2.57
  },
  "2021-23": {
   "n": 243,
   "share_integer": 0.123,
   "min": 3.95
  }
 },
 "exact_boundary_values": {
  "Hitachi 9": 10.835568,
  "Hitachi 10": 12.000941,
  "Hitachi 11": 13.165031,
  "Hitachi 12": 14.327956,
  "Hitachi 13": 15.489814,
  "Hitachi 14": 16.650688,
  "E170 9": 9.9353,
  "E170 10": 11.0143,
  "E170 11": 12.0933,
  "E170 12": 13.1723,
  "E170 13": 14.2513,
  "E170 14": 15.3303
 },
 "max_abs_diff_recomputed_vs_stored": 2.842170943040401e-14,
 "threshold_rules": {
  "WHO": "ferritin < 12 (age < 60 months) or < 15 (age >= 60 months), strict",
  "AAP": "ferritin <= 20, inclusive",
  "TBI": "total body iron < 0 mg/kg, strict",
  "anemia": "hemoglobin below the WHO 2024 cutoff, strict"
 },
 "rounding_sensitive": {
  "n_children": 35,
  "of_which_classified_ID": 0,
  "by_reported_value": {
   "2005-06 LBXFER=10": 9,
   "2005-06 LBXFER=13": 1,
   "2007-08 LBXFER=10": 12,
   "2007-08 LBXFER=13": 2,
   "2009-10 LBXFER=11": 9,
   "2009-10 LBXFER=14": 2
  },
  "within_0.3_of_cutoff": 30
 },
 "simulation_summary": {
  "deterministic_prev_pct": 6.4,
  "params_only": {
   "prev": "7.3 (6.4-7.6)",
   "OR": "0.76 (0.70-0.76)"
  },
  "rounding_only": {
   "prev": "7.1 (6.8-7.4)",
   "OR": "0.73 (0.69-0.79)"
  },
  "params_and_rounding": {
   "prev": "7.1 (6.6-7.6)",
   "OR": "0.73 (0.68-0.80)"
  }
 },
 "note": "Simulation intervals are 2.5th-97.5th percentiles of assay-parameter and rounding draws; they are not sampling confidence intervals."
}
== screening_ipw
                  target                                   rule capacity             exam              ipw      ipw_minus_exam
    WHO ferritin cutoffs              Household food insecurity      25% 21.0 (16.6-25.7) 21.4 (17.6-25.8) +0.4 (-0.7 to +1.4)
    WHO ferritin cutoffs              Household food insecurity      35% 31.5 (27.7-35.6) 31.9 (28.6-35.7) +0.4 (-0.6 to +1.2)
    WHO ferritin cutoffs                   Income below poverty      25% 26.1 (21.1-32.9) 26.1 (20.7-32.9) -0.1 (-1.1 to +1.2)
    WHO ferritin cutoffs                   Income below poverty      35% 36.2 (30.8-43.2) 36.0 (31.2-42.3) -0.2 (-1.5 to +1.0)
    WHO ferritin cutoffs                       Age 12-35 months      25% 37.5 (31.4-44.1) 35.6 (30.2-41.0) -2.0 (-3.6 to -0.9)
    WHO ferritin cutoffs                       Age 12-35 months      35% 51.8 (43.5-60.1) 49.8 (42.2-57.5) -2.1 (-4.1 to -0.4)
    WHO ferritin cutoffs Age 12-35 months, then food insecurity      25% 37.1 (31.1-43.8) 34.9 (30.1-40.5) -2.1 (-3.9 to -0.9)
    WHO ferritin cutoffs Age 12-35 months, then food insecurity      35% 51.7 (43.3-60.1) 49.6 (42.3-57.3) -2.1 (-4.4 to +0.0)
Ferritin <=20 ug/L (AAP)              Household food insecurity      25% 23.6 (20.7-26.7) 23.4 (20.9-26.2) -0.2 (-0.8 to +0.5)
Ferritin <=20 ug/L (AAP)              Household food insecurity      35% 33.8 (31.3-36.5) 33.6 (31.5-36.0) -0.2 (-0.7 to +0.4)
Ferritin <=20 ug/L (AAP)                   Income below poverty      25% 24.2 (21.1-27.2) 23.7 (20.7-26.7) -0.6 (-1.0 to +0.1)
Ferritin <=20 ug/L (AAP)                   Income below poverty      35% 34.2 (31.0-37.3) 33.8 (31.0-36.6) -0.4 (-1.1 to +0.3)
Ferritin <=20 ug/L (AAP)                       Age 12-35 months      25% 36.6 (33.5-39.7) 35.1 (32.5-37.6) -1.5 (-2.3 to -0.8)
Ferritin <=20 ug/L (AAP)                       Age 12-35 months      35% 50.5 (46.3-54.8) 49.1 (45.4-52.6) -1.4 (-2.7 to -0.1)
Ferritin <=20 ug/L (AAP) Age 12-35 months, then food insecurity      25% 36.1 (32.9-39.4) 34.5 (31.6-37.1) -1.6 (-2.5 to -0.9)
Ferritin <=20 ug/L (AAP) Age 12-35 months, then food insecurity      35% 50.5 (46.4-54.7) 48.9 (45.2-52.4) -1.6 (-2.9 to -0.3)
Total body iron <0 mg/kg              Household food insecurity      25% 22.0 (17.4-27.7) 22.3 (18.2-27.3) +0.3 (-0.8 to +1.4)
Total body iron <0 mg/kg              Household food insecurity      35% 32.4 (28.4-37.3) 32.7 (29.1-37.0) +0.2 (-0.7 to +1.2)
Total body iron <0 mg/kg                   Income below poverty      25% 31.2 (25.5-38.7) 30.7 (24.6-38.6) -0.5 (-1.7 to +0.8)
Total body iron <0 mg/kg                   Income below poverty      35% 41.5 (35.5-49.7) 40.3 (34.7-47.9) -1.2 (-2.6 to +0.1)
Total body iron <0 mg/kg                       Age 12-35 months      25% 45.2 (38.9-52.7) 41.9 (36.4-47.9) -3.3 (-5.4 to -1.8)
Total body iron <0 mg/kg                       Age 12-35 months      35% 62.3 (53.4-71.7) 58.7 (51.0-67.1) -3.6 (-6.2 to -1.3)
Total body iron <0 mg/kg Age 12-35 months, then food insecurity      25% 44.6 (38.6-52.0) 41.2 (36.3-47.0) -3.4 (-5.6 to -1.8)
Total body iron <0 mg/kg Age 12-35 months, then food insecurity      35% 62.2 (53.1-71.7) 58.4 (50.8-66.7) -3.8 (-6.7 to -1.1)
                  target capacity weights                                                      contrast             difference  excludes_0
    WHO ferritin cutoffs      25%    exam              Household food insecurity minus random selection    -4.0 (-8.4 to +0.7)       False
    WHO ferritin cutoffs      25%     ipw              Household food insecurity minus random selection    -3.6 (-7.4 to +0.8)       False
    WHO ferritin cutoffs      25%    exam              Age 12-35 months minus Household food insecurity  +16.5 (+8.8 to +24.2)        True
    WHO ferritin cutoffs      25%     ipw              Age 12-35 months minus Household food insecurity  +14.1 (+6.7 to +20.6)        True
    WHO ferritin cutoffs      25%    exam Age 12-35 months, then food insecurity minus Age 12-35 months    -0.5 (-1.5 to +0.7)       False
    WHO ferritin cutoffs      25%     ipw Age 12-35 months, then food insecurity minus Age 12-35 months    -0.6 (-2.1 to +1.1)       False
    WHO ferritin cutoffs      25%    exam                   Income below poverty minus random selection    +1.1 (-3.9 to +7.9)       False
    WHO ferritin cutoffs      25%     ipw                   Income below poverty minus random selection    +1.1 (-4.3 to +7.9)       False
    WHO ferritin cutoffs      35%    exam              Household food insecurity minus random selection    -3.5 (-7.3 to +0.6)       False
    WHO ferritin cutoffs      35%     ipw              Household food insecurity minus random selection    -3.1 (-6.4 to +0.7)       False
    WHO ferritin cutoffs      35%    exam              Age 12-35 months minus Household food insecurity +20.3 (+10.9 to +29.1)        True
    WHO ferritin cutoffs      35%     ipw              Age 12-35 months minus Household food insecurity  +17.9 (+8.7 to +25.8)        True
    WHO ferritin cutoffs      35%    exam Age 12-35 months, then food insecurity minus Age 12-35 months    -0.2 (-0.9 to +0.1)       False
    WHO ferritin cutoffs      35%     ipw Age 12-35 months, then food insecurity minus Age 12-35 months    -0.2 (-0.7 to +0.4)       False
    WHO ferritin cutoffs      35%    exam                   Income below poverty minus random selection    +1.2 (-4.2 to +8.2)       False
    WHO ferritin cutoffs      35%     ipw                   Income below poverty minus random selection    +1.0 (-3.8 to +7.3)       False
Ferritin <=20 ug/L (AAP)      25%    exam              Household food insecurity minus random selection    -1.4 (-4.3 to +1.7)       False
Ferritin <=20 ug/L (AAP)      25%     ipw              Household food insecurity minus random selection    -1.6 (-4.1 to +1.2)       False
Ferritin <=20 ug/L (AAP)      25%    exam              Age 12-35 months minus Household food insecurity  +12.9 (+8.9 to +17.5)        True
Ferritin <=20 ug/L (AAP)      25%     ipw              Age 12-35 months minus Household food insecurity  +11.7 (+7.8 to +15.5)        True
Ferritin <=20 ug/L (AAP)      25%    exam Age 12-35 months, then food insecurity minus Age 12-35 months    -0.5 (-1.1 to +0.2)       False
Ferritin <=20 ug/L (AAP)      25%     ipw Age 12-35 months, then food insecurity minus Age 12-35 months    -0.6 (-1.6 to +0.4)       False
Ferritin <=20 ug/L (AAP)      25%    exam                   Income below poverty minus random selection    -0.8 (-3.9 to +2.2)       False
Ferritin <=20 ug/L (AAP)      25%     ipw                   Income below poverty minus random selection    -1.3 (-4.3 to +1.7)       False
Ferritin <=20 ug/L (AAP)      35%    exam              Household food insecurity minus random selection    -1.2 (-3.7 to +1.5)       False
Ferritin <=20 ug/L (AAP)      35%     ipw              Household food insecurity minus random selection    -1.4 (-3.5 to +1.0)       False
Ferritin <=20 ug/L (AAP)      35%    exam              Age 12-35 months minus Household food insecurity +16.7 (+11.7 to +21.8)        True
Ferritin <=20 ug/L (AAP)      35%     ipw              Age 12-35 months minus Household food insecurity +15.5 (+11.3 to +19.9)        True
Ferritin <=20 ug/L (AAP)      35%    exam Age 12-35 months, then food insecurity minus Age 12-35 months    -0.0 (-0.3 to +0.2)       False
Ferritin <=20 ug/L (AAP)      35%     ipw Age 12-35 months, then food insecurity minus Age 12-35 months    -0.2 (-0.5 to +0.1)       False
Ferritin <=20 ug/L (AAP)      35%    exam                   Income below poverty minus random selection    -0.8 (-4.0 to +2.3)       False
Ferritin <=20 ug/L (AAP)      35%     ipw                   Income below poverty minus random selection    -1.2 (-4.0 to +1.6)       False
Total body iron <0 mg/kg      25%    exam              Household food insecurity minus random selection    -3.0 (-7.6 to +2.7)       False
Total body iron <0 mg/kg      25%     ipw              Household food insecurity minus random selection    -2.7 (-6.8 to +2.3)       False
Total body iron <0 mg/kg      25%    exam              Age 12-35 months minus Household food insecurity +23.2 (+14.8 to +30.7)        True
Total body iron <0 mg/kg      25%     ipw              Age 12-35 months minus Household food insecurity +19.6 (+12.4 to +25.7)        True
Total body iron <0 mg/kg      25%    exam Age 12-35 months, then food insecurity minus Age 12-35 months    -0.6 (-1.8 to +0.7)       False
Total body iron <0 mg/kg      25%     ipw Age 12-35 months, then food insecurity minus Age 12-35 months    -0.7 (-2.2 to +1.1)       False
Total body iron <0 mg/kg      25%    exam                   Income below poverty minus random selection   +6.2 (+0.5 to +13.7)        True
Total body iron <0 mg/kg      25%     ipw                   Income below poverty minus random selection   +5.7 (-0.4 to +13.6)       False
Total body iron <0 mg/kg      35%    exam              Household food insecurity minus random selection    -2.6 (-6.6 to +2.3)       False
Total body iron <0 mg/kg      35%     ipw              Household food insecurity minus random selection    -2.3 (-5.9 to +2.0)       False
Total body iron <0 mg/kg      35%    exam              Age 12-35 months minus Household food insecurity +29.8 (+20.0 to +39.0)        True
Total body iron <0 mg/kg      35%     ipw              Age 12-35 months minus Household food insecurity +26.0 (+17.2 to +34.3)        True
Total body iron <0 mg/kg      35%    exam Age 12-35 months, then food insecurity minus Age 12-35 months    -0.1 (-0.6 to +0.2)       False
Total body iron <0 mg/kg      35%     ipw Age 12-35 months, then food insecurity minus Age 12-35 months    -0.3 (-0.8 to +0.4)       False
Total body iron <0 mg/kg      35%    exam                   Income below poverty minus random selection   +6.5 (+0.5 to +14.7)        True
Total body iron <0 mg/kg      35%     ipw                   Income below poverty minus random selection   +5.3 (-0.3 to +12.9)       False
Prevalence ID: 0.05830007 SE 0.005769895 df 102 
Model C (R): n = 3302  design df = 87 
                 beta     se      lo      hi df
food_insecure -0.3588 0.1683 -0.6944 -0.0232 87
n=3302; max |d beta| 3.86e-10; max |d SE| 8.95e-07; max |d CI| (log-odds) 3.66e-03; df py 102 vs R 87
prevalence py 0.058300 SE 0.005770 df 102
[1] "0.75 (0.53-1.06)"
[1] 0.1
List of 20
 $ examined              : int 7150
 $ with_blood            : int 4074
 $ crp_gt5_excluded      : int 223
 $ analytic              : int 3851
 $ analytic_by_cycle     :List of 6
  ..$ 2005-06: int 631
  ..$ 2007-08: int 638
  ..$ 2009-10: int 746
  ..$ 2015-16: int 705
  ..$ 2017-20: int 888
  ..$ 2021-23: int 243
 $ cases                 : num 235
 $ modelC_n              : int 3302
 $ modelC_cases          : num 202
 $ prevalence            : num 5.83
 $ prev_lo               : num 4.69
 $ prev_hi               : num 6.97
 $ df_prev               : int 102
 $ prev_by_age           :List of 3
  ..$ 3-5y: num 4.09
  ..$ 1y  : num 8.7
  ..$ 2y  : num 9.78
 $ OR_fi                 : num 0.699
 $ OR_lo                 : num 0.5
 $ OR_hi                 : num 0.976
 $ logOR                 : num -0.359
 $ se                    : num 0.168
 $ df_model              : int 87
 $ weighted_FI_pct_modelC: num 22.1
NULL
PASS ferritin 11.99 at 59 mo is ID
PASS ferritin 12.00 at 59 mo is not ID
PASS ferritin 14.99 at 60 mo is ID
PASS ferritin 15.00 at 60 mo is not ID
PASS Hb 10.49 at 23 mo anemic
PASS Hb 10.50 at 23 mo not anemic
PASS Hb 10.99 at 24 mo anemic
PASS Hb 11.49 at 60 mo anemic
PASS data ID matches WHO 2020 rule
PASS data anemia matches WHO 2024 rule
PASS Hitachi 10 -> e601 12.001 (~12.01)
PASS 2017-20 ferritin not converted
PASS analytic weights positive
PASS unique SEQN
PASS PSUs nested in strata (cycle-prefixed ids)
PASS every analytic PSU is in the full design
PASS every stratum has >= 2 PSUs
PASS food insecurity missing for 2021-23 (household scale not released)
PASS food insecurity NaN where FSDHH NaN
PASS WIC NaN preserved
PASS CRP-missing children retained, not given a value
PASS flow: 4074 - 223 = 3851
PASS flow: 3851 - 243 (2021-23) - 306 (missing covariates) = 3302
PASS four-level food security sums to association n
PASS random order finds exactly the capacity share
PASS perfect rule at capacity >= prevalence finds all cases
PASS revision-4 counts reconcile (3,813 = 3,608 + CRP>5)
PASS Hitachi 10 converts to 12.00094 (above 12, not ID under 60 mo)
PASS E170 11 converts to 12.0933
PASS Hitachi 9 converts below 12 (ID)
PASS Hitachi 13 converts to 15.49 (not ID at 60+ mo); E170 14 to 15.33
PASS AAP threshold inclusive: ferritin 20.0 counts
PASS harmonized ferritin recomputed from raw matches stored values
PASS 2005-2010 ferritin released as integers
PASS rounding-sensitive children are all currently not ID
PASS independent R build matches Python sample sizes
PASS independent R build matches Python cases
PASS independent R build OR matches Model C (0.70)
PASS IPW screening covers 3 definitions x 4 rules x 2 capacities
PASS age beats food insecurity under IPW in every definition and capacity

40 passed, 0 failed
EXIT 0
```
