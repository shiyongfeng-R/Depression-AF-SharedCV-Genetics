# Copy of mr_all() from ../../scripts/01_helpers.R; fix: MR-PRESSO row was dropped when the distortion test is absent (no outliers) because as.character(NULL) gave 0 rows.
mr_all <- function(h, presso = TRUE, nb = 3000) {
  out <- list(); k <- nrow(h); if (k < 1) return(NULL)
  library(MendelianRandomization)
  if (k == 1) { b <- h$by / h$bx; s <- abs(h$sy / h$bx); return(data.table(method = "Wald ratio", nsnp = 1, b = b, se = s, p = 2 * pnorm(-abs(b / s)))) }
  I <- mr_input(bx = h$bx, bxse = h$sx, by = h$by, byse = h$sy, snps = h$SNP)
  iv <- mr_ivw(I, model = "random"); out$ivw <- data.table(method = "IVW (MRE)", nsnp = k, b = iv@Estimate, se = iv@StdError, p = iv@Pvalue, Q = iv@Heter.Stat[1], Q_p = iv@Heter.Stat[2])
  ivf <- mr_ivw(I, model = "fixed"); out$ivwf <- data.table(method = "IVW (fixed)", nsnp = k, b = ivf@Estimate, se = ivf@StdError, p = ivf@Pvalue)
  if (k >= 3) { eg <- mr_egger(I); out$egger <- data.table(method = "MR-Egger", nsnp = k, b = eg@Estimate, se = eg@StdError.Est, p = eg@Pvalue.Est, egger_int = eg@Intercept, egger_int_p = eg@Pvalue.Int)
    wm <- mr_median(I, weighting = "weighted", iterations = 2000, seed = 20261205); out$wm <- data.table(method = "Weighted median", nsnp = k, b = wm@Estimate, se = wm@StdError, p = wm@Pvalue)
    rp <- tryCatch(mr.raps::mr.raps(data.frame(beta.exposure = h$bx, beta.outcome = h$by, se.exposure = h$sx, se.outcome = h$sy), diagnostics = FALSE, over.dispersion = TRUE, loss.function = "huber"), error = function(e) NULL)
    if (!is.null(rp)) out$raps <- data.table(method = "MR-RAPS (OD, Huber)", nsnp = k, b = rp$beta.hat, se = rp$beta.se, p = 2 * pnorm(-abs(rp$beta.hat / rp$beta.se))) }
  if (presso && k >= 4) {
    pr <- tryCatch({ df <- data.frame(bx = h$bx, by = h$by, sx = h$sx, sy = h$sy)
      suppressWarnings(MRPRESSO::mr_presso(BetaOutcome = "by", BetaExposure = "bx", SdOutcome = "sy", SdExposure = "sx", OUTLIERtest = TRUE, DISTORTIONtest = TRUE, data = df, NbDistribution = nb, SignifThreshold = 0.05, seed = 20261205)) }, error = function(e) NULL)
    if (!is.null(pr)) { mm <- pr$`Main MR results`; gp <- pr$`MR-PRESSO results`$`Global Test`$Pvalue
      nout <- length(pr$`MR-PRESSO results`$`Distortion Test`$`Outliers Indices`)
      dp <- tryCatch(pr$`MR-PRESSO results`$`Distortion Test`$Pvalue, error = function(e) NA)
      oc <- mm[2, ]; if (is.na(oc$`Causal Estimate`)) oc <- mm[1, ]
      out$presso <- data.table(method = ifelse(is.na(mm[2, "Causal Estimate"]), "MR-PRESSO (raw; no outliers)", "MR-PRESSO (outlier-corrected)"), nsnp = k - ifelse(is.na(mm[2, "Causal Estimate"]), 0, nout),
        b = oc$`Causal Estimate`, se = oc$Sd, p = oc$`P-value`, presso_global_p = as.character(gp), presso_n_outliers = ifelse(is.na(mm[2, "Causal Estimate"]), 0L, nout), presso_distortion_p = as.character(if (length(dp)) dp[1] else NA)) } }
  rbindlist(out, fill = TRUE) }
