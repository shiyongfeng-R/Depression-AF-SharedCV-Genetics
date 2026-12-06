# Supplementary Data 1: harmonized instrument-level data for depression liability -> AF, CAD, HF (v2 pipeline functions; summary data only).
source("/workspace/afdep_mr/v2/scripts/00_v2.R")
out <- list()
for (ex in c("mdd2025", "ipsych_exclukb")) { e0 <- read_sig(ex, 5e-8)
  for (ou in c("yuan", "ukbaf", "cad_aragam", "hf_henry")) {
    o <- read_snps(ou, e0$SNP); e <- e0[SNP %in% o$SNP & SNP %in% BIM$SNP]; cl <- clump(e, 5e-8, .001, 10000, paste0("sd1", ex, ou))
    h <- harmonise(e[SNP %in% cl], o); h[, `:=`(exposure = ex, outcome = ou)]; out[[length(out) + 1]] <- h; message(ex, " ", ou, " ", nrow(h)) } }
fwrite(rbindlist(out, fill = TRUE), "/workspace/afdep_mr/manuscript_v4/analysis/res/SD1_harmonized_ivs.csv")
