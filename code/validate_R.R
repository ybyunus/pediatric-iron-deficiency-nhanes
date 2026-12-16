# Independent check of Model C and prevalence with R survey (domain estimation via subset of the full design)
suppressMessages(library(survey))
d <- read.csv("data/nhanes_kids_1to5_all.csv", na.strings = c("", "NA"))
a <- read.csv("data/nhanes_analytic.csv", na.strings = c("", "NA"))
d$in_analytic <- d$SEQN %in% a$SEQN
d <- d[d$w_mec > 0, ]                                  # all examined children; analytic children are a domain
d$wt <- ifelse(d$in_analytic, d$w, d$w_mec)            # analysis weight inside the domain
d$age_grp <- relevel(factor(d$age_grp), ref = "3-5y"); d$reth4 <- relevel(factor(d$reth4), ref = "NH White")
d$pir_grp <- relevel(factor(d$pir_grp), ref = ">=3.50"); d$cycle <- relevel(factor(d$cycle), ref = "2017-20")
des <- svydesign(ids = ~psu, strata = ~strata, weights = ~wt, nest = TRUE, data = d)
an <- subset(des, in_analytic)
p <- svymean(~ID, an, na.rm = TRUE); cat("Prevalence ID:", coef(p), "SE", SE(p), "df", degf(an), "\n")
cc <- subset(des, in_analytic & !is.na(ID) & !is.na(food_insecure) & !is.na(wic) & !is.na(insured) & !is.na(pir_grp))
m <- svyglm(ID ~ age_grp + male + reth4 + pir_grp + cycle + food_insecure + wic + insured, design = cc, family = quasibinomial())
dfm <- degf(cc); ci <- confint(m, df = dfm)
out <- data.frame(term = names(coef(m)), beta = coef(m), se = SE(m), lo = ci[, 1], hi = ci[, 2], df = dfm)
write.csv(out, "results/R_modelC.csv", row.names = FALSE)
cat("Model C (R): n =", sum(weights(cc, "sampling") > 0), " design df =", dfm, "\n"); print(round(out[out$term == "food_insecure", 2:6], 4))
