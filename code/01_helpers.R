# Helpers: streaming reads, clumping (plink 1.9), harmonisation, MR methods, Steiger, power.
gz <- function(id) file.path(STD, paste0(id, ".tsv.gz"))
fix_p <- function(d) { d[, `:=`(BETA = as.numeric(BETA), SE = as.numeric(SE), EAF = suppressWarnings(as.numeric(EAF)))]
  d[, P := suppressWarnings(as.numeric(P))]; d[is.na(P) | P <= 0, P := 2 * pnorm(-abs(BETA / SE))]
  d <- d[is.finite(BETA) & is.finite(SE) & SE > 0]; d[order(P)][!duplicated(SNP)] }
# genome-wide significant rows via |z| threshold (works when P column is missing/underflowed)
read_sig <- function(id, p = 5e-8) { zt <- qnorm(p / 2, lower.tail = FALSE)
  fix_p(fread(cmd = sprintf("gzip -dc %s | awk -F'\\t' 'NR==1 || ($6>0 && ($5/$6>%f || $5/$6<-%f))'", gz(id), zt, zt), colClasses = list(character = c("SNP","EA","OA","EAF","P")))) }
read_snps <- function(id, snps) { f <- tempfile(tmpdir = TMP); writeLines(unique(snps), f)
  d <- fread(cmd = sprintf("gzip -dc %s | awk -F'\\t' 'NR==FNR{a[$1];next} FNR==1 || ($1 in a)' %s -", gz(id), f), colClasses = list(character = c("SNP","EA","OA","EAF","P")))
  unlink(f); fix_p(d) }
BIM <- NULL; FRQ <- NULL
load_ref <- function() { if (is.null(BIM)) { BIM <<- fread(paste0(REF, ".bim"), header = FALSE, select = c(1,2,4,5,6), col.names = c("CHR","SNP","POS","A1","A2"))
  FRQ <<- fread(paste0(REF, ".frq"), select = c("SNP","A1","MAF")); setkey(BIM, SNP); setkey(FRQ, SNP) }; invisible(TRUE) }
clump <- function(d, p1 = 5e-8, r2 = 0.001, kb = 10000, tag = "c") {
  d <- d[P < p1]; if (!nrow(d)) return(character()); if (nrow(d) == 1) return(d$SNP)
  f <- file.path(TMP, tag); fwrite(d[, .(SNP, P)], paste0(f, ".in"), sep = "\t")
  system2(PLINK, c("--bfile", REF, "--clump", paste0(f, ".in"), "--clump-p1", p1, "--clump-p2", 1, "--clump-r2", r2, "--clump-kb", kb, "--memory", 3000, "--threads", 2, "--out", f), stdout = FALSE, stderr = FALSE)
  if (!file.exists(paste0(f, ".clumped"))) return(character())
  x <- fread(paste0(f, ".clumped")); unlink(list.files(TMP, paste0("^", tag, "\\."), full.names = TRUE)); x$SNP }
