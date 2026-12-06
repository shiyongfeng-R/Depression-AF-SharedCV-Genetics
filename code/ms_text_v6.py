# -*- coding: utf-8 -*-
# Manuscript_v6 text: v5 + direct decomposition of rg(depression, AF), residual upper bounds, end-to-end reproduction,
# corrected 'prespecified' wording, sharpened novelty vs Bergstedt 2024, overlap/independence, METTL15/MAGMA wording.
from ms_text_v5 import *
import ms_text_v5 as V5
import pandas as pd, os, re
_R6 = '/workspace/afdep_mr/manuscript_v6/analysis/'
D1 = pd.read_csv(_R6 + 'res/D1_decomposition.csv').set_index('model')
E3 = pd.read_csv(_R6 + 'e2e/E3_sem_compare.csv') if os.path.exists(_R6 + 'e2e/E3_sem_compare.csv') else None
CODE_AVAIL = ("Analysis code, software versions and input checksums are available at https://github.com/shiyongfeng-R/Depression-AF-SharedCV-Genetics (MIT License; submission version = commit d45b8dc7081c5bb0472a8f3a1a6492a82f6d8f32) and will be archived at Zenodo with a DOI upon acceptance.")
CONTRIB = ('Q.L. and Y.H.S. curated data, performed formal analyses and wrote the original draft. M.L. verified data sources and reported analyses, prepared visualizations, and reviewed and edited the manuscript. X.Z. contributed to investigation and visualization and reviewed and edited the manuscript. Y.S. conceived and designed the study, supervised the work and reviewed and edited the manuscript. All authors approved the final manuscript.')

ACK = ("We thank the HERMES (Heart Failure Molecular Epidemiology for Therapeutic Targets) Consortium for providing the heart-failure GWAS summary statistics used in this study (Henry et al.; GWAS Catalog GCST90728695).[@henry] "
        "We thank the investigators and participants of the Psychiatric Genomics Consortium, iPSYCH, FinnGen, UK Biobank, CARDIoGRAMplusC4D, UKB-PPP, deCODE, Fenland, SCALLOP, GTEx and eQTLGen. "
        "AI tools were used only for language polishing and figure organization. The authors reviewed, verified and edited all content and take full responsibility for the publication.")

def rep(s, a, b, n=1):
    assert s.count(a) >= 1, ('missing', a[:80]); return s.replace(a, b)
def d(k): return D1.loc[k]
def _k3(b, lo, hi): return f"{r3(b)} ({r3(lo)} to {r3(hi)})"
def _k2(b, lo, hi): return f"{r2(b)} ({r2(lo)} to {r2(hi)})"
P0 = d('primary|b_free|mdd2025'); P1 = d('primary|afhf|b_free|mdd2025'); U0 = d('ukbaf|b_free|mdd2025'); U1 = d('ukbaf|afhf|b_free|mdd2025')
nD = len(D1); n_ge = int((D1.share >= 1).sum()); share_lo_min = D1.share_lo.min(); kmin = D1.share_lo.idxmin()
res_hi_max = D1.res_hi.max(); resrg_hi_max = D1.resrg_hi.max(); k_hi = D1.resrg_hi.idxmax()
D10 = D1[~D1.afhf]; D11 = D1[D1.afhf]
assert k_hi == 'ukbaf|afhf|b_free|mdd2025' and abs(P0.tot - P0.obs_rg) < 1e-4

