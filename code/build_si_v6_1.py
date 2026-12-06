# v5 Supplementary Information (built from v4 builder): v3 supplement content with its own reference numbering and list (Nature style),
# relabelled Supplementary Methods / Supplementary Tables / Supplementary Data, and cross-references mapped to v4 main/ED items.
import re, sys, os
sys.path.insert(0, '/workspace/afdep_mr/manuscript_v6_1/work')
src = open('build_supp.py').read()
src = src.replace("cite = Cite(); cite.order = list(co['order'])", "cite = Cite()")
src = src.replace("  S5. Second-stage revision (v2) analyses',", "  S5. Second-stage revision (v2) analyses', '  S6. Third-stage analyses: partition of AF liability, hypertension pathway, local analyses and the auxiliary three-indicator model',")
src = src.replace("p = para(d, 'SUPPLEMENTAL MATERIAL', align='c', bold=True, indent=False, size=14)\npara(d, T.TITLE, align='c', indent=False, size=12)",
                  "p = para(d, 'Supplementary Information', align='c', bold=True, indent=False, size=14)\nimport ms_text_v6_1 as T4\npara(d, T4.TITLE, align='c', indent=False, size=12)\npara(d, 'Qiang Luo, Yihang Song, Meijia Liu, Xin Zheng & Yongfeng Shi', align='c', indent=False, size=10)\n"
                  "heading(d, 'Supplementary Note 1 | HERMES Consortium data source and membership')\n"
                  "para(d, 'Heart-failure GWAS summary statistics used in this study were provided by the HERMES (Heart Failure Molecular Epidemiology for Therapeutic Targets) Consortium (GWAS Catalog GCST90728695) and are acknowledged in the main-text Acknowledgements. Named HERMES authors were not included, at the discretion of the study team.')\n"
                  "para(d, 'Nature Portfolio policy states that a list of consortium members who did not directly contribute to a paper may be placed in the Supplementary Information. Rather than transcribe that list, we refer readers to the official membership list published with the primary analysis of these summary statistics: Henry, A. et al. Genome-wide association study meta-analysis provides insights into the etiology of heart failure and its subtypes. Nat. Genet. 57, 815–828 (2025); doi: 10.1038/s41588-024-02064-3. That paper states that full lists of members appear in its Supplementary Information.')\n"
                  "heading(d, 'Supplementary Note 2 | Exploratory GWAS of the common cardiovascular factor and tissue and cell-type enrichment')\n"
                  "for _t in C1_NOTE: para(d, _t, cite)")
