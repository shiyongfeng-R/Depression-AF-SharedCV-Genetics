# v6.1 D3: refit of the already-specified primary and UKB AF models (without / with the post hoc AF–HF residual covariance), same
# specification as D1, only to extract (i) fit indices, (ii) the AF–HF residual covariance, (iii) correlation-scale residual matrices.
# No new model is introduced. Same stored LDSC matrices (G2_ldsc.rds).
.libPaths(c("/workspace/afdep_mr/Rlib", .libPaths()))
suppressPackageStartupMessages({library(GenomicSEM); library(data.table)})
R0 <- "/workspace/afdep_mr"; O <- file.path(R0, "manuscript_v6_1/analysis/res"); r <- readRDS(file.path(O, "G2_ldsc.rds"))
source(file.path(R0, "v3/novel/scripts/sub_cov.R"))
cvd4 <- function(cad, pad, hf, st) paste0("F =~ NA*", cad, " + ", pad, " + ", hf, " + ", st, "\nF ~~ 1*F\n", paste0(c(cad, pad, hf, st), " ~~ ", c("a", "b", "c", "d"), "*", c(cad, pad, hf, st), collapse = "\n"), "\na > .0001\nb > .0001\nc > .0001\nd > .0001")
combos <- list(primary = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_henry", st = "stroke_gs", af = "yuan"),
               ukbaf = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_henry", st = "stroke_gs", af = "ukbaf"))
z <- qnorm(.975); fits <- list(); covs <- list(); resid <- list()
for (cn in names(combos)) { x <- combos[[cn]]; af <- x[["af"]]; base <- cvd4(x["cad"], x["pad"], x["hf"], x["st"]); dep <- "mdd2025"
  vars <- c(x[c("cad", "pad", "hf", "st")], af, dep)
  s <- subcov(r, vars)
  for (afhf in c(FALSE, TRUE)) {
    m <- paste0(base, "\n", af, " ~ bAF*F\n", af, " ~~ e*", af, "\ne > .0001\nD =~ NA*", dep, "\nD ~~ 1*D\n", dep, " ~~ 0*", dep, "\nD ~~ cDF*F\n",
      if (afhf) paste0(af, " ~~ ", x[["hf"]], "\n") else "", "D ~~ psi*", af, "\n",
      "tot := (cDF*bAF + psi)/sqrt(bAF^2 + e)\nfac := cDF*bAF/sqrt(bAF^2 + e)\nres := psi/sqrt(bAF^2 + e)")
    f <- usermodel(s, estimation = "DWLS", model = m, std.lv = TRUE, CFIcalc = TRUE, imp_cov = TRUE)
    lab <- paste0(cn, "|", if (afhf) "c_afhf" else "b_noafhf", "|", dep)
    fm <- f$modelfit
    Sobs <- s$S[vars, vars]; Imp <- f$resid_cov[[1]][vars, vars]
    Ro <- cov2cor(Sobs); Ri <- cov2cor(Imp); Rres <- Ro - Ri
    lt <- lower.tri(Rres, diag = TRUE); srmr_chk <- sqrt(mean(Rres[lt]^2))
    fits[[lab]] <- data.table(model = lab, set = cn, afhf = afhf, chisq = fm$chisq, df = fm$df, chisq_df = fm$chisq / fm$df, AIC = fm$AIC, CFI = fm$CFI, SRMR = fm$SRMR, srmr_from_residuals = srmr_chk, n_moments = 21)
    p <- as.data.table(f$results)
    if (afhf) { q <- p[(lhs == af & rhs == x[["hf"]]) | (lhs == x[["hf"]] & rhs == af)][op == "~~"]
      est <- as.numeric(q$Unstand_Est); se <- as.numeric(q$Unstand_SE)
      covs[[lab]] <- data.table(model = lab, set = cn, est = est, se = se, lo = est - z * se, hi = est + z * se, p = 2 * pnorm(-abs(est / se)), std_all = as.numeric(q$STD_All)) }
    d <- as.data.table(as.table(Rres)); setnames(d, c("row", "col", "resid")); d[, model := lab]; resid[[lab]] <- d
    cat(lab, "done; SRMR", fm$SRMR, "check", srmr_chk, "\n") } }
fwrite(rbindlist(fits), file.path(O, "D3_fit.csv")); fwrite(rbindlist(covs), file.path(O, "D3_afhf_cov.csv")); fwrite(rbindlist(resid), file.path(O, "D3_corr_residuals.csv"))
print(rbindlist(fits)); print(rbindlist(covs)); print(sessionInfo())
