# Figures for report.md (base R graphics, in Docker: lab-r-did:1). Reads results/tables and data/panel.csv.
#   docker run ... lab-r-did:1 Rscript code/figures.R  -> results/figures/*.png with .txt captions
es <- read.csv("results/tables/event_study.csv", stringsAsFactors = FALSE)
res <- jsonlite::fromJSON("results/tables/did_results.json")
crit <- qt(0.975, 15)
ink <- "#1f2a33"; acc <- "#1b6f8a"; mut <- "#8a96a0"

# 1. event studies, e = -24..24
png("results/figures/fig1_event_study.png", width = 2400, height = 900, res = 200)
par(mfrow = c(1, 3), mar = c(4.2, 4.2, 2.6, 0.8), col.axis = ink, col.lab = ink, fg = ink)
labs <- c(surv = "Surveillance colonoscopy", urg = "Urgent colonoscopy", nonurg = "Non-urgent colonoscopy")
for (ind in names(labs)) {
  d <- es[es$spec == paste0("S2_event_", ind), ]
  lo <- d$att - crit * d$se; hi <- d$att + crit * d$se
  plot(d$e, d$att, ylim = range(c(lo, hi, 0), na.rm = TRUE), pch = 19, cex = 0.7, col = acc,
       xlab = "Months since the district joined the screening programme",
       ylab = "Change in share seen within target (points)", main = labs[ind], font.main = 1, las = 1)
  abline(h = 0, col = mut); abline(v = -0.5, lty = 2, col = mut)
  segments(d$e, lo, d$e, hi, col = acc)
}
dev.off()
writeLines(paste(
  "Event-time effects of district go-live on the share of colonoscopies done within the target wait,",
  "by colonoscopy type (Callaway-Sant'Anna, not-yet-treated comparison, base month g-1, weighted by",
  "pre-period volume, Waitemata excluded, January 2015 to April 2022). Points are effects in percentage points",
  "relative to the month before go-live; bars are pointwise 95% intervals (clustered bootstrap SE x t(15)).",
  "Later event times rest on fewer, earlier cohorts. Secondary S2 of plan.md; not the primary statistic."),
  "results/figures/fig1_event_study.txt")

# 2. H3 per-district change (age-58 wave)
p <- read.csv("data/panel.csv", stringsAsFactors = FALSE)
s <- p[p$indicator == "surv" & !is.na(p$y), ]
inwin <- function(m, a, b) m >= a & m <= b
dd <- do.call(rbind, lapply(split(s, s$district), function(x) data.frame(
  district = x$district[1], early = x$early58[1], w = x$w[1],
  change = mean(x$y[inwin(x$month, "2025-10", "2026-02")]) - mean(x$y[inwin(x$month, "2024-10", "2025-02")]))))
dd <- dd[order(dd$early, dd$change), ]
write.csv(dd, "results/tables/h3_per_district.csv", row.names = FALSE)
png("results/figures/fig2_age58_change.png", width = 1600, height = 1200, res = 200)
par(mar = c(4.2, 10, 2.6, 1), col.axis = ink, col.lab = ink, fg = ink)
col <- ifelse(dd$early == 1, acc, mut)
plot(dd$change, seq_len(nrow(dd)), pch = 19, col = col, yaxt = "n", ylab = "",
     xlab = "Change in surveillance share within 84 days (points)",
     main = "Oct 2025-Feb 2026 vs Oct 2024-Feb 2025", font.main = 1, las = 1)
axis(2, at = seq_len(nrow(dd)), labels = dd$district, las = 1, cex.axis = 0.8)
abline(v = 0, col = mut)
for (e in 0:1) { x <- dd[dd$early == e, ]; abline(v = weighted.mean(x$change, x$w), lty = 2, col = if (e) acc else mut) }
legend("bottomright", c("Age 58 offered from Oct 2025", "Not yet offered"), pch = 19, col = c(acc, mut), bty = "n", cex = 0.8)
dev.off()
writeLines(paste(
  "Change in each district's surveillance share within 84 days, October 2025 to February 2026 against the",
  "same months a year earlier. Blue: the nine districts that began inviting 58-year-olds in October 2025;",
  "grey: the other eleven. Dashed lines: volume-weighted group means (their difference is D in H3).",
  "All 20 districts, including Waitemata. Exact permutation test over all 167,960 ways to pick nine districts."),
  "results/figures/fig2_age58_change.txt")

# 3. randomisation distribution of the primary statistic
ri <- read.csv("results/tables/ri_permutations.csv")
obs <- res$H1_surveillance$att_0_11
png("results/figures/fig3_randomisation.png", width = 1400, height = 1000, res = 200)
par(mar = c(4.2, 4.2, 2.6, 1), col.axis = ink, col.lab = ink, fg = ink)
hist(ri$att_0_11, breaks = 50, col = "#c9d6de", border = "white", main = "Go-live months shuffled among districts",
     font.main = 1, xlab = "ATT(0-11) with shuffled go-live months (points)", las = 1)
abline(v = obs, col = acc, lwd = 2)
dev.off()
writeLines(paste0(
  "Primary statistic ATT(0-11) recomputed after randomly reassigning the 19 districts' go-live months ",
  "(2,000 permutations, secondary S6). Blue line: the observed value (", sprintf("%.2f", obs), " points)."),
  "results/figures/fig3_randomisation.txt")
cat("figures done\n")
