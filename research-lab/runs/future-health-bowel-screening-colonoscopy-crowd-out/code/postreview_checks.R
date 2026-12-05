# Post-review checks (deviations.md D3; post-result, descriptive). Not a re-estimation of any preregistered statistic.
#   docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v $RUN:/work -w /work lab-r-did:1 Rscript code/postreview_checks.R
# 1. The missing half of secondary 3 (plan.md): average effect over e = -6..-1 in the anticipation-6 specification,
#    SE from the averaged influence function (same machinery as the pre-trend average), t(15) interval.
# 2. G2: ATT(g,t) cells identified and missing inside the primary's and H2's event window (e = 0..11, balanced cohorts).
source("code/did_lib.R")
library(jsonlite)
p <- read.csv("data/panel.csv", stringsAsFactors = FALSE)
out <- list()
r3 <- est(prep(p, "surv"), anticipation = 6, min_e = -18, pre = -6:-1)
df <- r3$n_treated_overall - 1
out$S3_pre_e_minus6_to_minus1 <- list(avg = r3$pt, se = r3$pt_se, t_df = df,
  ci95 = c(r3$pt - qt(0.975, df) * r3$pt_se, r3$pt + qt(0.975, df) * r3$pt_se))
for (ind in c("surv", "urg")) {
  r <- est(prep(p, ind), bstrap = FALSE)
  a <- r$att
  e <- a$t - a$group
  inwin <- e >= 0 & e <= 11 & a$group %in% r$cohorts_in_overall
  out[[paste0("attgt_cells_", ind)]] <- list(in_window = sum(inwin), identified = sum(inwin & !is.na(a$att)),
    missing = sum(inwin & is.na(a$att)),
    missing_cells = data.frame(g = a$group[inwin & is.na(a$att)], e = e[inwin & is.na(a$att)]))
}
write(toJSON(out, auto_unbox = TRUE, digits = NA, pretty = TRUE), "results/tables/postreview_checks.json")
print(out$S3_pre_e_minus6_to_minus1); print(sapply(out[-1], function(x) c(x$in_window, x$identified, x$missing)))
