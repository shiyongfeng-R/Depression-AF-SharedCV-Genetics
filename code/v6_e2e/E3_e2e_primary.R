# v6 E3: end-to-end reproduction of the primary four-indicator genomic SEM from input GWAS summary statistics:
# (1) MD5 check of inputs; (2) fresh munging to HapMap3 (same rules as originally used); (3) fresh multivariable LDSC (not stored matrices);
# (4) refit of the primary model (MDD2025, Yuan AF; plus UKB AF) and comparison with published values.
.libPaths(c("/workspace/afdep_mr/Rlib", .libPaths()))
suppressPackageStartupMessages({library(GenomicSEM); library(data.table)})
R0 <- "/workspace/afdep_mr"; O <- file.path(R0, "manuscript_v6/analysis/e2e"); MD <- file.path(O, "munged")
LD <- file.path(R0, "gwas/LDSC_eur_w_ld_chr_1000G/eur_w_ld_chr"); hm3 <- fread(file.path(LD, "w_hm3.snplist"))
t0 <- Sys.time(); cat("START", format(t0), "\n")
# 1. inputs and MD5
inp <- data.table(id = c("mdd2025", "yuan", "ukbaf", "cad_aragam", "hf_henry", "pad_mvp", "stroke_gs"),
  file = c("data/std/mdd2025.tsv.gz", "data/std/yuan.tsv.gz", "data/std/ukbaf.tsv.gz", "v2/std/cad_aragam.tsv.gz", "v2/std/hf_henry.tsv.gz",
           "v4dl/pvd_MVP_Verma2024_GCST90475996.tsv.gz", "v4dl/stroke_Mishra2022_GCST90104539.tsv.gz"),
  md5_ref = c("3983145934efe184ad01aad0a3da066e", "34a1b3017ad81b033db849dcf1f986f0", "aa84063ee8acc4908a8cc3001b2a0dda", "d99ac0623dff0a624db6329c2b7fc53c",
              "0c5e73d277139f01ac2f7fcd7d7487d8", "51aee1ad7c3978470d58756b6a183891", "a967878d8efd6014444452137b07b7cf"),
  ncase = c(357636, 192851, 36075, 181522, 139533, 42552, 73652), nctrl = c(1281936, 1239541, 371874, 984168, 1568809, 383626, 1234808),
  K = c(.15, .02, .02, .06, .02, .05, .03))
inp[, md5 := sapply(file.path(R0, file), function(f) strsplit(system(paste("md5sum", shQuote(f)), intern = TRUE), " ")[[1]][1])]
inp[, md5_ok := md5 == md5_ref]; print(inp[, .(id, file, md5_ok)]); fwrite(inp, file.path(O, "E3_inputs_md5.csv"))
stopifnot(all(inp$md5_ok))
# 2. munging (HapMap3, alleles matched to w_hm3 A1/A2, Z = BETA/SE oriented to A1, N = effective 4/(1/ncase+1/nctrl))
fin <- function(m, i) { m <- merge(m, hm3, by = "SNP")[(EA == A1 & OA == A2) | (EA == A2 & OA == A1)][is.finite(Z)]
  m[, Z := ifelse(EA == A1, Z, -Z)]; p <- inp[id == i]; m[, N := 4 / (1 / p$ncase + 1 / p$nctrl)]; m <- unique(m, by = "SNP")
  fwrite(m[, .(SNP, A1, A2, Z, N)], file.path(MD, paste0(i, ".sumstats.gz")), sep = "\t"); cat("munged", i, nrow(m), format(Sys.time()), "\n") }
for (i in c("mdd2025", "yuan", "ukbaf", "cad_aragam", "hf_henry")) {
  d <- fread(cmd = sprintf("gzip -dc %s | awk -F'\\t' 'NR==FNR{if(FNR>1)a[$1];next} FNR==1||($1 in a)' %s -", file.path(R0, inp[id == i, file]), file.path(LD, "w_hm3.snplist")))
  d <- d[is.finite(BETA / SE) & SE > 0]; fin(d[, .(SNP, EA = toupper(EA), OA = toupper(OA), Z = BETA / SE)], i); rm(d); gc() }
