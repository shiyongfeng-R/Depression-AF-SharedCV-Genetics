# v6 D1: direct decomposition of the depression–AF genetic correlation in every primary-structure genomic SEM specification
# (4 depression GWASs x primary CVD set, + 4 alternative CVD/AF sets with MDD2025; each without and with the post hoc AF–HF residual covariance).
# rg_total = (c*b + psi)/sqrt(b^2+e); factor component = c*b/sqrt(b^2+e); residual component = psi/sqrt(b^2+e);
# where c = cor(D, F), b = AF on F, e = AF residual variance, psi = cov(D, AF residual). Delta-method SEs from the genomic SEM sandwich
# covariance (usermodel defined parameters, :=). Same stored multivariable LDSC matrices as the published models.
.libPaths(c("/workspace/afdep_mr/Rlib", .libPaths()))
suppressPackageStartupMessages({library(GenomicSEM); library(data.table)})
R0 <- "/workspace/afdep_mr"; O <- file.path(R0, "manuscript_v6/analysis/res"); r <- readRDS(file.path(O, "G2_ldsc.rds"))
source(file.path(R0, "v3/novel/scripts/sub_cov.R"))
cvd4 <- function(cad, pad, hf, st) paste0("F =~ NA*", cad, " + ", pad, " + ", hf, " + ", st, "\nF ~~ 1*F\n", paste0(c(cad, pad, hf, st), " ~~ ", c("a", "b", "c", "d"), "*", c(cad, pad, hf, st), collapse = "\n"), "\na > .0001\nb > .0001\nc > .0001\nd > .0001")
combos <- list(primary = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_henry", st = "stroke_gs", af = "yuan"),
               ukbaf = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_henry", st = "stroke_gs", af = "ukbaf"),
               hf_fg = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_fg", st = "stroke_gs", af = "yuan"),
               hf_shah = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_shah", st = "stroke_gs", af = "yuan"),
               istroke = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_henry", st = "istroke_gs", af = "yuan"))
z <- qnorm(.975); out <- list()
# observed LDSC rg between depression and AF (from S and V; delta method)
obs_rg <- function(a, b) { s <- subcov(r, c(a, b)); S <- s$S; V <- s$V; sa <- sqrt(S[1, 1]); sb <- sqrt(S[2, 2]); rg <- S[2, 1] / (sa * sb)
  g <- c(-S[2, 1] / (2 * sa^3 * sb), 1 / (sa * sb), -S[2, 1] / (2 * sa * sb^3)); se <- sqrt(drop(t(g) %*% V %*% g)); c(rg, se) }
for (cn in names(combos)) { x <- combos[[cn]]; af <- x[["af"]]; base <- cvd4(x["cad"], x["pad"], x["hf"], x["st"])
  for (dep in (if (cn == "primary") c("mdd2025", "ipsych_exclukb", "finngen_dep", "howard") else "mdd2025")) for (afhf in c(FALSE, TRUE)) {
    m <- paste0(base, "\n", af, " ~ bAF*F\n", af, " ~~ e*", af, "\ne > .0001\nD =~ NA*", dep, "\nD ~~ 1*D\n", dep, " ~~ 0*", dep, "\nD ~~ cDF*F\n",
      if (afhf) paste0(af, " ~~ ", x[["hf"]], "\n") else "", "D ~~ psi*", af, "\n",
      "tot := (cDF*bAF + psi)/sqrt(bAF^2 + e)\nfac := cDF*bAF/sqrt(bAF^2 + e)\nres := psi/sqrt(bAF^2 + e)\nshare := cDF*bAF/(cDF*bAF + psi)\nlamstd := bAF/sqrt(bAF^2 + e)\nresrg := psi/sqrt(e)")
    s <- subcov(r, c(x[c("cad", "pad", "hf", "st")], af, dep))
    f <- tryCatch(usermodel(s, estimation = "DWLS", model = m, std.lv = TRUE, CFIcalc = TRUE, imp_cov = FALSE), error = function(e) e)
    lab <- paste0(cn, if (afhf) "|afhf" else "", "|b_free|", dep)
    if (inherits(f, "error")) { message("ERR ", lab, conditionMessage(f)); next }
    p <- as.data.table(f$results); g <- function(nm) { q <- p[op == ":=" & lhs == nm]; c(as.numeric(q$Unstand_Est), as.numeric(q$Unstand_SE)) }
    o <- obs_rg(dep, af); row <- data.table(model = lab, set = cn, dep = dep, afhf = afhf, chisq = f$modelfit$chisq, df = f$modelfit$df, CFI = f$modelfit$CFI, obs_rg = o[1], obs_rg_se = o[2])
    for (nm in c("tot", "fac", "res", "share", "lamstd", "resrg")) { v <- g(nm); row[, (nm) := v[1]]; row[, (paste0(nm, "_se")) := v[2]]
      row[, (paste0(nm, "_lo")) := v[1] - z * v[2]]; row[, (paste0(nm, "_hi")) := v[1] + z * v[2]] }
    out[[length(out) + 1]] <- row; cat(lab, "done\n") } }
D <- rbindlist(out, fill = TRUE); fwrite(D, file.path(O, "D1_decomposition.csv"))
print(D[, .(model, obs_rg = round(obs_rg, 3), tot = round(tot, 3), fac = round(fac, 3), fac_lo = round(fac_lo, 3), fac_hi = round(fac_hi, 3), res = round(res, 3), res_lo = round(res_lo, 3), res_hi = round(res_hi, 3), share = round(share, 2), share_lo = round(share_lo, 2), share_hi = round(share_hi, 2), resrg = round(resrg, 3))])
print(sessionInfo())
