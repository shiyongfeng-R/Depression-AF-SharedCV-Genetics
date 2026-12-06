# -*- coding: utf-8 -*-
# Manuscript v6.1 text layer on top of v6: model-fit reporting and a priori / post hoc labelling of the AF–HF residual covariance,
# explicit with/without-covariance concordance (computed from D1/D3), '16 sensitivity specifications' wording, IVW vs MRlap labelling,
# sharper (not overclaiming) increment over Bergstedt 2024, softened conclusion, unified duplicate-variant difference, code/e2e statement.
from ms_text_v6 import *
import ms_text_v6 as V6
from ms_text_v6 import _k2, _k3
import pandas as pd, numpy as np, re
_A1 = '/workspace/afdep_mr/manuscript_v6_1/analysis/'
D3F = pd.read_csv(_A1 + 'res/D3_fit.csv').set_index('model'); D3C = pd.read_csv(_A1 + 'res/D3_afhf_cov.csv').set_index('model')
G2F = pd.read_csv(_A1 + 'res/G2_fit.csv').set_index('model')
E3S = pd.read_csv(_A1 + 'e2e/E3_sem_compare.csv'); E3L = pd.read_csv(_A1 + 'e2e/E3_ldsc_compare.csv').set_index('trait')
# duplicate-variant sensitivity: single value recomputed from the saved e2e outputs, one precision (4 d.p.) everywhere
_Y = E3S[E3S.model.str.startswith('primary')]
DUP_SEM = float(_Y[['d_rg_DF', 'd_resid', 'd_tot', 'd_fac', 'd_res']].abs().max().max())      # 0.000295 -> 0.0003
DUP_CFI = float(_Y.d_CFI.abs().max())                                                          # 0.0021
DUP_LDSC = float(E3L.loc['yuan', 'max_abs_d_rg'])                                              # 0.0016
DUP_SEM_S, DUP_CFI_S, DUP_LDSC_S = f"{DUP_SEM:.4f}", f"{DUP_CFI:.4f}", f"{DUP_LDSC:.4f}"
assert DUP_SEM_S == '0.0003' and DUP_LDSC_S == '0.0016'
_COMMIT_OLD = 'd45b8dc7081c5bb0472a8f3a1a6492a82f6d8f32'
SUBMISSION_COMMIT = open('/workspace/afdep_mr/manuscript_v6_1/work/SUBMISSION_COMMIT.txt').read().strip() if __import__('os').path.exists('/workspace/afdep_mr/manuscript_v6_1/work/SUBMISSION_COMMIT.txt') else _COMMIT_OLD
CODE_AVAIL = (f"Analysis code, software versions and input checksums are available at https://github.com/shiyongfeng-R/Depression-AF-SharedCV-Genetics (MIT License; submission version = commit {SUBMISSION_COMMIT}) and will be archived at Zenodo with a DOI upon acceptance. "
              "An end-to-end rerun of the primary genomic SEM (MD5 check, munging, LDSC, SEM; folder repro/code/v6_e2e of that commit) reproduced the reported values (Supplementary Note 3).")

# ---- quantities ----
SPEC_LAB = {'primary|b_free|mdd2025': 'primary', 'primary|afhf|b_free|mdd2025': 'primary', 'primary|b_free|ipsych_exclukb': 'iPSYCH–PGC depression', 'primary|afhf|b_free|ipsych_exclukb': 'iPSYCH–PGC depression',
            'primary|b_free|finngen_dep': 'FinnGen depression', 'primary|afhf|b_free|finngen_dep': 'FinnGen depression', 'primary|b_free|howard': 'Howard depression', 'primary|afhf|b_free|howard': 'Howard depression',
            'ukbaf|b_free|mdd2025': 'UKB AF', 'ukbaf|afhf|b_free|mdd2025': 'UKB AF', 'hf_fg|b_free|mdd2025': 'FinnGen HF', 'hf_fg|afhf|b_free|mdd2025': 'FinnGen HF',
            'hf_shah|b_free|mdd2025': 'Shah HF', 'hf_shah|afhf|b_free|mdd2025': 'Shah HF', 'istroke|b_free|mdd2025': 'ischaemic stroke', 'istroke|afhf|b_free|mdd2025': 'ischaemic stroke'}
