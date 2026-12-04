# Coverage of the clustered multiplier bootstrap used on the real data (plan.md section 0), on synthetic panels from
# code/synthetic_check.R (real cohort structure and missingness, no real outcome values). Added after the analytic-SE
# runs of synthetic_check.R showed under-coverage (0.875 at nominal 0.95 with noise sd 3), before any real outcome.
#   docker run ... lab-r-did:1 Rscript code/synthetic_bootstrap.R   -> results/tables/synthetic_bootstrap.csv
source("code/did_lib.R")
library(parallel)
src <- readLines("code/synthetic_check.R")
eval(parse(text = src[1:grep("^settings <-", src)[1] - 1]))   # coh, pres and sim() only

settings <- data.frame(tau = c(-5, 0), s = c(3, 8))
res <- list()
for (k in seq_len(nrow(settings))) {
  st <- settings[k, ]
  r <- mclapply(1:100, function(rep) {
    d <- sim(50000 + 1000 * k + rep, st$tau, st$s)
    x <- est(d, bstrap = TRUE, biters = 499, seed = rep)
    c(att = x$overall, se = x$overall_se, pt = x$pt, pt_se = x$pt_se)
  }, mc.cores = 8)
  m <- do.call(rbind, r)
  res[[k]] <- data.frame(tau = st$tau, s = st$s, reps = nrow(m), mean_att = mean(m[, "att"]),
                         sd_att = sd(m[, "att"]), mean_se_boot = mean(m[, "se"]),
                         coverage95 = mean(abs(m[, "att"] - st$tau) <= qnorm(0.975) * m[, "se"]),
                         sd_pt = sd(m[, "pt"]), mean_pt_se_boot = mean(m[, "pt_se"]),
                         pt_flag_rate = mean(abs(m[, "pt"]) >= 2.5 & abs(m[, "pt"]) > qnorm(0.975) * m[, "pt_se"]))
  print(res[[k]])
}
# anticipation check: a -3 dip in e = -6..-1 biases the g-1 baseline; anticipation = 6 (base g-7) should recover tau
r <- mclapply(1:100, function(rep) {
  d <- sim(70000 + rep, -5, 3, dip = -3)
  c(main = est(d, bstrap = FALSE)$overall, ant6 = est(d, bstrap = FALSE, anticipation = 6, min_e = -18)$overall)
}, mc.cores = 8)
m <- do.call(rbind, r)
res[[length(res) + 1]] <- data.frame(tau = -5, s = 3, reps = nrow(m), mean_att = mean(m[, "ant6"]),
                                     sd_att = sd(m[, "ant6"]), mean_se_boot = NA, coverage95 = NA, sd_pt = NA,
                                     mean_pt_se_boot = NA, pt_flag_rate = NA)
cat("dip -3, tau -5: main spec mean", mean(m[, "main"]), "| anticipation 6 mean", mean(m[, "ant6"]), "\n")
write.csv(do.call(rbind, res), "results/tables/synthetic_bootstrap.csv", row.names = FALSE)
cat("done\n")
