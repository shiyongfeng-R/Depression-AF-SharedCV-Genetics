# v4 R2: reproduce the reported main IVW estimate (MDD2025 -> Yuan AF) from standardized summary files, without caches, and contrast instrument pools.
# Primary (as reported): candidate variants restricted to those present in Yuan AF, CAD (CARDIoGRAMplusC4D/Nikpay), CAD (FinnGen) and HF (FinnGen) and the LD reference
#   before clumping (stage2 common-pool design, so AF/CAD/HF estimates share instruments).
# Alternative: candidates restricted only to Yuan AF and the LD reference.
R0 <- "/workspace/afdep_mr"; setwd(R0)
source(file.path(R0, "scripts/00_config.R")); source(file.path(R0, "scripts/01_helpers.R"))
S2 <- file.path(R0, "stage2"); TMP <- file.path(R0, "manuscript_v4/analysis/tmp"); dir.create(TMP, showWarnings = FALSE)
gz <- function(id) { for (d in c(file.path(S2, "std"), file.path(R0, "feasibility/std"), STD)) { f <- file.path(d, paste0(id, ".tsv.gz")); if (file.exists(f)) return(f) }; NA }
source(file.path(S2, "scripts/helpers_s2.R")); suppressPackageStartupMessages(library(MendelianRandomization)); load_ref()
OU <- c("yuan", "cad_nikpay", "cad_fg", "hf_fg")
e <- read_sig("mdd2025", 5e-8); O <- lapply(OU, function(o) read_snps(o, e$SNP)); names(O) <- OU
ivw <- function(h) { x <- mr_ivw(mr_input(h$bx, h$sx, h$by, h$sy), model = "random"); data.table(b = x@Estimate, se = x@StdError, p = x@Pvalue, nIV = nrow(h), F_mean = mean((h$bx/h$sx)^2), OR = exp(x@Estimate), lci = exp(x@CILower), uci = exp(x@CIUpper)) }
common <- Reduce(intersect, c(list(e$SNP, BIM$SNP), lapply(O, `[[`, "SNP")))
cl1 <- clump(e[SNP %in% common], 5e-8, .001, 10000, "r2pool4"); h1 <- harmonise(e[SNP %in% cl1], O$yuan[SNP %in% common])
p2 <- intersect(intersect(e$SNP, BIM$SNP), O$yuan$SNP)
cl2 <- clump(e[SNP %in% p2], 5e-8, .001, 10000, "r2pool1"); h2 <- harmonise(e[SNP %in% cl2], O$yuan[SNP %in% p2])
res <- rbind(cbind(pool = "primary: present in Yuan AF, CAD (Nikpay), CAD (FinnGen), HF (FinnGen)", ivw(h1)), cbind(pool = "alternative: present in Yuan AF only", ivw(h2)))
print(res); fwrite(res, file.path(R0, "manuscript_v4/analysis/res/R2_ivw_instrument_pool.csv"))
fwrite(rbind(cbind(pool = "primary", h1), cbind(pool = "alternative", h2), fill = TRUE), file.path(R0, "manuscript_v4/analysis/res/R2_ivw_harmonised_ivs.csv"))
cat("only primary:", setdiff(h1$SNP, h2$SNP), "\nonly alternative:", setdiff(h2$SNP, h1$SNP), "\n"); print(sessionInfo())