# ---------------- abstract ----------------
ABSTRACT = ("Genetic liability to depression is correlated with atrial fibrillation (AF), but whether this reflects liability shared with other cardiovascular diseases or liability specific to AF is unclear. "
 f"Using genome-wide summary statistics and genomic structural equation modelling, we found that depression was genetically correlated with a common factor defined by coronary artery disease, peripheral artery disease, heart failure and stroke (rg {p0.rg_DF:.2f}; 95% confidence interval (CI) {p0.rg_DF_lo:.2f}–{p0.rg_DF_hi:.2f}). "
 f"We decomposed the depression–AF genetic correlation (rg {P0.tot:.2f}; {P0.tot_lo:.2f}–{P0.tot_hi:.2f}) into a component through this factor ({P0.fac:.2f}; {P0.fac_lo:.2f}–{P0.fac_hi:.2f}) and a residual component ({r2(P0.res)}; {r2(P0.res_lo)} to {r2(P0.res_hi)}). "
 f"Across {nD} specifications, the factor component was at least as large as the total in {n_ge}, and residual correlations above {resrg_hi_max:.2f} were excluded. "
 "Mendelian randomization was consistent with an association of depression liability with AF. "
 "The depression–AF genetic correlation therefore lies largely within liability shared with other cardiovascular diseases.")

# ---------------- results ----------------
_DEC_H = ('h2', 'Direct decomposition of the depression–AF genetic correlation')
def _dec_par():
    return (f"The AF genetic variance explained by the factor is not the share of the depression–AF genetic correlation that the factor carries, so we decomposed the correlation directly. In each model, the model-implied depression–AF genetic correlation is the sum of a factor component (the depression–factor covariance multiplied by the AF loading on the factor) and a residual component (the depression–AF residual covariance), each standardized by the AF genetic standard deviation; the model-implied total equalled the observed LDSC correlation in every model (Methods). This is a decomposition of genetic covariance into variance components, not a causal mediation analysis. "
            f"In the primary model, the total correlation was {_k3(P0.tot, P0.tot_lo, P0.tot_hi)}, the factor component {_k3(P0.fac, P0.fac_lo, P0.fac_hi)} and the residual component {_k3(P0.res, P0.res_lo, P0.res_hi)} (Fig. 2b and Extended Data Table 3). With the AF–HF residual covariance freed, the components were {_k3(P1.fac, P1.fac_lo, P1.fac_hi)} and {_k3(P1.res, P1.res_lo, P1.res_hi)}. With UKB AF, the total was {_k3(U0.tot, U0.tot_lo, U0.tot_hi)}, with a factor component of {_k3(U0.fac, U0.fac_lo, U0.fac_hi)} and a residual component of {_k3(U0.res, U0.res_lo, U0.res_hi)}; with the AF–HF covariance freed, these were {_k3(U1.fac, U1.fac_lo, U1.fac_hi)} and {_k3(U1.res, U1.res_lo, U1.res_hi)}. "
            f"Across all {nD} specifications, the factor component ranged from {r3(D1.fac.min())} to {r3(D1.fac.max())} and the residual component from {r3(D1.res.min())} to {r3(D1.res.max())}. The ratio of the factor component to the total ranged from {r2(D1.share.min())} to {r2(D1.share.max())}; it exceeded 1 in {n_ge} specifications because the residual component was negative, so it is not a mediated proportion. Its lowest lower 95% confidence limit was {r2(share_lo_min)} (UKB AF with the AF–HF covariance freed), and the residual component never had a lower confidence limit above zero. A parametric bootstrap of the LDSC genetic covariance matrix gave similar intervals (Supplementary Note 3).")
FIGMAP = [("(Fig. 2c and Extended Data Table 3)", "(Extended Data Table 3)"), ("; Fig. 2b)", "; Fig. 2c)"), ("Table 1 and Fig. 2b)", "Table 1 and Fig. 2c)"),
          ("; Fig. 2d and Extended Data Table 4)", "; Extended Data Table 4)"), ("gave the same picture (Fig. 2d)", "gave the same picture (Supplementary Table 30)")]
