# Coverage of candidate critical values for the clustered bootstrap SE (z; t with 18 df = 19 clusters - 1; t with 15
# df = 16 treated clusters - 1), on 200 synthetic replicates per setting (no real outcome values). Run after
# synthetic_bootstrap.R showed 0.85-0.91 coverage with z at nominal 0.95.
#   docker run ... lab-r-did:1 Rscript code/synthetic_bootstrap_t.R -> results/tables/synthetic_bootstrap_t.csv, _reps.csv
source("code/did_lib.R")
library(parallel)
src <- readLines("code/synthetic_check.R")
eval(parse(text = src[1:grep("^settings <-", src)[1] - 1]))
settings <- data.frame(tau = c(-5, 0, -5), s = c(3, 8, 8))
reps <- list(); tab <- list()
for (k in seq_len(nrow(settings))) {
  st <- settings[k, ]
  r <- mclapply(1:200, function(rep) {
    d <- sim(90000 + 1000 * k + rep, st$tau, st$s)
    x <- est(d, bstrap = TRUE, biters = 499, seed = rep, pre = integer(0))
    c(att = x$overall, se = x$overall_se)
  }, mc.cores = 8)
  m <- as.data.frame(do.call(rbind, r)); m$tau <- st$tau; m$s <- st$s
  reps[[k]] <- m
  cov <- function(crit) mean(abs(m$att - st$tau) <= crit * m$se)
  tab[[k]] <- data.frame(tau = st$tau, s = st$s, reps = nrow(m), sd_att = sd(m$att), mean_se = mean(m$se),
                         cov_z = cov(qnorm(0.975)), cov_t18 = cov(qt(0.975, 18)), cov_t15 = cov(qt(0.975, 15)),
                         cov90_z = cov(qnorm(0.95)), cov90_t18 = cov(qt(0.95, 18)))
  print(tab[[k]])
}
write.csv(do.call(rbind, reps), "results/tables/synthetic_bootstrap_reps.csv", row.names = FALSE)
write.csv(do.call(rbind, tab), "results/tables/synthetic_bootstrap_t.csv", row.names = FALSE)
cat("done\n")