src = src.replace("d.save(OUT + 'Supplement_v4.docx'); print('saved')", "SI_DOC = d; SI_CITE = cite")
src = src.replace("'Data S1–S4 (separate files). Instrument-level harmonized data'", "'Supplementary Data 1–4 (separate files): instruments; LAVA blocks; conjFDR loci with evidence tiers and replication/LD checks; SMR results', 'Supplementary References'")
C1_NOTE = [
 "This analysis was added during revision and is exploratory. A GWAS of the four-indicator common factor (CAD, Aragam; PAD, Million Veteran Program; HF, HERMES; any stroke, GIGASTROKE) was run with the commonFactorGWAS function of GenomicSEM (GitHub build da95d43) on 1,122,359 HapMap3 variants (1000 Genomes European reference; minor allele frequency from the same panel), using the multivariable LDSC matrix of the primary model.[@gsem] No variant failed estimation; one returned a negative estimated residual variance, and all other warnings were lavaan option notices. The factor GWAS had 4,028 variants at <i>P</i><5×10<sup>−8</sup>, of which 161 also showed heterogeneity across indicators (Q <i>P</i><5×10<sup>−8</sup>); the genomic inflation factor was 1.61, consistent with polygenicity and the large effective sample size; LDSC intercepts were not used to rescale the factor GWAS. Effective sample size was approximated as the mean of 1/(2<i>pq</i>SE<sup>2</sup>) over variants with minor allele frequency 0.1–0.4 (761,788).",
 "MAGMA v1.10 SNP-wise gene analysis (1000 Genomes European reference, protein-coding genes, gene symbols) gave 17,855 genes, of which 540 passed Bonferroni correction (<i>P</i><2.8×10<sup>−6</sup>); the most significant included <i>LPL</i>, <i>ALDH2</i>, <i>ZPR1</i>, <i>FURIN</i>, <i>ADAMTS7</i>, <i>APOA5</i>, <i>TOMM40</i>, <i>IL6R</i> and <i>GUCY1A1</i>.[@magma] Gene-property analyses (one-sided, conditioned on average expression) used GTEx v8 average log<sub>2</sub> TPM for 54 tissues (Ensembl identifiers mapped to gene symbols with the Human Protein Atlas annotation; 18,520 genes with unique symbols) and Human Protein Atlas single-cell expression for 155 cell types.[@gtex,hpa] Bonferroni thresholds were <i>P</i><9.3×10<sup>−4</sup> (tissues) and <i>P</i><3.2×10<sup>−4</sup> (cell types). The same analyses were run for Howard depression and Yuan AF for comparison. Estimates are MAGMA regression coefficients (β) with 95% CIs.",
 "Common factor. Five tissues passed Bonferroni correction: coronary artery (β 0.065, 95% CI 0.034–0.096; <i>P</i>=1.8×10<sup>−5</sup>), aorta (0.054, 0.027–0.080; <i>P</i>=3.4×10<sup>−5</sup>), uterus (0.047, 0.019–0.076; <i>P</i>=6.1×10<sup>−4</sup>), tibial artery (0.042, 0.016–0.068; <i>P</i>=7.6×10<sup>−4</sup>) and atrial appendage (0.040, 0.015–0.064; <i>P</i>=8.2×10<sup>−4</sup>); left ventricle ranked seventh (<i>P</i>=0.0096). Twelve cell types passed, led by vascular smooth muscle cells (0.054, 0.038–0.069; <i>P</i>=4.0×10<sup>−12</sup>), pericytes (0.047, 0.031–0.062; <i>P</i>=2.2×10<sup>−9</sup>), hepatic stellate cells, smooth muscle cells, cardiomyocytes (0.026, 0.015–0.036; <i>P</i>=1.6×10<sup>−6</sup>), fibroblasts, vascular endothelial cells (0.036, 0.020–0.051; <i>P</i>=4.6×10<sup>−6</sup>), peritubular myoid cells, bone-marrow mesenchymal stromal cells, adipocytes (0.023, 0.011–0.035; <i>P</i>=7.1×10<sup>−5</sup>), endometrial stromal cells and lymphatic endothelial cells. Brain tissues (for example, frontal cortex <i>P</i>=0.96), brain neurons (inhibitory <i>P</i>=0.36; excitatory <i>P</i>=0.45), liver (<i>P</i>=0.30), hepatocytes (<i>P</i>=0.21), whole blood (<i>P</i>=0.83) and macrophages (<i>P</i>=0.29) showed no enrichment. The uterus signal is probably driven by smooth-muscle and stromal genes rather than a reproductive mechanism.",
 "Comparison traits. Depression was enriched in 13 tissues, all brain regions or pituitary (top, frontal cortex BA9: β 0.045, 95% CI 0.030–0.060; <i>P</i>=4.6×10<sup>−9</sup>), and in 15 cell types, led by inhibitory neurons (0.036, 0.027–0.046; <i>P</i>=2.3×10<sup>−15</sup>) and excitatory neurons. AF was enriched in 16 tissues, led by atrial appendage (0.117, 0.090–0.145; <i>P</i>=3.9×10<sup>−17</sup>) and left ventricle, and in 16 cell types, led by cardiomyocytes (0.077, 0.065–0.089; <i>P</i>=8.6×10<sup>−37</sup>). No tissue or cell type passed correction for both the factor and depression; all five of the factor's tissues and 10 of its 12 cell types (all except hepatic stellate and endometrial stromal cells) also passed correction for AF.",
 "Interpretation and limitations. The factor's enrichment is vascular and, to a lesser extent, myocardial, consistent with atherosclerotic and myocardial components. Tissue-level enrichment of a composite factor cannot show which genes or pathways carry the depression–factor correlation. Expression panels are from bulk tissue (GTEx) and pooled single-cell atlases (HPA) and do not include disease states; the effective sample size is approximate; and the analyses were not prespecified."]