def RESULTS():
    T = V5.RESULTS(); out = []
    for it in T:
        if isinstance(it, str):
            it = it.replace("In the prespecified primary model, AF was therefore", "In the primary model, AF was therefore")
            if it.startswith('MDD2025 was genetically correlated with the common factor'):
                it = rep(it, "of AF genetic variance (standardized loading", "of AF genetic variance (standardized loading")
            if it.startswith('Across the '):
                it = re.sub(r"Across the (\w+) prespecified specifications", r"Across the \1 specifications without the AF–HF residual covariance", it)
                a = it.index('No specification gave a positive residual correlation'); b = it.index('Because χ² differences')
                it = it[:a] + (f"No specification gave a positive residual correlation with a lower confidence limit above zero, but small positive residual correlations could not be excluded: the upper 95% confidence limit of the residual correlation was at most {r3(D10.resrg_hi.max())} without and {r3(D11.resrg_hi.max())} with the AF–HF residual covariance (largest, {r3(u1.resid_rg)}; {r3(u1.resid_lo)} to {r3(u1.resid_hi)}, with UKB AF and the AF–HF covariance freed; Extended Data Table 3). In the primary model, the upper 95% confidence limit was {r3(P0.resrg_hi)} without and {r3(P1.resrg_hi)} with the AF–HF covariance. The sign and significance of the negative residual depend on the model, and the specifications are not fully concordant; the consistent result is that any positive residual correlation is small, not that it is absent. These specifications reuse overlapping consortia and are robustness checks, not independent replications. ") + it[b:]
            for a_, b_ in FIGMAP: it = it.replace(a_, b_)
        out.append(it)
        if isinstance(it, str) and it.startswith('Across the '):
            out.append(_DEC_H); out.append(_dec_par())
    assert _DEC_H in out
    out = [tuple(x.replace("The residual depression–AF correlation is not positive and is model-dependent", "The residual depression–AF correlation is small and model-dependent") for x in o) if isinstance(o, tuple) else o for o in out]
    return out

# ---------------- discussion ----------------
def DISCUSSION():
    D = V5.DISCUSSION(); D = list(D)
    D[0] = (f"Of the two hypotheses for the genetic correlation between depression and AF, our results favour shared cardiovascular liability. Depression was correlated with a common factor of CAD, PAD, HF and stroke, and when the depression–AF genetic correlation was decomposed directly, the component through this factor was as large as or larger than the total in {n_ge} of {nD} specifications; the lower 95% confidence limit of its ratio to the total was {r2(share_lo_min)} or higher in all. Beyond the factor, the residual correlation with AF was close to zero or negative; positive residual correlations up to {resrg_hi_max:.3f} (upper 95% confidence limit) could not be excluded. This pattern held across four depression GWASs and two AF GWASs, although whether the negative residual excluded zero depended on the model.")
    D[1] = ("Bergstedt and colleagues showed that depression shares most of its genetic risk with cardiovascular disease, defined a common factor of atherosclerotic and related cardiovascular disease, reported the weakest depression correlation for AF and found that AF did not fit the common factor.[@bergstedt] They did not estimate how much of the depression–AF correlation this factor carries. Our contribution is this quantitative decomposition: we reproduced their four-indicator factor and the poorer fit when AF was added as an indicator, then placed AF outside the factor, as an outcome with its own residual, and split the depression–AF correlation into a factor component and a residual component with joint confidence intervals, together with an upper bound on any AF-specific (residual) correlation. "
            f"About four-fifths of AF genetic variance lies outside the factor, yet this part carried little or none of the correlation with depression (residual component {r3(D1.res.min())} to {r3(D1.res.max())}). This also explains why the depression–AF correlation is smaller than the correlations of depression with CAD or HF.")
    D[2] = rep(D[2], "but tissue-level enrichment cannot show how the two share liability.", "but tissue-level enrichment cannot show how the two share liability. These MAGMA analyses are descriptive; they do not test a brain–atrial or any other mechanism linking depression and AF.")
    D[3] = (f"Our results do not show that depression shares no AF-specific liability. The upper 95% confidence limits of the residual correlation ranged up to {resrg_hi_max:.3f} (UKB AF with the AF–HF covariance freed), so small positive correlations up to this size cannot be excluded; we did not define an equivalence margin. Genome-wide correlations can also mask regional correlations of opposite sign. The negative residual in the primary specification was sensitive to the post hoc AF–HF residual covariance, which reflects the close bidirectional relationship of AF and HF;[@wang2003,kotecha2015] we therefore do not interpret the negative sign. Local analyses found a few regions with AF-specific signal, but at the strongest, 5q31, colocalization favoured distinct causal variants for depression and AF.")
    D[6] = ("Shared-locus results were limited. Among loci not previously reported for AF, <i>METTL15</i> is a candidate shared locus whose AF association was supported in an independent AF sample (UKB AF); this does not establish a causal gene or a shared mechanism. Other loci, including <i>TRAIP</i>, remain exploratory or unreplicated, and the number of shared loci is not a measure of AF-specific biology.")
    D[7] = rep(D[7], "Several datasets share participants, particularly FinnGen and UKB; no mediation triplet was free of overlap, and residual bias in point estimates cannot be excluded.",
               "Several datasets share participants, particularly FinnGen and UKB; no mediation triplet was free of overlap, and residual bias in point estimates cannot be excluded. Within the factor, the CAD (Aragam) and HF (HERMES) GWASs both include UKB, and CAD, HF and stroke consortia share further cohorts (cross-trait LDSC intercepts 0.06–0.12 among these three, ≤0.02 with the Million Veteran Program PAD GWAS). LDSC estimates genetic covariances separately from these intercepts, and genomic SEM carries the overlap in its sampling covariance, so overlap mainly affects precision; it does, however, mean that the indicators are not independent samples. Likewise, the alternative depression, AF, HF and stroke datasets are robustness checks drawn from overlapping consortia, not independent replications.")
    D[8] = rep(D[8], "with no evidence of a positive AF-specific correlation.", f"and any positive AF-specific correlation is small (upper 95% confidence limits ≤{resrg_hi_max:.2f}).")
    return D