comp <- function(a) chartr("ACGT", "TGCA", a)
# harmonise outcome (o) to exposure (e); both have SNP EA OA EAF BETA SE P
harmonise <- function(e, o, pal_lo = .42, pal_hi = .58) {
  m <- merge(e, o, by = "SNP", suffixes = c(".e", ".o"))
  if (!nrow(m)) return(m)
  load_ref(); m[, ref_af := NA_real_]
  # fill missing EAF from 1000G EUR (relative to exposure EA)
  fr <- FRQ[m$SNP]; m[, ref_af := ifelse(fr$A1 == EA.e, fr$MAF, ifelse(fr$A1 == OA.e | comp(fr$A1) == OA.e, 1 - fr$MAF, ifelse(comp(fr$A1) == EA.e, fr$MAF, NA)))]
  m[is.na(EAF.e), EAF.e := ref_af]
  same <- m$EA.e == m$EA.o & m$OA.e == m$OA.o; flip <- m$EA.e == m$OA.o & m$OA.e == m$EA.o
  cs <- m$EA.e == comp(m$EA.o) & m$OA.e == comp(m$OA.o); cf <- m$EA.e == comp(m$OA.o) & m$OA.e == comp(m$EA.o)
  pal <- (m$EA.e == comp(m$OA.e))
  m[, keep := same | flip | cs | cf]; m[, pal := pal]; m[, same_ := same]
  m[, sgn := ifelse(same | cs, 1, -1)]
  m[pal == TRUE, sgn := ifelse(same_, 1, -1)]          # palindromic: use literal labels first
  m[, EAFo_al := ifelse(sgn == 1, EAF.o, 1 - EAF.o)]
  # palindromic: drop if MAF ambiguous; infer strand from allele frequency when outcome EAF available
  m[pal == TRUE, keep := !is.na(EAF.e) & (EAF.e < pal_lo | EAF.e > pal_hi)]
  m[pal == TRUE & keep & !is.na(EAFo_al) & abs(EAF.e - EAFo_al) > abs(EAF.e - (1 - EAFo_al)), sgn := -sgn]
  m <- m[keep == TRUE]; m[, BETA.o := sgn * BETA.o]
  m[, .(SNP, EA = EA.e, OA = OA.e, EAF = EAF.e, bx = BETA.e, sx = SE.e, px = P.e, by = BETA.o, sy = SE.o, py = P.o, nx = N.e, ny = N.o, pal)] }
r_bin <- function(b, af, nca, nco, prev) { af[is.na(af)] <- .3
  suppressMessages(TwoSampleMR::get_r_from_lor(b, af, nca, nco, prev, model = "logit", correction = FALSE)) }
r_cont <- function(b, se, n) { z <- b / se; sqrt(z^2 / (z^2 + n - 2)) }
add_r <- function(h, ex, ou) { me <- META[id == ex]; mo <- META[id == ou]
  h[, rx := if (me$binary) r_bin(bx, EAF, me$ncase, me$nctrl, me$prev) else r_cont(bx, sx, nx)]
  h[, ry := if (mo$binary) r_bin(by, EAF, mo$ncase, mo$nctrl, mo$prev) else r_cont(by, sy, ny)]
  h[, Nx := if (me$binary) me$ntot else nx][, Ny := if (mo$binary) mo$ntot else ny]
  h[, steiger_ok := rx^2 > ry^2]; h }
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
steiger_global <- function(h) { st <- TwoSampleMR::mr_steiger(h$px, h$py, h$Nx, h$Ny, h$rx, h$ry)
  data.table(steiger_r2x = sum(h$rx^2), steiger_r2y = sum(h$ry^2), steiger_correct_dir = st$correct_causal_direction, steiger_p = st$steiger_test) }
power_tab <- function(h, ou, se_ivw, alpha = c(.025, .05)) { mo <- META[id == ou]
  K <- mo$ncase / mo$ntot; vg <- sum(2 * h$EAF * (1 - h$EAF) * h$bx^2, na.rm = TRUE)
  se_an <- 1 / sqrt(mo$ntot * K * (1 - K) * vg)
  rbindlist(lapply(alpha, function(a) { z <- qnorm(1 - a / 2); zb <- qnorm(.8)
    pw <- function(s, or) pnorm(abs(log(or)) / s - z) + pnorm(-abs(log(or)) / s - z)
    data.table(alpha = a, var_g_explained = vg, se_analytic = se_an, se_ivw_fixed = se_ivw,
      power_OR1.05 = pw(se_an, 1.05), power_OR1.10 = pw(se_an, 1.10), power_OR1.20 = pw(se_an, 1.20),
      MDOR80_analytic = exp((z + zb) * se_an), MDOR80_empirical = exp((z + zb) * se_ivw),
      MDOR80_per_doubling_analytic = exp((z + zb) * se_an * log(2))) })) }
