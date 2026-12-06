# v6 D2: parametric bootstrap of the decomposition (sensitivity check of the delta-method CIs): vech(S) ~ MVN(vech(S), V), 1000 draws, refit.
.libPaths(c("/workspace/afdep_mr/Rlib", .libPaths()))
suppressPackageStartupMessages({library(GenomicSEM); library(data.table); library(MASS); library(parallel)})
R0 <- "/workspace/afdep_mr"; O <- file.path(R0, "manuscript_v6/analysis/res"); r <- readRDS(file.path(O, "G2_ldsc.rds"))
source(file.path(R0, "v3/novel/scripts/sub_cov.R")); set.seed(20261206)
cvd4 <- "F =~ NA*cad_aragam + pad_mvp + hf_henry + stroke_gs\nF ~~ 1*F\ncad_aragam ~~ a*cad_aragam\npad_mvp ~~ b*pad_mvp\nhf_henry ~~ c*hf_henry\nstroke_gs ~~ d*stroke_gs\na > .0001\nb > .0001\nc > .0001\nd > .0001"
mods <- expand.grid(af = c("yuan", "ukbaf"), afhf = c(FALSE, TRUE), stringsAsFactors = FALSE)
B <- 1000; res <- list()
for (k in seq_len(nrow(mods))) { af <- mods$af[k]; afhf <- mods$afhf[k]
  m <- paste0(cvd4, "\n", af, " ~ bAF*F\n", af, " ~~ e*", af, "\ne > .0001\nD =~ NA*mdd2025\nD ~~ 1*D\nmdd2025 ~~ 0*mdd2025\nD ~~ cDF*F\n", if (afhf) paste0(af, " ~~ hf_henry\n") else "", "D ~~ psi*", af)
  s <- subcov(r, c("cad_aragam", "pad_mvp", "hf_henry", "stroke_gs", af, "mdd2025")); p <- nrow(s$S); vS <- s$S[lower.tri(s$S, diag = TRUE)]
  # vech order used by GenomicSEM V: column-major lower triangle (same as S[lower.tri(S, diag=TRUE)])
  draws <- mvrnorm(B, vS, s$V)
  one <- function(i) { S <- matrix(0, p, p); S[lower.tri(S, diag = TRUE)] <- draws[i, ]; S <- S + t(S) - diag(diag(S)); dimnames(S) <- dimnames(s$S)
    ss <- s; ss$S <- S; zz <- file(nullfile(), open = "wt"); sink(zz); sink(zz, type = "message")
    x <- tryCatch(suppressWarnings(usermodel(ss, estimation = "DWLS", model = m, std.lv = TRUE, CFIcalc = FALSE, imp_cov = FALSE)), error = function(e) NULL)
    sink(type = "message"); sink(); close(zz)
    if (is.null(x)) return(NULL); q <- as.data.table(x$results); g <- function(l, o, rr) as.numeric(q[op == o & ((lhs == l & rhs == rr) | (o == "~~" & lhs == rr & rhs == l))]$Unstand_Est)[1]
    b <- g(af, "~", "F"); e <- g(af, "~~", af); c0 <- g("D", "~~", "F"); ps <- g("D", "~~", af); if (anyNA(c(b, e, ps, c0))) return(NULL)
    data.table(draw = i, tot = (c0 * b + ps) / sqrt(b^2 + e), fac = c0 * b / sqrt(b^2 + e), res = ps / sqrt(b^2 + e), resrg = ps / sqrt(e)) }
  bt <- rbindlist(mclapply(seq_len(B), one, mc.cores = 4)); bt[, share := fac / tot]
  lab <- paste0(ifelse(af == "yuan", "primary", "ukbaf"), if (afhf) "|afhf" else "", "|b_free|mdd2025")
  q <- function(v) quantile(v, c(.025, .975), na.rm = TRUE)
  res[[k]] <- data.table(model = lab, n_ok = nrow(bt), fac_lo = q(bt$fac)[1], fac_hi = q(bt$fac)[2], res_lo = q(bt$res)[1], res_hi = q(bt$res)[2],
     resrg_lo = q(bt$resrg)[1], resrg_hi = q(bt$resrg)[2], share_lo = q(bt$share)[1], share_hi = q(bt$share)[2], tot_lo = q(bt$tot)[1], tot_hi = q(bt$tot)[2])
  print(res[[k]]) }
R <- rbindlist(res); fwrite(R, file.path(O, "D2_bootstrap.csv")); print(R); cat("DONE_D2\n")