_lt = D1[D1.fac < D1.tot]                                   # specifications in which the factor component is smaller than the total
LT_KEYS = list(_lt.index); N_LT = len(_lt)
N16 = len(D1)
n_no = int((D10.fac >= D10.tot).sum()); n_cov = int((D11.fac >= D11.tot).sum())
assert N16 == 16 and N_LT == 3 and n_no == 7 and n_cov == 6 and N16 - N_LT == n_ge == 13
share_min = D1.share.min(); share_lo_min_no = D10.share_lo.min(); share_lo_min_cov = D11.share_lo.min(); share_min_no = D10.share.min()
rr_hi_no = D10.resrg_hi.max(); rr_hi_cov = D11.resrg_hi.max()
def _spec_txt(k):
    r = D1.loc[k]; cov = 'with' if r.afhf else 'without'
    return f"{SPEC_LAB[k]} {cov} the AF–HF covariance (factor component {r3(r.fac)} versus total {r3(r.tot)}; ratio {_k2(r.share, r.share_lo, r.share_hi)})"
LT_TXT = '; '.join(_spec_txt(k) for k in LT_KEYS)
pb = D3F.loc['primary|b_noafhf|mdd2025']; pc = D3F.loc['primary|c_afhf|mdd2025']; g4 = G2F.loc['primary|a_cvd4']; cv = D3C.loc['primary|c_afhf|mdd2025']
_R3 = pd.read_csv(_A1 + 'res/D3_corr_residuals.csv')
def _resmax(model, excl=()):
    g = _R3[(_R3.model == model) & (_R3.row < _R3.col)].copy(); g['a'] = g.resid.abs()
    return g.sort_values('a', ascending=False).iloc[0]
rb_af = _R3[(_R3.model == 'primary|b_noafhf|mdd2025') & (_R3.row == 'hf_henry') & (_R3.col == 'yuan')].resid.iloc[0]
rc_top = _resmax('primary|c_afhf|mdd2025'); assert {rc_top.row, rc_top.col} == {'yuan', 'stroke_gs'}
rc_val = abs(rc_top.resid)
def _fit_txt(a, k=3): return f"χ² {a.chisq:.1f}, df {int(a.df)}, χ²/df {a.chisq/a.df:.1f}, CFI {a.CFI:.{k}f}, SRMR {a.SRMR:.3f}, AIC {a.AIC:.1f}"

# ---------------- abstract ----------------
ABSTRACT = ABSTRACT.replace(
    f"Across {nD} specifications, the factor component was at least as large as the total in {n_ge}, and residual correlations above {resrg_hi_max:.2f} were excluded. ",
    f"Across {nD} sensitivity specifications (overlapping consortia, with and without a post hoc covariance), the factor component was at least as large as the total in {n_ge}, and residual correlations above {resrg_hi_max:.2f} were excluded. ")
assert 'sensitivity specifications' in ABSTRACT and len(ABSTRACT.split()) <= 150, len(ABSTRACT.split())

# ---------------- introduction ----------------
INTRO = list(V6.INTRO)
INTRO[3] = rep(INTRO[3], "Throughout, we report point estimates with 95% confidence intervals (CIs).",
    "Bergstedt and colleagues did not estimate how much of the depression–AF correlation passes through their factor; we quantify this factor component and bound the remaining AF residual component. Throughout, we report point estimates with 95% confidence intervals (CIs).")

# ---------------- results ----------------
_NOCOV = (f"The conclusion did not depend on the post hoc covariance. Without it, the factor component exceeded the total in the primary model ({r3(P0.fac)} versus {r3(P0.tot)}) and in {n_no} of 8 specifications, the exception being UKB AF (factor component {r3(U0.fac)} versus total {r3(U0.tot)}; ratio {_k2(U0.share, U0.share_lo, U0.share_hi)}), and the upper 95% limit of the residual correlation was at most {r3(rr_hi_no)}; "
          f"with it, the factor component was at least as large as the total in {n_cov} of 8 specifications, the exceptions being UKB AF and Howard depression, and the upper limit was at most {r3(rr_hi_cov)}. "
          f"The factor component was therefore smaller than the total in {N_LT} of {N16} specifications: {LT_TXT}. In each, the residual component was positive but its 95% CI included zero, and the ratio of factor component to total was at least {r2(share_min)} (lower 95% limit at least {r2(share_lo_min)}).")
