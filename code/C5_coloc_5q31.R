# v4 C5: regional colocalisation at 5q31 (chr5:136.95-139.41 Mb, GRCh37) - coloc-ABF and coloc-SuSiE with 1000G EUR LD (data/ref/eur_maf01)
source("/workspace/afdep_mr/scripts/00_config.R"); source("/workspace/afdep_mr/scripts/01_helpers.R"); suppressPackageStartupMessages({library(coloc); library(susieR); library(data.table)})
OUTD <- "/workspace/afdep_mr/manuscript_v4/analysis"; load_ref()
gz <- function(id) { for (d in c("/workspace/afdep_mr/v2/std", "/workspace/afdep_mr/stage2/std", "/workspace/afdep_mr/feasibility/std", STD)) { f <- file.path(d, paste0(id, ".tsv.gz")); if (file.exists(f)) return(f) }; NA }
reg <- BIM[CHR == 5 & POS >= 136950000 & POS <= 139410000]
meta <- list(mdd2025 = list(s = 357636/(357636+1281936)), yuan = list(s = 192851/(192851+1239541)), ukbaf = list(s = 36075/(36075+371874)),
             hf_henry = list(s = 139533/(139533+1429276)), cad_aragam = list(s = 181522/(181522+984168)))
rd <- function(id) { x <- fread(cmd = paste("zcat", gz(id)), select = c("SNP","EA","OA","EAF","BETA","SE","P","N"))[SNP %in% reg$SNP]
  x <- merge(x, reg, by = "SNP"); x <- x[(EA == A1 & OA == A2) | (EA == A2 & OA == A1)]; fl <- x$EA == x$A2; x[fl, BETA := -BETA]; x[, EA := A1]
  x[is.finite(BETA) & SE > 0][!duplicated(SNP)] }
D <- lapply(names(meta), rd); names(D) <- names(meta)
common <- Reduce(intersect, lapply(D, `[[`, "SNP")); message("region SNPs in ref ", nrow(reg), "; common to all 5 traits ", length(common))
writeLines(common, file.path(OUTD, "tmp/c5.snps"))
system2(PLINK, c("--bfile", REF, "--extract", file.path(OUTD, "tmp/c5.snps"), "--r", "square", "--keep-allele-order", "--out", file.path(OUTD, "tmp/c5")), stdout = FALSE, stderr = FALSE)
LD <- as.matrix(fread(file.path(OUTD, "tmp/c5.ld"), header = FALSE)); bimx <- fread(paste0(REF, ".bim"), header = FALSE)[V2 %in% common]
ord <- bimx$V2; dimnames(LD) <- list(ord, ord); LD[!is.finite(LD)] <- 0
mk <- function(id) { x <- D[[id]][match(ord, SNP)]; maf <- FRQ[x$SNP]$MAF
  list(beta = setNames(x$BETA, ord), varbeta = setNames(x$SE^2, ord), snp = ord, position = x$POS, type = "cc", s = meta[[id]]$s, N = median(x$N), MAF = setNames(maf, ord), LD = LD) }
DS <- lapply(names(meta), mk); names(DS) <- names(meta)
pairs <- list(c("mdd2025","yuan"), c("mdd2025","ukbaf"), c("yuan","hf_henry"), c("yuan","cad_aragam"), c("mdd2025","hf_henry"), c("mdd2025","cad_aragam"))
out <- list(); top <- list()
for (id in names(DS)) { z <- DS[[id]]$beta/sqrt(DS[[id]]$varbeta); i <- which.max(abs(z)); top[[id]] <- data.table(trait = id, top_snp = ord[i], top_pos = DS[[id]]$position[i], top_z = z[i], top_p = 2*pnorm(-abs(z[i]))) }
fwrite(rbindlist(top), file.path(OUTD, "res/C5_5q31_top_snps.csv"))
SU <- lapply(names(DS), function(id) tryCatch(runsusie(DS[[id]], repeat_until_convergence = FALSE, maxit = 200, L = 5), error = function(e) { message("susie fail ", id, ": ", conditionMessage(e)); NULL })); names(SU) <- names(DS)
for (p in pairs) { a <- coloc.abf(DS[[p[1]]], DS[[p[2]]]); s <- a$summary
  out[[length(out)+1]] <- data.table(trait1 = p[1], trait2 = p[2], method = "coloc-ABF (single causal variant)", nsnps = s[["nsnps"]], PP.H0 = s[["PP.H0.abf"]], PP.H1 = s[["PP.H1.abf"]], PP.H2 = s[["PP.H2.abf"]], PP.H3 = s[["PP.H3.abf"]], PP.H4 = s[["PP.H4.abf"]],
    lead_shared_snp = a$results$snp[which.max(a$results$SNP.PP.H4)], n_cs1 = NA, n_cs2 = NA)
  s1 <- SU[[p[1]]]; s2 <- SU[[p[2]]]; n1 <- if (is.null(s1)) 0 else length(s1$sets$cs); n2 <- if (is.null(s2)) 0 else length(s2$sets$cs)
  if (n1 > 0 && n2 > 0) { cs <- coloc.susie(s1, s2); S <- as.data.table(cs$summary)
    for (j in seq_len(nrow(S))) out[[length(out)+1]] <- data.table(trait1 = p[1], trait2 = p[2], method = sprintf("coloc-SuSiE (CS %s x CS %s)", S$idx1[j], S$idx2[j]), nsnps = S$nsnps[j], PP.H0 = S$PP.H0.abf[j], PP.H1 = S$PP.H1.abf[j], PP.H2 = S$PP.H2.abf[j], PP.H3 = S$PP.H3.abf[j], PP.H4 = S$PP.H4.abf[j], lead_shared_snp = S$hit1[j], n_cs1 = n1, n_cs2 = n2)
  } else out[[length(out)+1]] <- data.table(trait1 = p[1], trait2 = p[2], method = "coloc-SuSiE", nsnps = length(ord), lead_shared_snp = NA, n_cs1 = n1, n_cs2 = n2, note = "no credible set in at least one trait; coloc-ABF only") }
O <- rbindlist(out, fill = TRUE); fwrite(O, file.path(OUTD, "res/C5_coloc_5q31.csv")); print(O); print(rbindlist(top)); cat("DONE C5\n")
