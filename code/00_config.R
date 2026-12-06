# Config: change ROOT / PLINK / REF via environment variables to rerun on the Mac, e.g.
#   AFDEP_ROOT=~/AFDep_MR AFDEP_PLINK=/path/plink AFDEP_REF=~/AFDep_MR/data/ref/eur_maf01 Rscript --vanilla scripts/02_mr.R
ROOT  <- path.expand(Sys.getenv("AFDEP_ROOT", "/workspace/afdep_mr"))
LIBS  <- strsplit(Sys.getenv("AFDEP_RLIBS", "/workspace/afdep_mr/Rlib:/workspace/incretin_af_mr/Rlib"), ":")[[1]]
.libPaths(c(LIBS[dir.exists(LIBS)], .libPaths()))
PLINK <- path.expand(Sys.getenv("AFDEP_PLINK", file.path(ROOT, "gwas/tools_plink1.9/plink")))
REF   <- path.expand(Sys.getenv("AFDEP_REF", file.path(ROOT, "data/ref/eur_maf01")))
STD   <- file.path(ROOT, "data/std"); RES <- file.path(ROOT, "results"); TMP <- file.path(ROOT, "data/tmp")
LDSC  <- path.expand(Sys.getenv("AFDEP_LDSC", file.path(ROOT, "gwas/LDSC_eur_w_ld_chr_1000G/eur_w_ld_chr")))
for (d in c(RES, TMP)) dir.create(d, showWarnings = FALSE, recursive = TRUE)
set.seed(20261205)
suppressPackageStartupMessages({ library(data.table) })
# dataset metadata (cases/controls from source papers / manifests; UKB AF split derived = unverified)
META <- data.table(
  id    = c("yuan","ukbaf","roselli","nielsen","howard","finngen_dep","mdd2025","bmi","sbp","smkinit"),
  trait = c("AF","AF","AF","AF","Depression","Depression","Depression","BMI","SBP","SmkInit"),
  label = c("AF Yuan2025 EUR noUKB (GCST90624413)","AF UKB Yuan2025 (GCST90624414)","AF Roselli2025 all-ancestry","AF Nielsen2018 (GCST006414)",
            "Depression Howard2019 PGC_139k+UKB (no 23andMe)","Depression FinnGen R12 F5_DEPRESSIO","MDD PGC MDD2025 EUR no23andMe noUKBB","BMI Yengo2018","SBP Evangelou2018","Smoking initiation GSCAN2019 (no 23andMe)"),
  binary = c(T,T,T,T,T,T,T,F,F,F),
  ncase = c(192851,36075,181446,60620,170756,59333,357636,NA,NA,NA),
  nctrl = c(1239541,371874,1468899,970216,329443,434831,1281936,NA,NA,NA),
  prev  = c(.02,.02,.02,.02,.15,.15,.15,NA,NA,NA),
  ukb   = c(F,T,T,T,T,F,F,T,T,T))
META[, ntot := ncase + nctrl]