src = src.replace('S6. Third-Stage (v3) Analyses: Partition of AF Liability, Hypertension Pathway, and Local Analyses',
                  'S6. Third-Stage Analyses: Partition of AF Liability, Hypertension Pathway, Local Analyses, and the Auxiliary Three-Indicator Model')
src = src.replace("['Exposure → outcome', 'IVs', 'Observed OR (<i>P</i>)', 'MRlap-corrected OR (95% CI)',",
                  "['Exposure → outcome', 'IVs', 'Uncorrected IVW OR (<i>P</i>)', 'MRlap-corrected OR (95% CI)',")
exec(compile(src, 'build_supp_v6', 'exec'))
from build_v4_refs import fmt_ref_nature
d = SI_DOC; cite = SI_CITE
page_break(d); heading(d, 'Supplementary References')
for i, k in enumerate(cite.order, 1):
    p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.35); p.paragraph_format.first_line_indent = Inches(-0.35)
    p.add_run(f"{i}. "); rich(p, fmt_ref_nature(K[k]))
# relabel
SUBS = [(r'Supplemental Methods', 'Supplementary Methods'), (r'Supplemental Material', 'Supplementary Information'), (r'SUPPLEMENTAL', 'SUPPLEMENTARY'),
        (r'Data S1–S4', 'Supplementary Data 1–4'), (r'\bData S([1-4])\b', r'Supplementary Data \1'),
        (r'(?<!Supplementary )(?<!Data )(?<![A-Za-z])Table 1\b', 'Extended Data Table 1'), (r'(?<!Supplementary )(?<!Data )(?<![A-Za-z])Table 2\b', 'Extended Data Table @4'), (r'(?<!Supplementary )(?<!Data )(?<![A-Za-z])Table 3\b', 'Table @2'), ('Table @', 'Table '),
        (r'Tables S(\d+)', r'Supplementary Tables \1'), (r'Table S(\d+)', r'Supplementary Table \1'), (r'Figure 2\b', 'Fig. @3'), (r'Figure 3\b', 'Fig. @2'), (r'Figure ([1-5])\b', r'Fig. \1'), (r'Figures ([1-5])', r'Figs. \1'), ('Fig. @', 'Fig. '),
        (r'(?<=[–,] )S(\d+)\b', r'\1'), (r'(?<=–)S(\d+)\b', r'\1'),
        (r'Observed OR \(<i>P</i>\)', 'Uncorrected IVW OR (<i>P</i>)'), (r'\bObserved OR\b', 'Uncorrected IVW OR'), (r'\bv1 main\b', 'first-stage main'), (r'MRlap v1:', 'MRlap (first stage):'), (r' \(v2\)', ''), (r' \(v3\)', ''), (r'Page numbers refer to Manuscript_v4\.pdf\.', 'Locations refer to sections of the manuscript.'), (r'new AF loci', 'candidate shared loci'), (r'four new AF', 'four candidate shared')]
def fix(t):
    for a, b in SUBS: t = re.sub(a, b, t)
    return t
def fixpar(p):
    for r in p.runs:
        if r.text: r.text = fix(r.text)
for p in d.paragraphs: fixpar(p)
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs: fixpar(p)

