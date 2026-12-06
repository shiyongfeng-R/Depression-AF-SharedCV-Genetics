# v4 G1: Genomic SEM identification, fit, loading SE/CI, Heywood handling, per-GWAS sensitivity
.libPaths(c("/workspace/afdep_mr/Rlib",.libPaths())); suppressMessages({library(GenomicSEM); library(data.table)}); source("scripts/sub_cov.R")
r <- readRDS("res/D1a_ldsc.rds")
trip <- list(T1_Yuan_Aragam_HERMES=c("yuan","cad_aragam","hf_henry"), T2_Yuan_Aragam_FGHF=c("yuan","cad_aragam","hf_fg"), T3_Yuan_FGCAD_FGHF=c("yuan","cad_fg","hf_fg"),
             T4_UKBAF_Aragam_HERMES=c("ukbaf","cad_aragam","hf_henry"), T5_UKBAF_FGCAD_FGHF=c("ukbaf","cad_fg","hf_fg"), T6_UKBAF_Aragam_FGHF=c("ukbaf","cad_aragam","hf_fg"))
deps <- c("mdd2025","ipsych_exclukb","finngen_dep","howard"); hfopt <- c(unconstrained=-1, bound=NA, fix10=.10, fix30=.30)
out <- list(); par <- list()
for (tn in names(trip)) { t <- trip[[tn]]
 for (ho in names(hfopt)) for (d in deps) {
  v <- hfopt[[ho]]
  hfl <- if (is.na(v)) sprintf("%s ~~ b*%s\nb > .0001", t[3], t[3]) else if (v < 0) sprintf("%s ~~ %s", t[3], t[3]) else sprintf("%s ~~ %.6g*%s", t[3], v*diag(r$S)[match(t[3], colnames(r$S))], t[3])
  m <- paste(sprintf("F =~ NA*%s + %s + %s", t[1], t[2], t[3]), sprintf("U =~ NA*%s", t[1]), "F ~~ 1*F", "U ~~ 1*U", "F ~~ 0*U", sprintf("%s ~~ 0*%s", t[1], t[1]),
             sprintf("%s ~~ a*%s\na > .0001", t[2], t[2]), hfl, sprintf("D =~ NA*%s", d), "D ~~ 1*D", sprintf("%s ~~ 0*%s", d, d), "D ~~ F", "D ~~ U", sep="\n")
  f <- tryCatch(usermodel(subcov(r, c(t, d)), estimation="DWLS", model=m, std.lv=TRUE, CFIcalc=TRUE, imp_cov=FALSE), error=function(e) {message(tn," ",ho," ",d,": ",e$message); NULL})
  if (is.null(f)) next
  R <- as.data.table(f$results); R[, `:=`(triplet=tn, hf_resid=ho, dep=d)]; par[[length(par)+1]] <- R
  g <- function(a, b) R[op=="~~" & ((lhs==a & rhs==b) | (lhs==b & rhs==a))]
  L <- function(x) R[lhs=="F" & op=="=~" & rhs==x]; hr <- g(t[3], t[3])
  mf <- as.data.table(f$modelfit)
  out[[length(out)+1]] <- data.table(triplet=tn, hf_resid=ho, dep=d,
    chisq=mf$chisq, df=mf$df, p_chisq=mf$p_chisq, AIC=mf$AIC, CFI=if ("CFI" %in% names(mf)) mf$CFI else NA, SRMR=mf$SRMR,
    lAF=as.numeric(L(t[1])$STD_Genotype), lAF_se=as.numeric(L(t[1])$STD_Genotype_SE), lCAD=as.numeric(L(t[2])$STD_Genotype), lCAD_se=as.numeric(L(t[2])$STD_Genotype_SE),
    lHF=as.numeric(L(t[3])$STD_Genotype), lHF_se=as.numeric(L(t[3])$STD_Genotype_SE), lU=as.numeric(R[lhs=="U" & op=="=~"]$STD_Genotype), lU_se=as.numeric(R[lhs=="U" & op=="=~"]$STD_Genotype_SE),
    hf_resvar_std=as.numeric(hr$STD_Genotype),
    rg_F=as.numeric(g("D","F")$STD_Genotype), se_F=as.numeric(g("D","F")$STD_Genotype_SE), rg_U=as.numeric(g("D","U")$STD_Genotype), se_U=as.numeric(g("D","U")$STD_Genotype_SE)) } }
O <- rbindlist(out, fill=TRUE); for (x in c("lAF","lCAD","lHF","lU")) { O[[paste0(x,"_lo")]] <- O[[x]]-1.96*O[[paste0(x,"_se")]]; O[[paste0(x,"_hi")]] <- O[[x]]+1.96*O[[paste0(x,"_se")]] }
O[, `:=`(F_lo=rg_F-1.96*se_F, F_hi=rg_F+1.96*se_F, U_lo=rg_U-1.96*se_U, U_hi=rg_U+1.96*se_U)]
fwrite(O, "/workspace/afdep_mr/manuscript_v4/analysis/res/G1_gsem_fit.csv"); fwrite(rbindlist(par, fill=TRUE), "/workspace/afdep_mr/manuscript_v4/analysis/res/G1_gsem_params.csv")
print(O[, .(triplet, hf_resid, dep, chisq=round(chisq,2), df, CFI=round(CFI,3), SRMR=round(SRMR,3), AIC=round(AIC,1), lHF=round(lHF,2), rgF=round(rg_F,3), rgU=round(rg_U,3))], nrows=500); cat("DONE G1\n")