def RESULTS():
    T0 = V6.RESULTS(); out = []
    for it in T0:
        if isinstance(it, str):
            if it.startswith('Fit of the primary model was moderate'):
                it = ("The four-indicator factor structure, with AF as an outcome of the factor and its own residual, was coded before the models were first fitted (a priori, not registered); the AF–HF residual covariance was added post hoc after inspection of misfit. "
                      f"The four-indicator factor alone fitted well ({_fit_txt(g4, 4)}). The primary model without the AF–HF residual covariance fitted moderately ({_fit_txt(pb)}). "
                      f"In its correlation-scale residual matrix, AF covaried with HF beyond the factor (residual {r3(rb_af)}, the largest residual involving AF; Supplementary Table 3.5), so we freed the AF–HF residual covariance (unstandardized estimate {cv.est:.4f}, 95% CI {cv.lo:.4f} to {cv.hi:.4f}; standardized {cv.std_all:.2f}; Supplementary Table 3.4). "
                      "This modification was post hoc and driven by misfit, but it is biologically plausible: AF and HF each predispose to the other, share atrial and myocardial remodelling, and frequently coexist,[@wang2003,kotecha2015] and AF liability is associated with HF in MR analyses.[@shah2020] "
                      f"Freeing this covariance improved fit ({_fit_txt(pc)}; Extended Data Table 2), reduced the AF genetic variance explained by the factor to 15% (95% CI 12–19%), and moved the residual depression–AF correlation towards zero (rg −0.022 [−0.061 to 0.017]; Table 1 and Fig. 2c). "
                      f"Fit remained imperfect (χ² P=2×10⁻¹¹), and the largest remaining residual was between AF and stroke ({r3(rc_val)}; Supplementary Table 3.5), which we did not model. We therefore report every result with and without the covariance. ")
            if it.startswith('The AF genetic variance explained by the factor is not the share'):
                it = it.rstrip() + ' ' + _NOCOV
                it = it.replace(f"Across all {nD} specifications", f"Across all {nD} sensitivity specifications (which reuse overlapping consortia and are not independent validations)")
            if it.startswith('With 145 instruments'):
                it = rep(it, "was associated with AF (odds ratio (OR) 1.19; 95% CI 1.12–1.27)", "was associated with AF (inverse-variance weighted (IVW) odds ratio (OR) 1.19; 95% CI 1.12–1.27)")
                it = rep(it, "(OR 1.20; 1.11–1.31; Fig. 3", "(IVW OR 1.20; 1.11–1.31; Fig. 3")
                it = rep(it, "Robust estimators agreed, MRlap correction gave 1.17 (1.10–1.25), the association was also observed with UKB AF (OR 1.26; 1.15–1.38), and AF liability was not associated with depression (OR 1.01; 0.99–1.03).",
                         "Robust estimators agreed. The MRlap-corrected estimate was OR 1.17 (1.10–1.25); MRlap uses its own set of 147 instruments, in which the uncorrected IVW estimate was 1.15, so it is not a correction of the 1.19 above (Supplementary Table 5). The association was also observed with UKB AF (IVW OR 1.26; 1.15–1.38), and AF liability was not associated with depression (IVW OR 1.01; 0.99–1.03).")
        out.append(it)
    return out