# ---------------- v6: Supplementary Note 3 (decomposition, bootstrap, AF variance explained, end-to-end reproduction, timeline) ----------------
import pandas as _pd
_A = '/workspace/afdep_mr/manuscript_v6_1/analysis/'
_D1 = _pd.read_csv(_A + 'res/D1_decomposition.csv').set_index('model'); _D2 = _pd.read_csv(_A + 'res/D2_bootstrap.csv').set_index('model')
_B1 = _pd.read_csv(_A + 'res/B1_af_variance_explained.csv'); _MC = _pd.read_csv(_A + 'e2e/E3_munge_compare.csv'); _LC = _pd.read_csv(_A + 'e2e/E3_ldsc_compare.csv')
_SC = _pd.read_csv(_A + 'e2e/E3_sem_compare.csv').set_index('model'); _YC = _pd.read_csv(_A + 'e2e/E3c_yuan_dup_check.csv').set_index('model')
def _m(x, k=3): return f"{x:.{k}f}".replace('-', '−')
def _ci(a, b, c, k=3): return f"{_m(a,k)} ({_m(b,k)} to {_m(c,k)})"
_ML = {'primary|b_free|mdd2025': 'Primary (Yuan AF)', 'primary|afhf|b_free|mdd2025': 'Primary + AF–HF cov.', 'ukbaf|b_free|mdd2025': 'UKB AF', 'ukbaf|afhf|b_free|mdd2025': 'UKB AF + AF–HF cov.'}
page_break(d)
heading(d, 'Supplementary Note 3 | Decomposition of the depression–AF genetic correlation, end-to-end reproduction and analysis timeline')
para(d, "Decomposition. In the four-indicator genomic SEM, AF is regressed on the common cardiovascular factor F (path b; AF residual variance e), and the single-indicator depression latent variable D (variance 1) is correlated with F (covariance c) and with the AF residual (covariance ψ). The model-implied depression–AF genetic correlation is then (c·b + ψ)/√(b² + e): the factor component c·b/√(b² + e) plus the residual component ψ/√(b² + e). The residual genetic correlation reported in the main text is ψ/√e. All quantities were coded as defined parameters (lavaan ':=' syntax) in GenomicSEM usermodel, which returns delta-method standard errors from the sandwich-corrected sampling covariance of the free parameters; 95% CIs are estimate ± 1.96 SE. The model-implied total equalled the observed LDSC genetic correlation (to <1×10⁻⁵) in all 16 models, as expected because the depression–AF covariance is saturated in these models. This is a decomposition of genetic covariance into variance components, not causal mediation; the factor/total ratio exceeds 1 when the residual component is negative.")
para(d, "Parametric bootstrap. As a check on the delta-method intervals, 1,000 genetic covariance matrices were drawn from a multivariate normal distribution with the LDSC estimate as mean and the LDSC sampling covariance matrix V as covariance, and each of the four MDD2025 models (Yuan AF or UKB AF, without or with the AF–HF residual covariance) was refitted (seed 20261206). Percentile intervals were close to the delta-method intervals (Supplementary Table 3.1).")
_rows = []
for k in _ML:
    a = _D1.loc[k]; b = _D2.loc[k]
    _rows.append([_ML[k], _ci(a.fac, a.fac_lo, a.fac_hi), f"{_m(b.fac_lo)} to {_m(b.fac_hi)}", _ci(a.res, a.res_lo, a.res_hi), f"{_m(b.res_lo)} to {_m(b.res_hi)}", f"{_m(a.resrg_hi)} / {_m(b.resrg_hi)}", f"{_m(a.share_lo,2)} to {_m(a.share_hi,2)} / {_m(b.share_lo,2)} to {_m(b.share_hi,2)}", str(int(b.n_ok))])