# ---------------- methods ----------------
_DEC_M = ("Decomposition of the depression–AF genetic correlation (added in the final revision). With AF regressed on the factor (path b), AF residual variance e, depression–factor covariance c and depression–AF residual covariance ψ, the model-implied depression–AF genetic correlation is (c·b + ψ)/√(b² + e) for a standardized depression latent variable. We defined the factor component as c·b/√(b² + e), the residual component as ψ/√(b² + e) and the ratio of the factor component to the total; the residual genetic correlation is ψ/√e. These were specified as defined parameters in the genomic SEM model, and their joint 95% CIs were obtained by the delta method from the sandwich-corrected sampling covariance of the free parameters. As a check, we drew 1,000 genetic covariance matrices from a multivariate normal distribution with the LDSC estimate as mean and its sampling covariance matrix, refitted each model and took 2.5th and 97.5th percentiles (Supplementary Note 3). Because the residual component can be negative, the ratio can exceed 1 and is reported as a ratio of components, not as a mediated proportion. We report the upper 95% confidence limit of the residual correlation as the largest positive value compatible with the data; no equivalence margin was defined. ")
_GSEM = rep(V5._GSEM, "Primary model (prespecified): following Bergstedt", "Primary model: following Bergstedt")
_GSEM = rep(_GSEM, "The proportion of AF genetic variance explained by the factor", _DEC_M + "The proportion of AF genetic variance explained by the factor")
def _e3_sentence():
    if E3 is None: return None
    Y = E3[E3.model.str.startswith('primary')]; U = E3[E3.model.str.startswith('ukbaf')]
    my = float(Y[['d_rg_DF', 'd_resid', 'd_tot', 'd_fac', 'd_res']].abs().max().max()); mu = float(U.absdiff.max()); yc = pd.read_csv(_R6 + 'e2e/E3c_yuan_dup_check.csv').maxdiff.max()
    assert mu < 1e-5 and my < 5e-4 and yc < 1e-5
    s = ("The primary four-indicator genomic SEM (MDD2025 with Yuan AF and with UKB AF, each without and with the AF–HF residual covariance) was reproduced end to end in a clean R session: the seven input GWAS files were checked against their recorded MD5 checksums and re-munged, multivariable LDSC was re-run on the re-munged files and the models were refitted. "
         f"Models with UKB AF were reproduced exactly; with Yuan AF, correlations and decomposition components differed by at most {my:.4f}, because the re-run removed duplicated variant records retained in the Yuan AF file used originally, and the original values were reproduced when that file was used (Supplementary Note 3). "
         "The main IVW estimate, the 5q31 local correlation, the mediation estimate in the UKB AF–FinnGen CAD combination and the conjFDR lead-locus z values were re-run from the standardized input files and matched, except the 5q31 local correlation (0.347 versus 0.344 reported), which reflects the sample-size and overlap settings of the LAVA input file; the auxiliary three-indicator model and the other genomic SEM sensitivity models were refitted from the stored LDSC matrices. All re-runs were done by the same team; this is an internal re-run, not independent replication.")
    return (s, True, my)