# ---------------- discussion ----------------
def DISCUSSION():
    Dd = V6.DISCUSSION(); out = []
    for it in Dd:
        if it.startswith('Of the two hypotheses'):
            it = rep(it, "was as large as or larger than the total in 13 of 16 specifications; the lower 95% confidence limit of its ratio to the total was 0.51 or higher in all.",
                     f"was as large as or larger than the total in {n_ge} of {N16} sensitivity specifications; the lower 95% confidence limit of its ratio to the total was {r2(share_lo_min)} or higher in all. These specifications reuse overlapping consortia and are not independent validations. In the {N_LT} in which the factor component was smaller than the total (Howard depression and UKB AF), the ratio was at least {r2(share_min)} and the residual component's CI included zero; without the post hoc AF–HF covariance, {n_no} of 8 specifications had a factor component at least as large as the total.")
            it = rep(it, "This pattern held across four depression GWASs and two AF GWASs, although whether the negative residual excluded zero depended on the model.",
                     "The pattern was seen across four depression GWASs and two AF GWASs, with and without the post hoc AF–HF covariance, although whether the negative residual excluded zero depended on the model.")
        if it.startswith('Bergstedt and colleagues showed'):
            it = rep(it, "Our contribution is this quantitative decomposition:",
                     f"Our increment is quantitative and limited: for the depression–AF genetic correlation of {r3(P0.tot)}, a factor component of {r3(P0.fac)} ({r3(P0.fac_lo)} to {r3(P0.fac_hi)}) and a residual component of {r3(P0.res)} ({r3(P0.res_lo)} to {r3(P0.res_hi)}), with upper 95% limits for the residual correlation of at most {r3(rr_hi_no)} without and {r3(rr_hi_cov)} with the AF–HF covariance. It rests on the same factor and overlapping consortia and does not overturn their findings. We reached it as follows:")
        if it.startswith('The hypertension analysis should be read'):
            it = rep(it, "These estimates do not show that blood pressure control would reduce AF risk in people with depression.", "These estimates are statistical decompositions of genetic associations; they do not estimate the effect of any intervention on blood pressure.")
        if it.startswith('In conclusion'):
            it = ("In conclusion, across 16 sensitivity specifications the genetic correlation between depression and AF was largely captured by liability that AF shares with CAD, PAD, HF and stroke, and any positive residual correlation was small (upper 95% confidence limits ≤0.10). "
                  "These results do not show that depression shares no AF-specific liability or that no independent biological mechanism exists, and they do not identify the biology of the shared component.")
        out.append(it)
    return out

# ---------------- methods ----------------
def METHODS():
    M = V6.METHODS(); out = []
    for it in M:
        if isinstance(it, str):
            if it.startswith('The design is shown in Fig. 1.'):
                it = it.replace('the AF–HF residual covariance was added afterwards because of misfit.', 'the AF–HF residual covariance was added afterwards because of misfit (post hoc).')
            if it.startswith('Multivariable LDSC') and 'Primary model:' in it:
                it = rep(it, "Because AF covaried with HF beyond the factor, we also fitted every specification with the AF–HF residual covariance freed; this modification was post hoc and data-driven.",
                         "Because AF covaried with HF beyond the factor, we also fitted every specification with the AF–HF residual covariance freed; this modification was post hoc and data-driven. "
                         "A priori (coded before the first fit; not registered): the four-indicator factor, AF regressed on the factor with its own residual, and depression correlated with the factor and the AF residual. Post hoc: the AF–HF residual covariance, the decomposition and its residual upper bounds, and the end-to-end reproduction. "
                         "Fit was summarized by χ², df, χ²/df, CFI, SRMR and AIC for the factor alone, the model without and the model with the AF–HF covariance (Extended Data Table 2); the AF–HF covariance (unstandardized, Wald 95% CI) and correlation-scale residual matrices are in Supplementary Tables 3.4–3.6 (refit of the same specifications to extract residuals).")
            it = it.replace('differed by at most 0.0003,', f'differed by at most {DUP_SEM_S},')
        out.append(it)
    return out

# ---------------- figure legends ----------------
LEGENDS = list(V6.LEGENDS)
LEGENDS[1] = (LEGENDS[1][0], LEGENDS[1][1].replace('for eight specifications', 'for eight specifications (16 sensitivity specifications with and without the covariance; these reuse overlapping consortia and are not independent validations)'))
assert "prespecified" not in LEGENDS[1][1]