three_line_table(d, ['Model (MDD2025)', 'Factor component, delta (95% CI)', 'Factor component, bootstrap 95% interval', 'Residual component, delta (95% CI)', 'Residual component, bootstrap 95% interval', 'Upper 95% limit of residual rg, delta / bootstrap', 'Factor/total ratio 95% interval, delta / bootstrap', 'Converged draws'],
                 _rows, title='Supplementary Table 3.1. Delta-method and parametric-bootstrap intervals for the decomposition', notes=['Bootstrap: 1,000 draws of the LDSC genetic covariance matrix from N(S, V); percentile intervals over converged draws. The ratio is unstable when the total is small, so its bootstrap interval can be wider and asymmetric.'], cite=cite, size=7)
_rows = []
for _, r in _B1.iterrows():
    _rows.append([r.set.replace('Primary (Aragam CAD, MVP PAD, HERMES HF, any stroke; Yuan AF)', 'Primary (CAD Aragam, PAD MVP, HF HERMES, any stroke; Yuan AF)'), r.model.replace('AF external (prespecified)', 'AF external (primary specification)'), f"{r.loading:.3f} ({r.loading_se:.3f})", f"{100*r.var_expl:.1f} ({100*r.lo:.1f} to {100*r.hi:.1f})", f"{r.CFI:.3f}", f"{r.SRMR:.3f}"])
three_line_table(d, ['Cardiovascular set', 'Model', 'Standardized AF loading (SE)', 'AF genetic variance explained by the factor, % (95% CI)', 'CFI', 'SRMR'], _rows,
                 title='Supplementary Table 3.2. Proportion of AF genetic variance explained by the common cardiovascular factor (all specifications)',
                 notes=['Squared standardized loading (or regression coefficient) of AF on the factor; delta-method 95% CI. This is the share of AF genetic variance, not the share of the depression–AF genetic correlation carried by the factor (Extended Data Table 3). Three-indicator models (auxiliary) have a just-identified measurement part.'], cite=cite, size=7)
p0 = _SC.loc['primary|b_free|mdd2025']
para(d, "End-to-end reproduction. The primary four-indicator model was reproduced from the input GWAS summary statistics in a clean R session (Rscript --vanilla; R 4.5.0, GenomicSEM 0.0.5) on 6 December 2026 (Pacific/Apia time), by the same team (internal re-run, not independent replication): (1) the seven input files (MDD2025, Yuan AF, UKB AF, CAD Aragam, HF HERMES, PAD MVP, stroke GIGASTROKE) matched their recorded MD5 checksums; (2) each was re-munged to HapMap3 variants (alleles matched to the LDSC reference, Z = β/SE oriented to the reference allele, effective N = 4/(1/N_cases + 1/N_controls)); (3) multivariable LDSC was re-run on the re-munged files (not on stored matrices); (4) the primary and UKB AF models, without and with the AF–HF residual covariance, were refitted (Supplementary Table 3.3).")
_n_yd = int(_MC.set_index('id').loc['yuan', 'n_pub'] - _MC.set_index('id').loc['yuan', 'n_new'])
para(d, f"Re-munged files were identical to those used originally for six traits (same variants, maximum |ΔZ| <1×10⁻¹²). For Yuan AF, the file used originally retained {_n_yd:,} duplicated rsIDs (multi-allelic records), which the re-run removed; this changed the Yuan AF LDSC heritability from {_LC.set_index('trait').loc['yuan','h2_pub']:.4f} to {_LC.set_index('trait').loc['yuan','h2_new']:.4f} and genetic correlations involving Yuan AF by at most {_LC.set_index('trait').loc['yuan','max_abs_d_rg']:.4f}. Models with UKB AF were reproduced exactly (all differences <1×10⁻⁶). With Yuan AF, correlations and decomposition components differed by at most {max(abs(_SC.loc[['primary|b_free|mdd2025','primary|afhf|b_free|mdd2025'], c]).max() for c in ['d_rg_DF','d_resid','d_tot','d_fac','d_res']):.4f} and CFI by at most {abs(_SC.loc[['primary|b_free|mdd2025','primary|afhf|b_free|mdd2025'],'d_CFI']).max():.4f}; none of the values reported to two decimal places changed. Re-running LDSC with the original Yuan AF file and otherwise re-munged inputs reproduced the reported Yuan AF models (maximum difference {_YC.maxdiff.max():.1e}), confirming that the duplicate records explain the small differences. Reported values were not changed.")
_rows = []
for k in _ML:
    r = _SC.loc[k]
    _rows.append([_ML[k], f"{r.chisq:.1f} / {r.chisq_pub:.1f}", f"{r.CFI:.4f} / {r.CFI_pub:.4f}", f"{r.rg_DF:.4f} / {r.rg_DF_pub:.4f}", f"{_m(r.resid_rg,4)} / {_m(r.resid_rg_pub,4)}", f"{_m(r.tot,4)} / {_m(r.tot_pub,4)}", f"{_m(r.fac,4)} / {_m(r.fac_pub,4)}", f"{_m(r.res,4)} / {_m(r.res_pub,4)}"])
