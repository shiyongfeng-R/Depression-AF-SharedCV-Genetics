# v4 R1: internal end-to-end re-run of headline numbers in a clean R session (no cached results), from standardized GWAS summary files.
# (1) IVW MDD2025 -> Yuan AF; (2) Genomic SEM rg (primary triplet) from LDSC output; (3) LAVA 5q31 (locus 891) MDD2025 x Yuan AF;
# (4) HTN product-method proportion, MDD2025 -> UKB AF with FinnGen CAD (non-overlapping CAD-AF pair); (5) lead-locus inputs for conjFDR loci.
t0 <- Sys.time(); source("/workspace/afdep_mr/v2/scripts/00_v2.R"); suppressPackageStartupMessages({library(GenomicSEM); library(LAVA)})
OUTD <- "/workspace/afdep_mr/manuscript_v4/analysis"; TMPD <- file.path(OUTD, "tmp/repro"); dir.create(TMPD, recursive = TRUE, showWarnings = FALSE)
res <- list(); add <- function(item, value, lo = NA, hi = NA, note = "") { res[[length(res)+1]] <<- data.table(item = item, value = value, lo = lo, hi = hi, note = note) }
ivwr <- function(h) { x <- mr_ivw(mr_input(bx = h$bx, bxse = h$sx, by = h$by, byse = h$sy), model = "random"); c(b = x@Estimate, se = x@StdError, k = nrow(h)) }
uni <- function(ex, ou) { e <- read_sig(ex, 5e-8); o <- read_snps(ou, e$SNP); e <- e[SNP %in% o$SNP & SNP %in% BIM$SNP]; cl <- clump(e, 5e-8, .001, 10000, paste0("rp", ex, ou)); h <- harmonise(e[SNP %in% cl], o); ivwr(h) }
# (1)
u <- uni("mdd2025", "yuan"); add("IVW OR MDD2025 -> Yuan AF", exp(u[["b"]]), exp(u[["b"]] - 1.96*u[["se"]]), exp(u[["b"]] + 1.96*u[["se"]]), paste("IVs", u[["k"]]))
# (2)
source("/workspace/afdep_mr/v3/novel/scripts/sub_cov.R"); r <- readRDS("/workspace/afdep_mr/v3/novel/res/D1a_ldsc.rds"); t <- c("yuan","cad_aragam","hf_henry"); d <- "mdd2025"
m <- paste("F =~ NA*yuan + cad_aragam + hf_henry", "U =~ NA*yuan", "F ~~ 1*F", "U ~~ 1*U", "F ~~ 0*U", "yuan ~~ 0*yuan", "cad_aragam ~~ a*cad_aragam\na > .0001", "hf_henry ~~ b*hf_henry\nb > .0001",
  "D =~ NA*mdd2025", "D ~~ 1*D", "mdd2025 ~~ 0*mdd2025", "D ~~ F", "D ~~ U", sep = "\n")
