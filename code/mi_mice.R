# Multiple imputation by chained equations with variable-appropriate models (mice):
#   income-to-poverty ratio: predictive mean matching; food insecurity, WIC, insurance: logistic regression.
# Imputation predictors: outcome (ID), age in months, sex, race/ethnicity, survey cycle, log analysis weight and
# the other incomplete covariates. Survey design: weight and cycle enter the imputation model; each completed data set
# is analysed with the full NHANES design (strata, PSUs, weights; domain estimation); Rubin's rules with
# Barnard-Rubin degrees of freedom. 2005-2020 only (household food security is not released for 2021-23).
suppressMessages({library(survey); library(mice)})
d <- read.csv("data/nhanes_kids_1to5_all.csv", na.strings = c("", "NA"))
a <- read.csv("data/nhanes_analytic.csv", na.strings = c("", "NA"))
a <- a[a$cycle != "2021-23", ]
imp_dat <- data.frame(ID = a$ID, age_m = a$age_m, male = a$male, reth4 = factor(a$reth4), cycle = factor(a$cycle),
                      logw = log(a$w), pir = a$pir, food_insecure = factor(a$food_insecure), wic = factor(a$wic),
                      insured = factor(a$insured))
miss <- round(100 * colMeans(is.na(imp_dat)), 1)
meth <- make.method(imp_dat); meth[] <- ""
meth["pir"] <- "pmm"; meth[c("food_insecure", "wic", "insured")] <- "logreg"
M <- 20
imp <- mice(imp_dat, m = M, method = meth, maxit = 20, seed = 2026, printFlag = FALSE)
d <- d[d$w_mec > 0, ]
d$age_grp <- relevel(factor(d$age_grp), ref = "3-5y"); d$reth4 <- relevel(factor(d$reth4), ref = "NH White")
d$cycle <- relevel(factor(d$cycle), ref = "2017-20")
est <- c(); vv <- c()
for (m in 1:M) {
  cm <- complete(imp, m); cm$SEQN <- a$SEQN
  cm$pir_grp_i <- cut(cm$pir, c(-1, 0.999, 1.849, 3.499, 10), labels = c("<1.00", "1.00-1.84", "1.85-3.49", ">=3.50"))
  dd <- merge(d, data.frame(SEQN = cm$SEQN, fi_i = as.numeric(as.character(cm$food_insecure)), wic_i = as.numeric(as.character(cm$wic)),
                            ins_i = as.numeric(as.character(cm$insured)), pir_grp_i = cm$pir_grp_i), by = "SEQN", all.x = TRUE)
  dd$in_dom <- !is.na(dd$fi_i)
  dd$wt <- ifelse(dd$in_dom, dd$w, dd$w_mec)
  dd$pir_grp_i <- relevel(factor(dd$pir_grp_i), ref = ">=3.50")
  des <- svydesign(ids = ~psu, strata = ~strata, weights = ~wt, nest = TRUE, data = dd)
  fit <- svyglm(ID ~ fi_i + age_grp + male + reth4 + pir_grp_i + cycle + wic_i + ins_i, design = subset(des, in_dom),
                family = quasibinomial(), data = NULL)
  est[m] <- coef(fit)["fi_i"]; vv[m] <- vcov(fit)["fi_i", "fi_i"]; dfc <- degf(subset(des, in_dom))
}
qbar <- mean(est); W <- mean(vv); B <- var(est); Tv <- W + (1 + 1/M) * B
lam <- (1 + 1/M) * B / Tv; nu_old <- (M - 1) / lam^2; nu_obs <- (dfc + 1) / (dfc + 3) * dfc * (1 - lam); nu <- 1 / (1/nu_old + 1/nu_obs)
tq <- qt(0.975, nu)
res <- list(n = nrow(a), missing_pct = as.list(miss[c("pir", "food_insecure", "wic", "insured")]), imputations = M, iterations = 20,
            methods = "pir: predictive mean matching; food_insecure, wic, insured: logistic regression",
            OR = sprintf("%.2f (%.2f-%.2f)", exp(qbar), exp(qbar - tq * sqrt(Tv)), exp(qbar + tq * sqrt(Tv))),
            fmi = round(lam, 3), df = round(nu, 1), design_df = dfc)
cat(jsonlite::toJSON(res, auto_unbox = TRUE, pretty = TRUE), file = "results/mi_mice.json"); print(res$OR); print(res$fmi)
