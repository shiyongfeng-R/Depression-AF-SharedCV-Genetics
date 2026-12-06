# v2 config: read-only use of earlier std files; all new outputs under v2/
R0 <- "/workspace/afdep_mr"; setwd(R0)
source(file.path(R0, "scripts/00_config.R")); source(file.path(R0, "scripts/01_helpers.R")); source(file.path(R0, "stage2/scripts/helpers_s2.R"))
V2 <- file.path(R0, "v2"); OUT <- file.path(V2, "results"); TMP <- file.path(V2, "tmp")
gz <- function(id) { for (d in c(file.path(V2, "std"), file.path(R0, "stage2/std"), file.path(R0, "feasibility/std"), STD)) { f <- file.path(d, paste0(id, ".tsv.gz")); if (file.exists(f)) return(f) }; NA }
suppressPackageStartupMessages(library(MendelianRandomization)); load_ref()
PM <- rbind(fread(file.path(R0, "scripts/pheno_meta.tsv")), data.table(
  id = c("cad_aragam", "hf_henry", "cad_nikpay", "cad_fg", "hf_fg", "htn_fg", "t2d_xue", "insomnia", "sleepdur", "bmi", "sbp", "lsi"),
  ncase = c(181522, 139533, 60801, 56650, 37653, 154630, 62892, NA, NA, NA, NA, NA),
  nctrl = c(984168, 1568809, 123504, 443698, 462695, 345634, 596424, NA, NA, NA, NA, NA),
  K = c(.06, .02, .06, .06, .02, .3, .1, NA, NA, NA, NA, NA), ntot = NA, group = "v2", label = c("CAD Aragam 2022 (incl UKB)", "HF Henry 2025 HERMES (incl UKB)", "CAD Nikpay 2015", "CAD FinnGen R12", "HF FinnGen R12", "Hypertension FinnGen R12 I9_HYPTENS", "T2D Xue 2018 (incl UKB)", "Insomnia Lane 2019 UKB", "Sleep duration Dashti 2019 UKB", "BMI Yengo 2018", "SBP Evangelou 2018", "LSI Wootton 2019")), fill = TRUE)
PM[is.na(ntot), ntot := ncase + nctrl]
if (!file.exists(file.path(V2, "pheno_meta_v2.tsv"))) fwrite(PM, file.path(V2, "pheno_meta_v2.tsv"), sep = "\t")