three_line_table(d, ['Model (MDD2025)', 'χ², re-run / reported', 'CFI', 'rg depression–factor', 'Residual rg', 'Total rg', 'Factor component', 'Residual component'], _rows,
                 title='Supplementary Table 3.3. End-to-end reproduction of the primary four-indicator genomic SEM (MD5 check → munging → LDSC → SEM)', notes=['Each cell: re-run / reported value. Scripts and logs: repository folder v6_e2e (E3_e2e_primary.R, E3b_sem_from_fresh_ldsc.R, E3c_yuan_dup_check.R).'], cite=cite, size=7)
para(d, "Analysis timeline. The genomic SEM stage was added after the first-stage MR results (Supplementary Methods S1 describes the first-stage plan). The four-indicator specification, following Bergstedt and colleagues, was coded before it was first fitted (analysis script time-stamped about five minutes before the first results) and was fixed as the primary second-stage model after that first fit, replacing an earlier three-indicator model, which became auxiliary. The AF–HF residual covariance was added afterwards because of misfit. This sequence is documented only in the project's time-stamped working log and analysis-file timestamps; the genomic SEM was not registered, and we do not describe it as prespecified. The direct decomposition, the residual upper bounds and the end-to-end reproduction were added in the final revision in response to internal review.")

_commit = open('/workspace/afdep_mr/manuscript_v6_1/work/SUBMISSION_COMMIT.txt').read().strip()
para(d, f"The scripts and saved outputs of this end-to-end rerun, and of the residual-matrix extraction added in revision (D3_fit_residuals.R), are in repository folder code/v6_e2e of commit {_commit}.")

_F3 = _pd.read_csv(_A + 'res/D3_fit.csv').set_index('model')
_C3 = _pd.read_csv(_A + 'res/D3_afhf_cov.csv').set_index('model')
_R3 = _pd.read_csv(_A + 'res/D3_corr_residuals.csv')
_G2a = _pd.read_csv(_A + 'res/G2_fit.csv').set_index('model')
class _FR: pass
def _wrap(r):
    o = _FR(); o.chisq, o.df, o.CFI, o.SRMR, o.AIC = r.chisq, r.df, r.CFI, r.SRMR, r.AIC; return o
def _fitrow(lab, r, cov='—'):
    cfi = f"{r.CFI:.4f}" if r.CFI >= 0.999 else f"{r.CFI:.3f}"
    return [lab, f"{r.chisq:.1f}", str(int(r.df)), f"{r.chisq/r.df:.1f}", cfi, f"{r.SRMR:.3f}", f"{r.AIC:.1f}", cov]
