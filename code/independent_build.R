# Independent reconstruction of the analytic sample and primary estimates directly from raw NHANES XPT files in R.
# Written separately from build.py (it does not read any Python output); compared with the Python results afterwards.
suppressMessages({library(haven); library(survey)})
options(survey.lonely.psu = "fail")
rd <- function(base, suf) { f <- if (suf == "P_") paste0("raw/P_", base, ".xpt") else paste0("raw/", base, suf, ".xpt"); as.data.frame(read_xpt(f)) }
cyc <- list(list("2005-06", "_D", 2, "WTMEC2YR", "CRP", "LBXCRP", 10), list("2007-08", "_E", 2, "WTMEC2YR", "CRP", "LBXCRP", 10),
            list("2009-10", "_F", 2, "WTMEC2YR", "CRP", "LBXCRP", 10), list("2015-16", "_I", 2, "WTMEC2YR", "HSCRP", "LBXHSCRP", 1),
            list("2017-20", "P_", 3.2, "WTMECPRP", "HSCRP", "LBXHSCRP", 1), list("2021-23", "_L", 2, "WTMEC2YR", "HSCRP", "LBXHSCRP", 1))
TOT <- 13.2; out <- list()
for (cc in cyc) {
  nm <- cc[[1]]; s <- cc[[2]]
  dm <- rd("DEMO", s); dm <- dm[dm$RIDSTATR == 2 & dm$RIDAGEYR >= 1 & dm$RIDAGEYR <= 5, ]
  agem <- if ("RIDEXAGM" %in% names(dm)) dm$RIDEXAGM else if ("RIDAGEEX" %in% names(dm)) dm$RIDAGEEX else dm$RIDAGEMN
  agem <- ifelse(is.na(agem), dm$RIDAGEYR * 12 + 6, agem)
  d <- data.frame(SEQN = dm$SEQN, cycle = nm, age_y = dm$RIDAGEYR, age_m = agem, male = as.numeric(dm$RIAGENDR == 1), reth = dm$RIDRETH1,
                  pir = dm$INDFMPIR, wmec = dm[[cc[[4]]]] * cc[[3]] / TOT, strata = paste(nm, dm$SDMVSTRA), psu = paste(nm, dm$SDMVSTRA, dm$SDMVPSU))
  fe <- rd("FERTIN", s); d <- merge(d, fe[, intersect(c("SEQN", "LBXFER", "WTPH2YR"), names(fe))], by = "SEQN", all.x = TRUE)
  d <- merge(d, rd("CBC", s)[, c("SEQN", "LBXHGB")], by = "SEQN", all.x = TRUE)
  cr <- rd(cc[[5]], s); cr$crp <- cr[[cc[[6]]]] * cc[[7]]; d <- merge(d, cr[, c("SEQN", "crp")], by = "SEQN", all.x = TRUE)
  fs <- rd("FSQ", s); fs$fsdhh <- if ("FSDHH" %in% names(fs)) fs$FSDHH else NA
  fs$wic <- ifelse((if ("FSQ162" %in% names(fs)) fs$FSQ162 else fs$FSD162) == 1, 1, ifelse((if ("FSQ162" %in% names(fs)) fs$FSQ162 else fs$FSD162) == 2, 0, NA))
  d <- merge(d, fs[, c("SEQN", "fsdhh", "wic")], by = "SEQN", all.x = TRUE)
  hq <- rd("HIQ", s); hq$insured <- ifelse(hq$HIQ011 == 1, 1, ifelse(hq$HIQ011 == 2, 0, NA)); d <- merge(d, hq[, c("SEQN", "insured")], by = "SEQN", all.x = TRUE)
  if (!"WTPH2YR" %in% names(d)) d$WTPH2YR <- NA
  out[[nm]] <- d
}
d <- do.call(rbind, out)
d$w <- ifelse(d$cycle == "2021-23", ifelse(is.na(d$WTPH2YR), 0, d$WTPH2YR) * 2 / TOT, d$wmec)
# ferritin to Cobas e601 scale (NCHS FERTIN_F and FERTIN_I equations)
h <- d$cycle %in% c("2005-06", "2007-08"); e <- ifelse(h, 10^(0.989 * log10(d$LBXFER) + 0.049), d$LBXFER)
d$fer <- ifelse(d$cycle %in% c("2005-06", "2007-08", "2009-10"), 0.2243 + 1.079 * e, d$LBXFER)
d$ID <- as.numeric(d$fer < ifelse(d$age_m < 60, 12, 15))
d$fi <- ifelse(is.na(d$fsdhh), NA, as.numeric(d$fsdhh %in% c(3, 4)))
d$age_grp <- relevel(factor(ifelse(d$age_m < 24, "1y", ifelse(d$age_m < 36, "2y", "3-5y"))), ref = "3-5y")
d$reth4 <- relevel(factor(c("Hispanic", "Hispanic", "NH White", "NH Black", "Other")[d$reth]), ref = "NH White")
d$pir_grp <- relevel(cut(d$pir, c(-1, 0.999, 1.849, 3.499, 10), labels = c("<1.00", "1.00-1.84", "1.85-3.49", ">=3.50")), ref = ">=3.50")
d$cycle_f <- relevel(factor(d$cycle), ref = "2017-20")
d$blood <- !is.na(d$LBXFER) & !is.na(d$LBXHGB) & d$w > 0
d$analytic <- d$blood & !(d$crp > 5 & !is.na(d$crp))
d$modelC <- d$analytic & d$cycle != "2021-23" & !is.na(d$fi) & !is.na(d$wic) & !is.na(d$insured) & !is.na(d$pir_grp)
d$wt <- ifelse(d$analytic, d$w, d$wmec)
des <- svydesign(ids = ~psu, strata = ~strata, weights = ~wt, nest = TRUE, data = d[d$wmec > 0, ])
an <- subset(des, analytic); p <- svymean(~ID, an); dfp <- degf(an)
mc <- subset(des, modelC)
m <- svyglm(ID ~ fi + age_grp + male + reth4 + pir_grp + cycle_f + wic + insured, design = mc, family = quasibinomial())
dfm <- degf(mc); b <- coef(m)["fi"]; se <- SE(m)["fi"]
pr <- svyby(~ID, ~age_grp, an, svymean)
res <- list(examined = sum(d$wmec > 0), with_blood = sum(d$blood), crp_gt5_excluded = sum(d$blood & !d$analytic), analytic = sum(d$analytic),
            analytic_by_cycle = as.list(table(d$cycle[d$analytic])), cases = sum(d$ID[d$analytic]), modelC_n = sum(d$modelC), modelC_cases = sum(d$ID[d$modelC]),
            prevalence = round(100 * coef(p)[[1]], 3), prev_lo = round(100 * (coef(p)[[1]] - qt(0.975, dfp) * SE(p)[[1]]), 3), prev_hi = round(100 * (coef(p)[[1]] + qt(0.975, dfp) * SE(p)[[1]]), 3), df_prev = dfp,
            prev_by_age = as.list(round(100 * coef(pr), 3)),
            OR_fi = round(exp(b)[[1]], 4), OR_lo = round(exp(b - qt(0.975, dfm) * se)[[1]], 4), OR_hi = round(exp(b + qt(0.975, dfm) * se)[[1]], 4), logOR = round(b[[1]], 6), se = round(se[[1]], 6), df_model = dfm,
            weighted_FI_pct_modelC = round(100 * coef(svymean(~fi, mc))[[1]], 3))
cat(jsonlite::toJSON(res, auto_unbox = TRUE, pretty = TRUE), file = "results/independent_build_R.json"); print(str(res))
