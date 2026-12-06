# v6 E3c: diagnostic for the small Yuan-AF differences in E3/E3b. Fresh LDSC exactly as E3 step 3, except Yuan AF uses the munged file
# originally used for publication (data/ldsc/yuan.sumstats.gz, which retains 9,926 duplicated rsIDs); then the same SEM refit.
.libPaths(c("/workspace/afdep_mr/Rlib", .libPaths()))
suppressPackageStartupMessages({library(GenomicSEM); library(data.table)})
R0 <- "/workspace/afdep_mr"; O <- file.path(R0, "manuscript_v6/analysis/e2e"); MD <- file.path(O, "munged"); LD <- file.path(R0, "gwas/LDSC_eur_w_ld_chr_1000G/eur_w_ld_chr")
ids <- c("cad_aragam", "pad_mvp", "hf_henry", "stroke_gs", "yuan", "mdd2025"); K <- c(.06, .05, .02, .03, .02, .15)
fs <- file.path(MD, paste0(ids, ".sumstats.gz")); fs[5] <- file.path(R0, "data/ldsc/yuan.sumstats.gz")
r <- ldsc(traits = fs, sample.prev = rep(.5, 6), population.prev = K, ld = LD, wld = LD, trait.names = ids, ldsc.log = file.path(O, "E3c_ldsc"))
cvd4 <- "F =~ NA*cad_aragam + pad_mvp + hf_henry + stroke_gs\nF ~~ 1*F\ncad_aragam ~~ a*cad_aragam\npad_mvp ~~ b*pad_mvp\nhf_henry ~~ c*hf_henry\nstroke_gs ~~ d*stroke_gs\na > .0001\nb > .0001\nc > .0001\nd > .0001"
pub <- fread(file.path(R0, "manuscript_v6/analysis/res/G2_summary_v5.csv")); out <- list()
for (afhf in c(FALSE, TRUE)) {
  m <- paste0(cvd4, "\nyuan ~ F\nyuan ~~ e*yuan\ne > .0001\nD =~ NA*mdd2025\nD ~~ 1*D\nmdd2025 ~~ 0*mdd2025\nD ~~ F\n", if (afhf) "yuan ~~ hf_henry\n" else "", "D ~~ yuan")
  f <- usermodel(r, estimation = "DWLS", model = m, std.lv = TRUE, CFIcalc = TRUE, imp_cov = FALSE); p <- as.data.table(f$results)
  st <- function(a, b) as.numeric(p[op == "~~" & ((lhs == a & rhs == b) | (lhs == b & rhs == a))]$STD_All)
  k <- if (afhf) "primary|afhf|b_free|mdd2025" else "primary|b_free|mdd2025"; pp <- pub[model == k]
  out[[length(out) + 1]] <- data.table(model = k, CFI = f$modelfit$CFI, CFI_pub = pp$CFI, rg_DF = st("D", "F"), rg_DF_pub = pp$rg_DF, resid_rg = st("D", "yuan"), resid_rg_pub = pp$resid_rg) }
X <- rbindlist(out); X[, maxdiff := pmax(abs(CFI - CFI_pub), abs(rg_DF - rg_DF_pub), abs(resid_rg - resid_rg_pub))]; print(X); fwrite(X, file.path(O, "E3c_yuan_dup_check.csv")); cat("DONE_E3c\n")