_rows = [_fitrow('Four-indicator factor alone (a priori)', _wrap(_G2a.loc['primary|a_cvd4']))]
for k, lab in [('primary|b_noafhf|mdd2025', 'Primary model, no AF–HF covariance (a priori structure; MDD2025, Yuan AF)'),
               ('primary|c_afhf|mdd2025', 'Primary model, with AF–HF covariance (post hoc)'),
               ('ukbaf|b_noafhf|mdd2025', 'UKB AF, no AF–HF covariance'),
               ('ukbaf|c_afhf|mdd2025', 'UKB AF, with AF–HF covariance (post hoc)')]:
    r = _F3.loc[k]; cov = '—'
    if k in _C3.index:
        c = _C3.loc[k]; cov = f"{c.est:.4f} ({c.lo:.4f} to {c.hi:.4f}); standardized {c.std_all:.2f}"
    _rows.append(_fitrow(lab, r, cov))
three_line_table(d, ['Model', 'χ²', 'df', 'χ²/df', 'CFI', 'SRMR', 'AIC', 'AF–HF residual covariance (unstandardized; 95% CI)'], _rows,
                 title='Supplementary Table 3.4. Fit indices and the post hoc AF–HF residual covariance for the primary and UKB AF genomic SEM',
                 notes=['Refit of the already-specified models (same stored LDSC matrices) to extract fit indices, the AF–HF covariance and residual matrices; no new model was introduced. AIC is comparable only among models with the same indicators. χ² remains significant in the full models. The four-indicator-factor row is from the stored G2 fit (identical specification).'], cite=cite, size=7)

TL = {'cad_aragam':'CAD','pad_mvp':'PAD','hf_henry':'HF','stroke_gs':'Stroke','yuan':'AF','ukbaf':'AF','mdd2025':'MDD2025'}
def _rmat(model, traits):
    P = _R3[_R3.model==model].pivot(index='row', columns='col', values='resid')
    rows = []
    for i,a in enumerate(traits):
        row = [TL[a]]
        for j,b in enumerate(traits):
            v = float(P.loc[a,b]); row.append('—' if i==j else f"{v:.3f}".replace('-','−'))
        rows.append(row)
    return rows
_tp = ['cad_aragam','pad_mvp','hf_henry','stroke_gs','yuan','mdd2025']
_blank = [''] + ['']*6
three_line_table(d, ['']+[TL[t] for t in _tp], _rmat('primary|b_noafhf|mdd2025', _tp)+[_blank]+_rmat('primary|c_afhf|mdd2025', _tp),
                 title='Supplementary Table 3.5. Correlation-scale residual matrices for the primary model (MDD2025, Yuan AF), without and with the AF–HF residual covariance',
                 notes=['Upper block: model without the AF–HF residual covariance. Lower block: model with the covariance freed (post hoc). Residual = observed LDSC genetic correlation minus the model-implied correlation. Diagonal omitted. The largest residual involving AF in the upper block is AF–HF (0.136); after freeing that covariance, the largest remaining residual is AF–stroke (0.171), which was not modelled. SRMR computed from these residuals matches the reported SRMR.'], cite=cite, size=7)
_tu = ['cad_aragam','pad_mvp','hf_henry','stroke_gs','ukbaf','mdd2025']
three_line_table(d, ['']+[TL[t] for t in _tu], _rmat('ukbaf|b_noafhf|mdd2025', _tu)+[_blank]+_rmat('ukbaf|c_afhf|mdd2025', _tu),
                 title='Supplementary Table 3.6. Correlation-scale residual matrices for the UKB AF models (MDD2025), without and with the AF–HF residual covariance',
                 notes=['Upper block: without the AF–HF residual covariance. Lower block: with the covariance freed (post hoc). The largest residual involving AF in the upper block is AF–HF (0.182); after freeing that covariance, the largest remaining residual is AF–stroke (0.184), which was not modelled.'], cite=cite, size=7)

d.save('/workspace/afdep_mr/manuscript_v6_1/SupplementaryInformation_v6.1.docx'); print('SI refs', len(cite.order))
