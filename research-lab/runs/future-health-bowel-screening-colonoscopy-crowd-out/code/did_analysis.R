# Preregistered go-live analysis (plan.md sections 1-2): H1, H2 and secondaries 1-10.
#   docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v $RUN:/work -w /work lab-r-did:1 Rscript code/did_analysis.R
# Inputs: data/panel.csv (code/build_panel.py). Outputs: results/tables/did_results.json, event_study.csv,
# attgt_surv.csv, ri_permutations.csv; results/env.txt.
source("code/did_lib.R")
library(parallel)
# smoke-test knobs (defaults are the preregistered values)
BITERS <- as.integer(Sys.getenv("BITERS", "9999"))
NPERM <- as.integer(Sys.getenv("NPERM", "2000"))

p <- read.csv("data/panel.csv", stringsAsFactors = FALSE)
p$waitlist_log <- ifelse(is.na(p$waitlist), NA, log1p(p$waitlist))
dir.create("results/tables", showWarnings = FALSE, recursive = TRUE)
writeLines(c(R.version.string, paste("did", as.character(packageVersion("did"))),
             paste("run at", format(Sys.time(), tz = "Pacific/Auckland", usetz = TRUE))), "results/env.txt")

out <- list()
es_all <- list()
run <- function(name, d, ...) {
  cat(name, ": ", nrow(d), " rows, ", length(unique(d$id)), " districts\n", sep = "")
  r <- est(d, biters = BITERS, ...)
  out[[name]] <<- summ(r)
  es_all[[name]] <<- cbind(spec = name, r$es)
  invisible(r)
}

# H1 (primary) and H2
r_surv <- run("H1_surveillance", prep(p, "surv"))
run("H2_urgent", prep(p, "urg"))
# secondaries
run("S1_nonurgent", prep(p, "nonurg"))
run("S3_surveillance_anticipation6", prep(p, "surv"), anticipation = 6, min_e = -18)
run("S3b_urgent_anticipation6", prep(p, "urg"), anticipation = 6, min_e = -18)   # D1: H2 consistency check
s4 <- prep(p, "surv", last_t = T_PRECOVID)
run("S4_surveillance_precovid", s4)
run("S5_surveillance_unweighted", prep(p, "surv"), weighted = FALSE)
wl <- p[p$indicator == "surv" & p$excluded == 0 & p$t <= T_MAIN & !is.na(p$waitlist_log), ]
wl$g[wl$g > T_MAIN] <- 0
run("S7_surveillance_waitlist_log", wl, yname = "waitlist_log", weighted = FALSE)
su <- prep(p, "surv"); ur <- prep(p, "urg")
m <- merge(su, ur[, c("id", "t", "y")], by = c("id", "t"), suffixes = c("", "_urg"))
m$y_diff <- m$y - m$y_urg
run("S8_surveillance_minus_urgent", m, yname = "y_diff")
run("S9_placebo_ct", prep(p, "ct"))
run("S9_placebo_mri", prep(p, "mri"))
# S2: event studies over e = -24..24 (all cohorts, no balancing)
for (ind in c("surv", "urg", "nonurg")) {
  r <- est(prep(p, ind), min_e = -24, max_e = 24, balance_e = NULL, biters = BITERS)
  es_all[[paste0("S2_event_", ind)]] <- cbind(spec = paste0("S2_event_", ind), r$es)
}
write.csv(do.call(rbind, es_all), "results/tables/event_study.csv", row.names = FALSE)

# S10: cohort detail of the primary
a <- r_surv$att
attgt <- data.frame(g = a$group, t = a$t, e = a$t - a$group, att = a$att, se = a$se)
write.csv(attgt, "results/tables/attgt_surv.csv", row.names = FALSE)
out$S10_identified_post_cells <- sum(attgt$e >= 0 & !is.na(attgt$att))

# S6: randomisation inference, 2,000 permutations of the 19 districts' cohort months (point estimate only)
d0 <- prep(p, "surv")
units <- unique(p[p$indicator == "surv" & p$excluded == 0, c("id", "g")])
set.seed(20261205)
perms <- lapply(seq_len(NPERM), function(i) sample(units$g))
ri <- unlist(mclapply(seq_along(perms), function(i) {
  map <- setNames(perms[[i]], units$id)
  d <- d0
  d$g <- map[as.character(d$id)]
  d$g[d$g > T_MAIN] <- 0
  r <- tryCatch(est(d, bstrap = FALSE, pre = integer(0)), error = function(e) NULL)
  if (is.null(r)) NA_real_ else r$overall
}, mc.cores = 8))
write.csv(data.frame(perm = seq_along(ri), att_0_11 = ri), "results/tables/ri_permutations.csv", row.names = FALSE)
obs <- out$H1_surveillance$att_0_11
out$S6_randomisation <- list(n_perm = length(ri), n_failed = sum(is.na(ri)),
                             p_two_sided = mean(abs(ri[!is.na(ri)]) >= abs(obs)))

write(toJSON(out, auto_unbox = TRUE, digits = NA, pretty = TRUE), "results/tables/did_results.json")
cat("done\n")
