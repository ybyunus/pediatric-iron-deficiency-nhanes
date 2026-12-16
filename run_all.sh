#!/usr/bin/env bash
# Rebuild all results from public data. Run from this folder.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p raw results data docs
B=https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public
get() { [ -s "raw/$2.xpt" ] || curl -sf --max-time 600 -o "raw/$2.xpt" "$B/$1/DataFiles/$2.xpt"; }
for spec in "2005 _D" "2007 _E" "2009 _F" "2015 _I" "2017 P_" "2021 _L"; do
  set -- $spec; y=$1; s=$2
  for f in DEMO FERTIN CBC FSQ HIQ TFR DR1TOT DR1IFF DBQ; do
    if [ "$s" = "P_" ]; then get "$y" "P_$f"; else get "$y" "$f$s"; fi
  done
  case $s in _D|_E|_F) get "$y" "CRP$s";; _I|_L) get "$y" "HSCRP$s";; P_) get "$y" "P_HSCRP";; esac
done
for d in "2005 DSQ1_D" "2007 DSQTOT_E" "2009 DSQTOT_F" "2015 DSQTOT_I" "2017 P_DSQTOT" "2021 DSQTOT_L" "2005 MCQ_D" "2007 MCQ_E" "2009 MCQ_F" "2015 MCQ_I" "2017 P_MCQ" "2021 MCQ_L"; do
  set -- $d; mkdir -p raw2; [ -s "raw2/$2.xpt" ] || curl -sf --max-time 600 -o "raw2/$2.xpt" "$B/$1/DataFiles/$2.xpt"
done
# independent validation sample: NHANES 1999-2004 (ferritin, CBC, CRP, food security)
for d in "1999 DEMO" "2001 DEMO_B" "2003 DEMO_C" "1999 LAB06" "2001 L06_B" "2003 L06TFR_C" "1999 LAB25" "2001 L25_B" "2003 L25_C" "1999 LAB11" "2001 L11_B" "2003 L11_C" "1999 FSQ" "2001 FSQ_B" "2003 FSQ_C"; do
  set -- $d; mkdir -p raw3; [ -s "raw3/$2.xpt" ] || curl -sf --max-time 600 -o "raw3/$2.xpt" "$B/$1/DataFiles/$2.xpt"
done
for s in build design analyze diet mediation breastfeeding childfs programs sensitivity table1 figures fig_prevalence robustness dag extended revision3 revision4 harmonization_check screening_ipw capacity mnar nonresponse_anchor validation_1999_2004 revision10 mnar_joint revision11 idna fig_rev9; do
  echo "== $s"; python3 -W ignore code/$s.py
done
Rscript code/validate_R.R && python3 -W ignore code/compare_R.py
Rscript code/mi_mice.R
Rscript code/independent_build.R
# quantile-regression bootstrap: 1,000 replicates, about 20 minutes (set SKIP_QR=1 to reuse results/quantile_boot.json)
[ "${SKIP_QR:-0}" = 1 ] || python3 -W ignore code/qr_boot.py 1000
python3 -W ignore tests/test_checks.py