TIMELINE = (" The genomic SEM stage was added after the first-stage MR results. The four-indicator specification following Bergstedt and colleagues was coded before it was first fitted and, after this first fit, was fixed as the primary second-stage model, replacing an earlier three-indicator model that became auxiliary; the AF–HF residual covariance was added afterwards because of misfit. This sequence is documented only in the project's time-stamped working log and analysis-file timestamps; the genomic SEM was not registered. The direct decomposition of the depression–AF correlation and the end-to-end reproduction were added in the final revision.")
def METHODS():
    M = V5.METHODS(); out = []
    for it in M:
        if isinstance(it, str):
            if it == V5._GSEM: it = _GSEM
            if it.startswith('The design is shown in Fig. 1.'):
                it = it.replace('All analyses used published GWAS summary statistics; no individual-level data were used. Each contributing study obtained ethical approval and informed consent, and no additional approval was required for this secondary analysis of de-identified summary data.', 'This study used only publicly available, de-identified GWAS summary statistics; no individual-level data were used. All contributing studies obtained ethical approval from their respective institutional review boards and informed consent from participants; no additional ethical approval was required for this secondary analysis.')
                it = rep(it, "all are reported as such.", "all are reported as such." + TIMELINE)
            if 'Headline estimates (main IVW estimate' in it:
                a = it.index('Headline estimates (main IVW estimate'); b = it.index('not independent replication.', a) + len('not independent replication.')
                s = _e3_sentence(); assert s is not None
                it = it[:a] + s[0] + it[b:]
        out.append(it)
    assert _GSEM in out
    return out

LEGENDS = list(V5.LEGENDS)
LEGENDS[1] = ('Fig. 2 | Direct decomposition of the depression–AF genetic correlation in the primary genomic SEM.',
 "a, Primary model: a common cardiovascular factor defined by CAD, PAD, HF and stroke, AF regressed on the factor with its own residual (AF residual genetic component), and MDD2025 correlated with the factor and with the AF residual; standardized estimates. The dotted AF–HF residual covariance was added post hoc. "
 "b, Decomposition of the depression–AF genetic correlation (open diamonds, total, equal to the observed LDSC rg) into the component through the common factor (green) and the residual component (red) for eight specifications (four depression GWASs, UKB AF, two alternative HF GWASs and ischaemic stroke), without (left) and with (right) the AF–HF residual covariance; numbers on the right are factor/total ratios, which exceed 1 when the residual component is negative. This is a variance-component decomposition of genetic covariance, not causal mediation. "
 "c, Residual genetic correlation of depression with AF for the same specifications; the dotted line marks the largest upper 95% confidence limit across specifications. Error bars, 95% CIs; in b, joint CIs by the delta method from the genomic SEM sampling covariance.")
assert "prespecified" not in LEGENDS[1][1]
