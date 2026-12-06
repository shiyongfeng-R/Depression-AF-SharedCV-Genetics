# v4 M1: mediation proportions with SNP-level parametric bootstrap whose sampling-error covariance across GWASs
# is approximated by the LDSC cross-trait intercept matrix (overlap-induced correlation). Compared with independent draws (Sigma = I).
# Mediators: HTN (FinnGen), SBP, DBP; CAD: Aragam / FinnGen; AF: Yuan / UKB. Exposure: MDD2025 (and iPSYCH-PGC for HTN).
source("/workspace/afdep_mr/v2/scripts/00_v2.R")
A <- "/workspace/afdep_mr/v2/audit"; OUTD <- "/workspace/afdep_mr/manuscript_v4/analysis"; CK <- file.path(OUTD, "cache")
ov <- as.matrix(read.table(file.path(A, "ldsc/allpairs_overlap.txt"), header = TRUE, check.names = FALSE))
getmv <- function(ex, ou) { tag <- paste(c(ex, ou), collapse = "__"); ck <- file.path(CK, paste0("snp__", tag, ".rds")); if (file.exists(ck)) return(readRDS(ck))
  S <- lapply(ex, read_sig, p = 5e-8); pool <- unique(unlist(lapply(S, `[[`, "SNP")))
  D <- c(lapply(ex, read_snps, snps = pool), list(read_snps(ou, pool))); keep <- Reduce(intersect, c(lapply(D, `[[`, "SNP"), list(BIM$SNP)))
  pm <- rbindlist(lapply(D[seq_along(ex)], function(d) d[SNP %in% keep & P < 5e-8, .(SNP, P)]))[order(P)][!duplicated(SNP)]
  cl <- clump(pm, 5e-8, .001, 10000, paste0("v4m", length(ex), substr(tag, 1, 40))); ref <- D[[1]][SNP %in% cl]
  H <- lapply(D[-1], function(d) harmonise(ref, d[SNP %in% cl])); cm <- Reduce(intersect, lapply(H, `[[`, "SNP")); ref <- ref[match(cm, SNP)]
  BX <- cbind(ref$BETA, sapply(H[seq_len(length(ex) - 1)], function(h) h[match(cm, SNP)]$by)); SX <- cbind(ref$SE, sapply(H[seq_len(length(ex) - 1)], function(h) h[match(cm, SNP)]$sy))
  ho <- H[[length(H)]][match(cm, SNP)]; depsig <- ref$P < 5e-8
  r <- list(ex = ex, ou = ou, SNP = cm, BX = BX, SX = SX, by = ho$by, sy = ho$sy, depsig = depsig); saveRDS(r, ck); r }
ivw <- function(bx, by, sy) { w <- 1/sy^2; sum(w*bx*by)/sum(w*bx^2) }
mvb <- function(BX, by, sy) { w <- 1/sy^2; drop(solve(crossprod(BX, BX*w), crossprod(BX, by*w))) }
est <- function(BX, by, sy, SX, d) { # d = dep-significant rows (total effect and dep->mediator use dep instruments)
  tot <- ivw(BX[d,1], by[d], sy[d]); a <- sapply(2:ncol(BX), function(j) ivw(BX[d,1], BX[d,j], SX[d,j])); b <- mvb(BX, by, sy)
  c(total = tot, direct = b[1], setNames(a, paste0("a_", seq_along(a))), setNames(b[-1], paste0("b_", seq_along(a))), setNames(a*b[-1]/tot, paste0("prop_", seq_along(a))), joint = sum(a*b[-1])/tot, diff = 1 - b[1]/tot) }
boot <- function(m, Sig, B = 4000) { k <- length(m$by); p <- ncol(m$BX); SE <- cbind(m$SX, m$sy); Bt <- cbind(m$BX, m$by); L <- chol(Sig)
  out <- matrix(NA, B, 3*p + 1); set.seed(20261206)
  for (i in 1:B) { Z <- matrix(rnorm(k*(p+1)), k) %*% L; Y <- Bt + Z*SE
    out[i,] <- est(Y[,1:p,drop=FALSE], Y[,p+1], m$sy, m$SX, m$depsig) }
  colnames(out) <- names(est(m$BX, m$by, m$sy, m$SX, m$depsig)); out }
res <- list(); qq <- function(x) quantile(x, c(.025,.975), na.rm = TRUE)
combos <- list()
for (ou in c("yuan","ukbaf")) for (cad in c("cad_aragam","cad_fg")) for (med in c("htn_fg","sbp","dbp")) combos[[length(combos)+1]] <- list(dep="mdd2025", med=med, cad=cad, ou=ou)
for (cad in c("cad_aragam")) for (ou in c("yuan","ukbaf")) combos[[length(combos)+1]] <- list(dep="ipsych_exclukb", med="htn_fg", cad=cad, ou=ou)
for (cb in combos) { ex <- c(cb$dep, cb$med, cb$cad); m <- tryCatch(getmv(ex, cb$ou), error = function(e) { message("fail ", paste(ex, collapse=" "), " ", conditionMessage(e)); NULL }); if (is.null(m)) next
  tr <- c(ex, cb$ou); Sig <- ov[tr, tr]; Sig <- (Sig + t(Sig))/2; diag(Sig) <- 1
  ev <- eigen(Sig, symmetric = TRUE); if (min(ev$values) < 1e-6) Sig <- ev$vectors %*% diag(pmax(ev$values, 1e-6)) %*% t(ev$vectors)
  pt <- est(m$BX, m$by, m$sy, m$SX, m$depsig); bi <- boot(m, diag(length(tr))); bc <- boot(m, Sig)
  for (nm in names(pt)) res[[length(res)+1]] <- data.table(dep = cb$dep, mediator = cb$med, cad = cb$cad, outcome = cb$ou, nsnp = length(m$by), n_dep_iv = sum(m$depsig),
    max_abs_intercept = max(abs(Sig[upper.tri(Sig)])), quantity = nm, est = pt[[nm]], ind_lo = qq(bi[,nm])[1], ind_hi = qq(bi[,nm])[2], cor_lo = qq(bc[,nm])[1], cor_hi = qq(bc[,nm])[2])
  cc <- c("total","a_1","a_2","b_1","b_2","direct"); for (sc in c("ind","cor")) { X <- if (sc == "ind") bi else bc; C <- cor(X[, cc]); fwrite(data.table(dep = cb$dep, mediator = cb$med, cad = cb$cad, outcome = cb$ou, scenario = sc, var = cc, C), file.path(OUTD, "res/M1_corr_matrices.csv"), append = file.exists(file.path(OUTD, "res/M1_corr_matrices.csv"))) }
  fwrite(rbindlist(res), file.path(OUTD, "res/M1_mediation_corrMC.csv")); message("done ", paste(tr, collapse=" ")) }
cat("DONE M1\n")
