# v6 E3b: step 4 of E3 (SEM refit) from the FRESH LDSC object written by E3 step 3 (E3_ldsc.rds); E3 stopped at step 4 because
# GenomicSEM returns Unstand_SE as character. Steps 1-3 (MD5, munging, LDSC) are in E3_e2e_primary.R / E3.log.
.libPaths(c("/workspace/afdep_mr/Rlib", .libPaths()))
suppressPackageStartupMessages({library(GenomicSEM); library(data.table)})
R0 <- "/workspace/afdep_mr"; O <- file.path(R0, "manuscript_v6/analysis/e2e"); t0 <- Sys.time()
r <- readRDS(file.path(O, "E3_ldsc.rds"))
# 4. SEM refit (same syntax as published G2/G2b)
source(file.path(R0, "v3/novel/scripts/sub_cov.R"))
cvd4 <- "F =~ NA*cad_aragam + pad_mvp + hf_henry + stroke_gs\nF ~~ 1*F\ncad_aragam ~~ a*cad_aragam\npad_mvp ~~ b*pad_mvp\nhf_henry ~~ c*hf_henry\nstroke_gs ~~ d*stroke_gs\na > .0001\nb > .0001\nc > .0001\nd > .0001"
res <- list()
for (af in c("yuan", "ukbaf")) for (afhf in c(FALSE, TRUE)) {
  m <- paste0(cvd4, "\n", af, " ~ F\n", af, " ~~ e*", af, "\ne > .0001\nD =~ NA*mdd2025\nD ~~ 1*D\nmdd2025 ~~ 0*mdd2025\nD ~~ F\n", if (afhf) paste0(af, " ~~ hf_henry\n") else "", "D ~~ ", af)
  s <- subcov(r, c("cad_aragam", "pad_mvp", "hf_henry", "stroke_gs", af, "mdd2025"))
  f <- usermodel(s, estimation = "DWLS", model = m, std.lv = TRUE, CFIcalc = TRUE, imp_cov = FALSE)
  p <- as.data.table(f$results); for (cc in c("Unstand_Est", "Unstand_SE", "STD_Genotype", "STD_Genotype_SE", "STD_All")) set(p, j = cc, value = as.numeric(p[[cc]])); fd <- p[op == "~~" & ((lhs == "D" & rhs == "F") | (lhs == "F" & rhs == "D"))]; rr <- p[op == "~~" & ((lhs == "D" & rhs == af) | (lhs == af & rhs == "D"))]; ee <- p[lhs == af & op == "~~" & rhs == af]; lam <- p[lhs == af & op == "~" & rhs == "F"]
  k <- rr$STD_All / rr$Unstand_Est; se <- abs(rr$Unstand_SE * k)
  res[[length(res) + 1]] <- data.table(model = paste0(ifelse(af == "yuan", "primary", "ukbaf"), if (afhf) "|afhf" else "", "|b_free|mdd2025"),
    chisq = f$modelfit$chisq, df = f$modelfit$df, CFI = f$modelfit$CFI, SRMR = f$modelfit$SRMR, rg_DF = fd$STD_All, rg_DF_se = fd$STD_Genotype_SE,
    AF_loading = lam$STD_Genotype, AF_loading_se = lam$STD_Genotype_SE, resid_rg = rr$STD_All, resid_lo = rr$STD_All - 1.959964 * se, resid_hi = rr$STD_All + 1.959964 * se,
    tot = (fd$Unstand_Est * lam$Unstand_Est + rr$Unstand_Est) / sqrt(lam$Unstand_Est^2 + ee$Unstand_Est), fac = fd$Unstand_Est * lam$Unstand_Est / sqrt(lam$Unstand_Est^2 + ee$Unstand_Est), res = rr$Unstand_Est / sqrt(lam$Unstand_Est^2 + ee$Unstand_Est),
    obs_rg = cov2cor(s$S)["mdd2025", af]) }
RES <- rbindlist(res); RES[, var_expl := AF_loading^2]
pub <- rbind(fread(file.path(R0, "manuscript_v6/analysis/res/G2_summary_v5.csv")), fill = TRUE)
cmpS <- merge(RES, pub[, .(model, chisq_pub = chisq, CFI_pub = CFI, rg_DF_pub = rg_DF, resid_rg_pub = resid_rg, resid_lo_pub = resid_lo, resid_hi_pub = resid_hi)], by = "model")
cmpS[, `:=`(d_rg_DF = rg_DF - rg_DF_pub, d_resid = resid_rg - resid_rg_pub, d_CFI = CFI - CFI_pub, d_chisq = chisq - chisq_pub)]
D1 <- fread(file.path(R0, "manuscript_v6/analysis/res/D1_decomposition.csv"))[, .(model, tot_pub = tot, fac_pub = fac, res_pub = res)]
cmpS <- merge(cmpS, D1, by = "model"); cmpS[, `:=`(d_tot = tot - tot_pub, d_fac = fac - fac_pub, d_res = res - res_pub)]
cmpS[, absdiff := pmax(abs(d_rg_DF), abs(d_resid), abs(d_CFI), abs(d_tot), abs(d_fac), abs(d_res))]
# published LDSC h2/rg vs fresh
ids <- colnames(r$S); pubr <- readRDS(file.path(R0, "manuscript_v6/analysis/res/G2_ldsc.rds"))
pc <- cov2cor(pubr$S); dimnames(pc) <- list(colnames(pubr$S), colnames(pubr$S)); nc <- cov2cor(r$S); dimnames(nc) <- list(ids, ids)
ph <- setNames(diag(pubr$S), colnames(pubr$S)); nh <- setNames(diag(r$S), ids)
ld <- rbindlist(lapply(ids, function(i) data.table(trait = i, h2_new = nh[i], h2_pub = ph[i], max_abs_d_rg = max(abs(nc[i, ids] - pc[i, ids])))))
print(ld); fwrite(ld, file.path(O, "E3_ldsc_compare.csv"))
print(cmpS); fwrite(cmpS, file.path(O, "E3_sem_compare.csv")); print(cmpS[, .(model, rg_DF, rg_DF_pub, resid_rg, resid_rg_pub, tot, fac, res, absdiff)])
cat("ELAPSED_MIN", round(as.numeric(difftime(Sys.time(), t0, units = "mins")), 1), "\n"); print(sessionInfo()); cat("DONE_E3b\n")
