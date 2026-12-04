# Estimation helpers for plan.md section 0 (Callaway & Sant'Anna 2021 via the `did` package). Sourced by
# did_analysis.R and synthetic_check.R. Runs in Docker (code/Dockerfile), no credentials.
suppressPackageStartupMessages({
  library(did)
  library(jsonlite)
})

T_MAIN <- 88    # 2022-04: the month before the last cohort (Bay of Plenty, 2022-05) goes live
T_PRECOVID <- 62  # 2020-02

# rows of one outcome, excluding Waitemata; cohorts treated after the window become never-treated (g = 0)
prep <- function(p, ind, yname = "y", last_t = T_MAIN) {
  d <- p[p$indicator == ind & p$excluded == 0 & p$t <= last_t, ]
  d <- d[!is.na(d[[yname]]), ]
  d$g[d$g > last_t] <- 0
  d
}

# ATT(g,t) and the dynamic aggregation; returns the primary statistic, the pre-trend average and event-time effects
est <- function(d, yname = "y", weighted = TRUE, anticipation = 0, bstrap = TRUE, biters = 9999,
                min_e = -12, max_e = 11, balance_e = 11, pre = -12:-2, seed = 20261205) {
  set.seed(seed)
  a <- att_gt(yname = yname, tname = "t", idname = "id", gname = "g", data = d,
              control_group = "notyettreated", est_method = "dr", base_period = "universal",
              anticipation = anticipation, allow_unbalanced_panel = TRUE,
              weightsname = if (weighted) "w" else NULL, clustervars = "id",
              bstrap = bstrap, biters = biters, cband = FALSE, print_details = FALSE)
  set.seed(seed)
  ag <- aggte(a, type = "dynamic", min_e = min_e, max_e = max_e, balance_e = balance_e, na.rm = TRUE,
              bstrap = bstrap, biters = biters, cband = FALSE)
  e <- ag$egt
  # pre-trend average over `pre`: mean of the event-time effects, SE from the averaged influence function
  sel <- which(e %in% pre)
  pt <- NA_real_; pt_se <- NA_real_
  if (length(sel) > 0) {
    pt <- mean(ag$att.egt[sel])
    psi <- rowMeans(ag$inf.function$dynamic.inf.func.e[, sel, drop = FALSE])
    if (bstrap) {
      set.seed(seed)
      pt_se <- did:::mboot(psi, DIDparams = a$DIDparams)$se
    } else {
      pt_se <- sqrt(mean(psi^2) / length(psi))
    }
  }
  list(att = a, agg = ag,
       overall = ag$overall.att, overall_se = ag$overall.se,
       pt = pt, pt_se = pt_se,
       es = data.frame(e = e, att = ag$att.egt, se = ag$se.egt),
       n_units = length(unique(d$id)), n_rows = nrow(d),
       cohorts_in_overall = if (is.null(balance_e)) NULL else sort(unique(d$g[d$g > 0 & d$g + balance_e <= max(d$t)])),
       n_treated_overall = if (is.null(balance_e)) NA else length(unique(d$id[d$g > 0 & d$g + balance_e <= max(d$t)])))
}

# D2: critical values from t with (treated districts in the overall estimate - 1) degrees of freedom, because the
# clustered multiplier bootstrap under-covered with normal critical values on synthetic panels (0.885-0.91 at 0.95)
summ <- function(r) {
  df <- r$n_treated_overall - 1
  z95 <- qt(0.975, df); z90 <- qt(0.95, df)
  list(att_0_11 = r$overall, se = r$overall_se,
       ci95 = c(r$overall - z95 * r$overall_se, r$overall + z95 * r$overall_se),
       ci90 = c(r$overall - z90 * r$overall_se, r$overall + z90 * r$overall_se),
       pretrend_avg = r$pt, pretrend_se = r$pt_se,
       pretrend_ci95 = c(r$pt - z95 * r$pt_se, r$pt + z95 * r$pt_se),
       n_units = r$n_units, n_rows = r$n_rows, cohorts_in_overall = r$cohorts_in_overall,
       n_treated_overall = r$n_treated_overall, t_df = df)
}