# PAD (MVP, rsid + OR/CI) and stroke (GIGASTROKE, positions -> rsID via the 1000G EUR bim restricted to HapMap3)
bim <- fread(file.path(R0, "data/ref/eur_maf01.bim"), header = FALSE, select = c(1, 2, 4), col.names = c("chr", "SNP", "pos"))[SNP %in% hm3$SNP]
d <- fread(cmd = paste("gzip -dc", file.path(R0, inp[id == "pad_mvp", file])), select = c("rsid", "effect_allele", "other_allele", "odds_ratio", "ci_upper", "ci_lower"), na.strings = c("#NA", "NA"))
d <- d[rsid %in% hm3$SNP]; fin(d[, .(SNP = rsid, EA = toupper(effect_allele), OA = toupper(other_allele), Z = log(odds_ratio) / ((log(ci_upper) - log(ci_lower)) / (2 * 1.959964)))], "pad_mvp"); rm(d); gc()
d <- fread(cmd = paste("gzip -dc", file.path(R0, inp[id == "stroke_gs", file])), select = c("chromosome", "base_pair_location", "effect_allele", "other_allele", "beta", "standard_error"), colClasses = list(character = "chromosome"))
d[, chr := suppressWarnings(as.integer(chromosome))]; d <- merge(d, bim, by.x = c("chr", "base_pair_location"), by.y = c("chr", "pos"))
fin(d[, .(SNP, EA = toupper(effect_allele), OA = toupper(other_allele), Z = beta / standard_error)], "stroke_gs"); rm(d); gc()
# compare munged with the files used for publication
src <- c(file.path(R0, "v2/ldsc_munged"), file.path(R0, "data/ldsc"), file.path(R0, "v4dl/munged"))
ff <- function(i) { for (dd in src) { f <- file.path(dd, paste0(i, ".sumstats.gz")); if (file.exists(f)) return(f) }; NA }
cmp <- rbindlist(lapply(inp$id, function(i) { a <- fread(file.path(MD, paste0(i, ".sumstats.gz"))); b <- fread(ff(i)); m <- merge(a, b, by = "SNP")
  data.table(id = i, n_new = nrow(a), n_pub = nrow(b), n_common = nrow(m), max_abs_dZ = max(abs(m$Z.x - m$Z.y)), N_new = a$N[1], N_pub = b$N[1]) }))
print(cmp); fwrite(cmp, file.path(O, "E3_munge_compare.csv"))
# 3. fresh LDSC
ids <- c("cad_aragam", "pad_mvp", "hf_henry", "stroke_gs", "yuan", "ukbaf", "mdd2025")
r <- ldsc(traits = file.path(MD, paste0(ids, ".sumstats.gz")), sample.prev = rep(.5, length(ids)), population.prev = inp$K[match(ids, inp$id)],
          ld = LD, wld = LD, trait.names = ids, ldsc.log = file.path(O, "E3_ldsc")); saveRDS(r, file.path(O, "E3_ldsc.rds"))
# 4. SEM refit (same syntax as published G2/G2b)
source(file.path(R0, "v3/novel/scripts/sub_cov.R"))
cvd4 <- "F =~ NA*cad_aragam + pad_mvp + hf_henry + stroke_gs\nF ~~ 1*F\ncad_aragam ~~ a*cad_aragam\npad_mvp ~~ b*pad_mvp\nhf_henry ~~ c*hf_henry\nstroke_gs ~~ d*stroke_gs\na > .0001\nb > .0001\nc > .0001\nd > .0001"
res <- list()
for (af in c("yuan", "ukbaf")) for (afhf in c(FALSE, TRUE)) {
  m <- paste0(cvd4, "\n", af, " ~ F\n", af, " ~~ e*", af, "\ne > .0001\nD =~ NA*mdd2025\nD ~~ 1*D\nmdd2025 ~~ 0*mdd2025\nD ~~ F\n", if (afhf) paste0(af, " ~~ hf_henry\n") else "", "D ~~ ", af)
  s <- subcov(r, c("cad_aragam", "pad_mvp", "hf_henry", "stroke_gs", af, "mdd2025"))
  f <- usermodel(s, estimation = "DWLS", model = m, std.lv = TRUE, CFIcalc = TRUE, imp_cov = FALSE)
  p <- as.data.table(f$results); fd <- p[lhs == "D" & op == "~~" & rhs == "F"]; rr <- p[lhs == "D" & op == "~~" & rhs == af]; lam <- p[lhs == af & op == "~" & rhs == "F"]
  k <- rr$STD_All / rr$Unstand_Est; se <- abs(rr$Unstand_SE * k)
  res[[length(res) + 1]] <- data.table(model = paste0(ifelse(af == "yuan", "primary", "ukbaf"), if (afhf) "|afhf" else "", "|b_free|mdd2025"),
    chisq = f$modelfit$chisq, df = f$modelfit$df, CFI = f$modelfit$CFI, SRMR = f$modelfit$SRMR, rg_DF = fd$STD_All, rg_DF_se = fd$STD_Genotype_SE,
    AF_loading = lam$STD_Genotype, AF_loading_se = lam$STD_Genotype_SE, resid_rg = rr$STD_All, resid_lo = rr$STD_All - 1.959964 * se, resid_hi = rr$STD_All + 1.959964 * se) }
RES <- rbindlist(res); RES[, var_expl := AF_loading^2]
pub <- rbind(fread(file.path(R0, "manuscript_v5/analysis/res/G2_summary_v5.csv")), fill = TRUE)
cmpS <- merge(RES, pub[, .(model, chisq_pub = chisq, CFI_pub = CFI, rg_DF_pub = rg_DF, resid_rg_pub = resid_rg, resid_lo_pub = resid_lo, resid_hi_pub = resid_hi)], by = "model")
cmpS[, `:=`(d_rg_DF = rg_DF - rg_DF_pub, d_resid = resid_rg - resid_rg_pub)]
print(cmpS); fwrite(cmpS, file.path(O, "E3_sem_compare.csv"))
cat("ELAPSED_MIN", round(as.numeric(difftime(Sys.time(), t0, units = "mins")), 1), "\n"); print(sessionInfo()); cat("DONE_E3\n")