f <- usermodel(subcov(r, c(t, d)), estimation = "DWLS", model = m, std.lv = TRUE, CFIcalc = FALSE, imp_cov = FALSE); R <- as.data.table(f$results)
g <- function(a, b) R[op == "~~" & ((lhs == a & rhs == b) | (lhs == b & rhs == a))]
for (x in c("F","U")) { y <- g("D", x); ee <- as.numeric(y$STD_Genotype); ss <- as.numeric(y$STD_Genotype_SE); add(paste0("Genomic SEM rg MDD2025 with ", ifelse(x == "F", "common factor", "AF-specific")), ee, ee - 1.96*ss, ee + 1.96*ss, "refit from LDSC matrices (LDSC step not re-run)") }
# (3)
ph <- c("mdd2025", "yuan"); for (i in ph) { src <- file.path("/workspace/afdep_mr/data/lava", paste0(i, ".lava.gz")); file.copy(src, file.path(TMPD, paste0(i, ".lava.gz")), overwrite = TRUE) }
loci <- read.loci("/workspace/afdep_mr/tools/LAVA/support_data/blocks_s2500_m25_f1_w200.GRCh37_hg19.locfile"); L <- loci[loci$LOC == 891, ]
fwrite(data.table(phenotype = ph, cases = c(357636, 192851), controls = c(1281936, 1239541), filename = file.path(TMPD, paste0(ph, ".lava.gz"))), file.path(TMPD, "info.txt"), sep = "\t")
ov <- as.matrix(read.table("/workspace/afdep_mr/v2/audit/ldsc/allpairs_overlap.txt", header = TRUE, check.names = FALSE))[ph, ph]; write.table(ov, file.path(TMPD, "ov.txt"), quote = FALSE)
inp <- process.input(file.path(TMPD, "info.txt"), file.path(TMPD, "ov.txt"), REF, ph); lc <- process.locus(L, inp); b <- run.bivar(lc)
add("LAVA local rg MDD2025 x Yuan AF, locus 891 (5q31)", b$rho, b$rho.lower, b$rho.upper, sprintf("P=%.2g", b$p))
# (4)
mv <- function(ex, ou) { S <- lapply(ex, read_sig, p = 5e-8); pool <- unique(unlist(lapply(S, `[[`, "SNP")))
  D <- c(lapply(ex, read_snps, snps = pool), list(read_snps(ou, pool))); keep <- Reduce(intersect, c(lapply(D, `[[`, "SNP"), list(BIM$SNP)))
  pm <- rbindlist(lapply(D[seq_along(ex)], function(d) d[SNP %in% keep & P < 5e-8, .(SNP, P)]))[order(P)][!duplicated(SNP)]
  cl <- clump(pm, 5e-8, .001, 10000, paste0("rpm", length(ex))); ref <- D[[1]][SNP %in% cl]
  H <- lapply(D[-1], function(d) harmonise(ref, d[SNP %in% cl])); cm <- Reduce(intersect, lapply(H, `[[`, "SNP")); ref <- ref[match(cm, SNP)]
  BX <- cbind(ref$BETA, sapply(H[seq_len(length(ex) - 1)], function(h) h[match(cm, SNP)]$by)); ho <- H[[length(H)]][match(cm, SNP)]
  w <- 1/ho$sy^2; drop(solve(crossprod(BX, BX*w), crossprod(BX, ho$by*w))) }
tot <- uni("mdd2025", "ukbaf"); aH <- uni("mdd2025", "htn_fg"); b3 <- mv(c("mdd2025", "htn_fg", "cad_fg"), "ukbaf")
add("HTN proportion mediated, MDD2025 -> UKB AF (FinnGen CAD)", aH[["b"]]*b3[2]/tot[["b"]], note = "product method point estimate")
# (5)
D4 <- fread("/workspace/afdep_mr/v3/novel/res/D4_gc_loci_novelty_annot.csv"); y <- read_snps("yuan", D4$SNP); mm <- read_snps("mdd2025", D4$SNP)
z <- merge(D4[, .(SNP, Z1, Z2)], merge(mm[, .(SNP, zdep = BETA/SE)], y[, .(SNP, zaf = BETA/SE)], by = "SNP"), by = "SNP")
add("conjFDR lead loci: |z| agreement with input GWAS (max abs diff, depression)", max(abs(abs(z$zdep) - abs(z$Z1))), note = paste(nrow(z), "of", nrow(D4), "lead SNPs found; conjFDR iterations not re-run"))
add("conjFDR lead loci: |z| agreement with input GWAS (max abs diff, AF)", max(abs(abs(z$zaf) - abs(z$Z2))), note = "before genomic control (conjFDR input was GC-corrected)")
O <- rbindlist(res); fwrite(O, file.path(OUTD, "res/R1_repro_headline.csv")); print(O)
writeLines(capture.output(sessionInfo()), file.path(OUTD, "res/R1_sessionInfo.txt")); cat("elapsed", format(Sys.time() - t0), "\nDONE R1\n")
