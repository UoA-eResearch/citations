# Estimator check on synthetic panels with a known answer (plan.md section 3). Uses the real cohort structure and the
# real presence/absence pattern of the surveillance indicator (data/missingness_surv.csv), but no real outcome values.
#   docker run ... lab-r-did:1 Rscript code/synthetic_check.R   -> results/tables/synthetic_check.csv, .json
# Outcome = district level + common time path (random walk) + AR(1) noise (rho 0.6, sd s) + tau for e >= 0, and in
# one setting an anticipation dip of -3 points in e = -6..-1 to see whether the pre-trend estimate detects it.
source("code/did_lib.R")
library(parallel)

coh <- read.csv("results/tables/cohorts.csv", stringsAsFactors = FALSE)
coh <- coh[coh$excluded == 0, ]
pres <- read.csv("data/missingness_surv.csv", stringsAsFactors = FALSE)
pres <- pres[pres$t <= T_MAIN & pres$district %in% coh$district, ]

sim <- function(seed, tau, s, dip = 0) {
  set.seed(seed)
  n <- nrow(coh); TT <- T_MAIN
  level <- rnorm(n, 60, 10)
  path <- cumsum(rnorm(TT, 0, 1))
  w <- exp(rnorm(n, 5, 0.8))
  rows <- vector("list", n)
  for (i in seq_len(n)) {
    eps <- numeric(TT); eps[1] <- rnorm(1, 0, s)
    for (t in 2:TT) eps[t] <- 0.6 * eps[t - 1] + rnorm(1, 0, s * sqrt(1 - 0.36))
    g <- coh$g[i]
    e <- (1:TT) - g
    y <- level[i] + path + eps + ifelse(e >= 0, tau, 0) + ifelse(e >= -6 & e <= -1, dip, 0)
    keep <- pres$present[pres$district == coh$district[i]][order(pres$t[pres$district == coh$district[i]])] == 1
    rows[[i]] <- data.frame(id = i, t = 1:TT, y = y, g = ifelse(g > TT, 0, g), w = w[i])[keep, ]
  }
  do.call(rbind, rows)
}

settings <- expand.grid(tau = c(0, -5), s = c(3, 8), dip = 0)
settings <- rbind(settings, data.frame(tau = -5, s = 3, dip = -3))
res <- list()
for (k in seq_len(nrow(settings))) {
  st <- settings[k, ]
  r <- mclapply(1:200, function(rep) {
    d <- sim(1000 * k + rep, st$tau, st$s, st$dip)
    x <- est(d, bstrap = FALSE)
    c(att = x$overall, se = x$overall_se, pt = x$pt, pt_se = x$pt_se)
  }, mc.cores = 8)
  m <- do.call(rbind, r)
  res[[k]] <- data.frame(tau = st$tau, s = st$s, dip = st$dip, reps = nrow(m),
                         mean_att = mean(m[, "att"]), bias = mean(m[, "att"]) - st$tau,
                         sd_att = sd(m[, "att"]), mean_se = mean(m[, "se"]),
                         coverage95 = mean(abs(m[, "att"] - st$tau) <= qnorm(0.975) * m[, "se"]),
                         mean_pt = mean(m[, "pt"]),
                         pt_flag_rate = mean(abs(m[, "pt"]) >= 2.5 & abs(m[, "pt"]) > qnorm(0.975) * m[, "pt_se"]))
  print(res[[k]])
}
tab <- do.call(rbind, res)
# one replicate through the bootstrap path, as used on the real data
d <- sim(99, -5, 3)
xb <- est(d, bstrap = TRUE, biters = 999)
boot <- list(att = xb$overall, se_boot = xb$overall_se, pt = xb$pt, pt_se_boot = xb$pt_se)
write.csv(tab, "results/tables/synthetic_check.csv", row.names = FALSE)
write(toJSON(list(settings = tab, bootstrap_replicate = boot), auto_unbox = TRUE, digits = NA, pretty = TRUE),
      "results/tables/synthetic_check.json")
cat("done\n")
