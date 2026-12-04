# Does the clustered bootstrap SE track the true spread in balanced (panel) and unbalanced (repeated cross-section)
# modes, with independent and strongly autocorrelated noise? Synthetic outcomes only; weights are the real fixed
# weights w (pre-period volumes, not outcomes). Prompted by a smoke test on randomised data (SE 2.9 where about 5-6
# was expected).   docker run ... lab-r-did:1 Rscript code/synthetic_se_modes.R -> results/tables/synthetic_se_modes.csv
source("code/did_lib.R")
library(parallel)
coh <- read.csv("results/tables/cohorts.csv", stringsAsFactors = FALSE); coh <- coh[coh$excluded == 0, ]
pres <- read.csv("data/missingness_surv.csv", stringsAsFactors = FALSE)
pan <- read.csv("data/panel.csv", stringsAsFactors = FALSE)
wreal <- sapply(coh$district, function(d) pan$w[pan$district == d & pan$indicator == "surv"][1])
sim2 <- function(seed, rho, s, missing) {
  set.seed(seed); TT <- T_MAIN; n <- nrow(coh)
  level <- rnorm(n, 60, 10); path <- cumsum(rnorm(TT, 0, 1))
  out <- vector("list", n)
  for (i in seq_len(n)) {
    eps <- numeric(TT); eps[1] <- rnorm(1, 0, s)
    for (t in 2:TT) eps[t] <- rho * eps[t - 1] + rnorm(1, 0, s * sqrt(1 - rho^2))
    g <- coh$g[i]; y <- level[i] + path + eps - 5 * ((1:TT) >= g)
    keep <- if (missing) pres$present[pres$district == coh$district[i]][1:TT] == 1 else rep(TRUE, TT)
    out[[i]] <- data.frame(id = i, t = 1:TT, y = y, g = ifelse(g > TT, 0, g), w = wreal[i])[keep, ]
  }
  do.call(rbind, out)
}
cfg <- expand.grid(rho = c(0, 0.9), missing = c(FALSE, TRUE)); cfg$s <- 8
tab <- list()
for (k in seq_len(nrow(cfg))) {
  c0 <- cfg[k, ]
  r <- mclapply(1:100, function(rep) {
    x <- est(sim2(7000 * k + rep, c0$rho, c0$s, c0$missing), bstrap = TRUE, biters = 499, seed = rep, pre = integer(0))
    c(att = x$overall, se = x$overall_se)
  }, mc.cores = 8)
  m <- do.call(rbind, r)
  tab[[k]] <- data.frame(rho = c0$rho, missing = c0$missing, s = c0$s, reps = nrow(m), sd_att = sd(m[, "att"]),
                         mean_se = mean(m[, "se"]), ratio = mean(m[, "se"]) / sd(m[, "att"]),
                         cov_t15 = mean(abs(m[, "att"] + 5) <= qt(0.975, 15) * m[, "se"]))
  print(tab[[k]])
}
write.csv(do.call(rbind, tab), "results/tables/synthetic_se_modes.csv", row.names = FALSE)
cat("done\n")
