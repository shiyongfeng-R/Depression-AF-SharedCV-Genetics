# v4 G2b: does freeing the AF-HF residual covariance improve fit of the external-AF model, and does the residual depression-AF rg change?
.libPaths(c("/workspace/afdep_mr/Rlib", .libPaths()))
suppressPackageStartupMessages({library(GenomicSEM); library(data.table)})
R0 <- "/workspace/afdep_mr"; O <- file.path(R0, "manuscript_v5/analysis/res"); r <- readRDS(file.path(O, "G2_ldsc.rds"))
source(file.path(R0, "v3/novel/scripts/sub_cov.R"))
fit <- function(tr, model, lab) { s <- subcov(r, tr); f <- tryCatch(usermodel(s, estimation = "DWLS", model = model, std.lv = TRUE, CFIcalc = TRUE, imp_cov = FALSE), error = function(e) e)
  if (inherits(f, "error")) { message("ERR ", lab, ": ", conditionMessage(f)); return(NULL) }
  m <- as.data.table(f$modelfit); p <- as.data.table(f$results); p[, model := lab]; m[, model := lab]; list(fit = m, par = p) }
out <- list(); add <- function(x) if (!is.null(x)) out[[length(out) + 1]] <<- x
cvd4 <- function(cad, pad, hf, st) paste0("F =~ NA*", cad, " + ", pad, " + ", hf, " + ", st, "\nF ~~ 1*F\n", paste0(c(cad, pad, hf, st), " ~~ ", c("a", "b", "c", "d"), "*", c(cad, pad, hf, st), collapse = "\n"), "\na > .0001\nb > .0001\nc > .0001\nd > .0001")
combos <- list(primary = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_henry", st = "stroke_gs", af = "yuan"),
               ukbaf = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_henry", st = "stroke_gs", af = "ukbaf"),
               hf_fg = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_fg", st = "stroke_gs", af = "yuan"),
               hf_shah = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_shah", st = "stroke_gs", af = "yuan"),
               istroke = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_henry", st = "istroke_gs", af = "yuan"))
for (cn in names(combos)) { x <- combos[[cn]]; base <- cvd4(x["cad"], x["pad"], x["hf"], x["st"])
  for (dep in (if (cn == "primary") c("mdd2025", "ipsych_exclukb", "finngen_dep", "howard") else "mdd2025")) {
  full <- paste0(base, "\n", x["af"], " ~ F\n", x["af"], " ~~ e*", x["af"], "\ne > .0001\nD =~ NA*", dep, "\nD ~~ 1*D\n", dep, " ~~ 0*", dep, "\nD ~~ F\n", x["af"], " ~~ ", x["hf"], "\n")
  add(fit(c(x[c("cad", "pad", "hf", "st", "af")], dep), paste0(full, "D ~~ ", x["af"]), paste0(cn, "|afhf|b_free|", dep)))
  add(fit(c(x[c("cad", "pad", "hf", "st", "af")], dep), paste0(full, "D ~~ 0*", x["af"]), paste0(cn, "|afhf|c_fixed0|", dep))) }
  add(fit(x[c("cad", "pad", "hf", "st", "af")], paste0(base, "\nF =~ ", x["af"], "\n", x["af"], " ~~ ", x["hf"]), paste0(cn, "|f_cvd5_afhf"))) }
FIT <- rbindlist(lapply(out, `[[`, "fit"), fill = TRUE); PAR <- rbindlist(lapply(out, `[[`, "par"), fill = TRUE)
fwrite(FIT, file.path(O, "G2b_fit.csv")); fwrite(PAR, file.path(O, "G2b_params.csv")); print(FIT); print(sessionInfo())
