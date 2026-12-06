# v5 C1 (exploratory): common-factor GWAS of the 4-indicator CVD factor on HapMap3 SNPs, run on the box
# (Mac GenomicSEM 0.0.5 build fails in .rearrange: 'ReorderModel not found'; box GenomicSEM da95d43 works).
.libPaths(c("/workspace/afdep_mr/Rlib", .libPaths()))
suppressPackageStartupMessages({library(GenomicSEM); library(data.table)})
W <- "/workspace/afdep_mr/manuscript_v5/analysis/c1/xfer"; setwd(W)
tr <- c("cad_aragam", "pad_mvp", "hf_henry", "stroke_gs"); s <- readRDS("covstruc_cvd4.rds")
if (!file.exists("cvd4_sumstats.rds")) {
  for (i in tr) { x <- fread(paste0(i, ".sumstats.gz")); x <- x[!is.na(Z)]; x[, `:=`(effect = Z, P = 2*pnorm(-abs(Z)))]; fwrite(x[, .(SNP, A1, A2, effect, P, N)], paste0(i, "_zp.txt"), sep = "\t") }
  ss <- sumstats(files = paste0(tr, "_zp.txt"), ref = "ref_1000G_EUR_hm3.txt", trait.names = tr, se.logit = rep(FALSE, 4), OLS = rep(FALSE, 4), linprob = rep(TRUE, 4), N = rep(NA, 4), info.filter = 0.6, maf.filter = 0.01, keep.indel = FALSE, parallel = FALSE)
  saveRDS(ss, "cvd4_sumstats.rds")
} else ss <- readRDS("cvd4_sumstats.rds")
cat("SNPs:", nrow(ss), "\n")
t0 <- Sys.time(); tst <- commonfactorGWAS(covstruc = s, SNPs = ss[1:2000, ], estimation = "DWLS", cores = 6, toler = FALSE, SNPSE = FALSE, parallel = TRUE, GC = "standard", MPI = FALSE)
cat("TEST 2000 elapsed", format(Sys.time() - t0), "\n"); print(head(as.data.frame(tst), 2))
t0 <- Sys.time()
res <- commonfactorGWAS(covstruc = s, SNPs = ss, estimation = "DWLS", cores = 6, toler = FALSE, SNPSE = FALSE, parallel = TRUE, GC = "standard", MPI = FALSE)
cat("elapsed", format(Sys.time() - t0), "\n")
fwrite(as.data.table(res), "cvd4_commonfactorGWAS.tsv.gz", sep = "\t"); cat("DONE\n")
