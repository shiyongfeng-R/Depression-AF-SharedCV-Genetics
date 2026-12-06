# v5 C1 (exploratory): common-factor GWAS of the 4-indicator CVD factor (CAD Aragam, PAD MVP PVD, HF HERMES, any stroke) on HapMap3 SNPs.
# Runs on the Mac in ~/AFDep_MR/v5_c1 only. Inputs: munged LDSC files (Z, N=effective N), 1000G EUR HM3 reference, LDSC covstruc.
.libPaths(c(file.path(Sys.getenv("HOME"), "AFDep_MR/memjobs/Rlib"), .libPaths()))
suppressPackageStartupMessages({library(GenomicSEM); library(data.table)})
W <- file.path(Sys.getenv("HOME"), "AFDep_MR/v5_c1"); setwd(W)
tr <- c("cad_aragam", "pad_mvp", "hf_henry", "stroke_gs")
s <- readRDS("covstruc_cvd4.rds")
if (!file.exists("cvd4_sumstats.rds")) {
  ss <- sumstats(files = paste0(tr, ".sumstats.gz"), ref = "ref_1000G_EUR_hm3.txt", trait.names = tr,
                 se.logit = rep(FALSE, 4), OLS = rep(FALSE, 4), linprob = rep(TRUE, 4), N = rep(NA, 4), info.filter = 0.6, maf.filter = 0.01, keep.indel = FALSE, parallel = TRUE, cores = 4)
  saveRDS(ss, "cvd4_sumstats.rds")
} else ss <- readRDS("cvd4_sumstats.rds")
cat("SNPs for factor GWAS:", nrow(ss), "\n")
t0 <- Sys.time()
res <- commonfactorGWAS(covstruc = s, SNPs = ss, estimation = "DWLS", cores = 10, toler = FALSE, SNPSE = FALSE, parallel = TRUE, GC = "standard", MPI = FALSE)
cat("elapsed", format(Sys.time() - t0), "\n")
fwrite(as.data.table(res), "cvd4_commonfactorGWAS.tsv.gz", sep = "\t")
cat("DONE\n")
