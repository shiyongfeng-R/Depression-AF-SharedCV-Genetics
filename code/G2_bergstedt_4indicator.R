# v4 G2: Bergstedt-style 4-indicator CVD factor (CAD, PAD, HF, stroke) with AF as an external phenotype and depression; residual depression-AF covariance.
.libPaths(c("/workspace/afdep_mr/Rlib", .libPaths()))
suppressPackageStartupMessages({library(GenomicSEM); library(data.table)})
R0 <- "/workspace/afdep_mr"; LD <- file.path(R0, "gwas/LDSC_eur_w_ld_chr_1000G/eur_w_ld_chr"); O <- file.path(R0, "manuscript_v4/analysis/res")
src <- c(file.path(R0, "v2/ldsc_munged"), file.path(R0, "data/ldsc"), file.path(R0, "v4dl/munged"))
ff <- function(i) { for (d in src) { f <- file.path(d, paste0(i, ".sumstats.gz")); if (file.exists(f)) return(f) }; stop(i) }
ids <- c("cad_aragam", "pad_mvp", "hf_henry", "stroke_gs", "istroke_gs", "hf_shah", "hf_fg", "yuan", "ukbaf", "mdd2025", "ipsych_exclukb", "finngen_dep", "howard")
K <- c(cad_aragam = .06, pad_mvp = .05, hf_henry = .02, stroke_gs = .03, istroke_gs = .025, hf_shah = .02, hf_fg = .02, yuan = .02, ukbaf = .02, mdd2025 = .15, ipsych_exclukb = .15, finngen_dep = .12, howard = .15)
rf <- file.path(O, "G2_ldsc.rds")
if (!file.exists(rf)) { r <- ldsc(traits = sapply(ids, ff), sample.prev = rep(.5, length(ids)), population.prev = K[ids], ld = LD, wld = LD, trait.names = ids, ldsc.log = file.path(O, "G2_ldsc")); saveRDS(r, rf) } else r <- readRDS(rf)
source(file.path(R0, "v3/novel/scripts/sub_cov.R"))
fit <- function(tr, model, lab) { s <- subcov(r, tr); f <- tryCatch(usermodel(s, estimation = "DWLS", model = model, std.lv = TRUE, CFIcalc = TRUE, imp_cov = FALSE), error = function(e) e)
  if (inherits(f, "error")) { message("ERR ", lab, ": ", conditionMessage(f)); return(NULL) }
  m <- as.data.table(f$modelfit); p <- as.data.table(f$results); p[, model := lab]; m[, model := lab]; list(fit = m, par = p) }
out <- list()
add <- function(x) if (!is.null(x)) out[[length(out) + 1]] <<- x
cvd4 <- function(cad, pad, hf, st) paste0("F =~ NA*", cad, " + ", pad, " + ", hf, " + ", st, "\nF ~~ 1*F\n", paste0(c(cad, pad, hf, st), " ~~ ", c("a", "b", "c", "d"), "*", c(cad, pad, hf, st), collapse = "\n"), "\na > .0001\nb > .0001\nc > .0001\nd > .0001")
combos <- list(primary = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_henry", st = "stroke_gs", af = "yuan"),
               ukbaf = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_henry", st = "stroke_gs", af = "ukbaf"),
               hf_fg = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_fg", st = "stroke_gs", af = "yuan"),
               hf_shah = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_shah", st = "stroke_gs", af = "yuan"),
               istroke = c(cad = "cad_aragam", pad = "pad_mvp", hf = "hf_henry", st = "istroke_gs", af = "yuan"))
for (cn in names(combos)) { x <- combos[[cn]]; base <- cvd4(x["cad"], x["pad"], x["hf"], x["st"])
  # (a) 4-indicator CVD factor alone
  add(fit(x[c("cad", "pad", "hf", "st")], base, paste0(cn, "|a_cvd4")))
  # (f) AF as 5th indicator (no depression)
  add(fit(x[c("cad", "pad", "hf", "st", "af")], paste0(base, "\nF =~ ", x["af"]), paste0(cn, "|f_cvd5_AFindicator")))
  for (dep in c("mdd2025", "ipsych_exclukb", "finngen_dep", "howard")) { if (cn != "primary" && dep != "mdd2025") next
    full <- paste0(base, "\n", x["af"], " ~ F\n", x["af"], " ~~ e*", x["af"], "\ne > .0001\nD =~ NA*", dep, "\nD ~~ 1*D\n", dep, " ~~ 0*", dep, "\nD ~~ F\n")
    # (b,c) residual depression-AF covariance free vs fixed at 0
    add(fit(c(x[c("cad", "pad", "hf", "st", "af")], dep), paste0(full, "D ~~ ", x["af"]), paste0(cn, "|b_free|", dep)))
    add(fit(c(x[c("cad", "pad", "hf", "st", "af")], dep), paste0(full, "D ~~ 0*", x["af"]), paste0(cn, "|c_fixed0|", dep))) } }
FIT <- rbindlist(lapply(out, `[[`, "fit"), fill = TRUE); PAR <- rbindlist(lapply(out, `[[`, "par"), fill = TRUE)
fwrite(FIT, file.path(O, "G2_fit.csv")); fwrite(PAR, file.path(O, "G2_params.csv")); print(FIT)
# 3-indicator identification statement (v3/v4 primary): measurement part 6 moments, 6 free parameters -> df 0
print(sessionInfo())
