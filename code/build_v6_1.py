# -*- coding: utf-8 -*-
# v4 build: Nature Cardiovascular Research Article. Manuscript (title page, abstract, main text, Methods, references [main+Methods+ED only],
# statements, legends, Tables 1-2, figures) and Extended Data (ED Tables 1-8).
import re, json, sys
sys.path.insert(0, '/workspace/afdep_mr/manuscript_v6_1/work')
from docx_common import *
import docx_common as DC
import ms_text_v6_1 as T, tables_v3 as TM, nums_v4 as N4
import pandas as pd, numpy as np
from docx.shared import Inches, Pt
OUT = '/workspace/afdep_mr/manuscript_v6_1/'
NEG = re.compile(r'(?<![A-Za-z0-9])-(?=\d)')
def neg(rows): return [[NEG.sub('−', str(c)) for c in r] for r in rows]
def f2(x, d=2): return f"{x:.{d}f}".replace('-', '−')
def cis(b, lo, hi, d=2): return f"{f2(b,d)} ({f2(lo,d)} to {f2(hi,d)})"
def pcs(b, lo, hi): return f"{100*b:.1f} ({100*lo:.1f} to {100*hi:.1f})".replace('-', '−')

# ---------- Nature reference style ----------
def fmt_ref_nature(doi):
    v = REFS[doi]; ca = v.get('cr_authors') or []; names = []
    for last, first in ca:
        if not first and last: names.append(last); continue
        ini = ' '.join(w[0] + '.' for w in re.split(r'[\s\.]+', first.replace('-', ' -')) if w and w[0].isalpha())
        names.append(f"{last}, {ini}")
    if not names:
        pa = v.get('pm_authors') or []
        for x in pa:
            parts = x.split(' '); names.append(parts[0] + ', ' + ' '.join(c + '.' for c in (parts[1] if len(parts) > 1 else '')))
        if not names: names = v.get('pm_collective') or ['Anonymous']
    a = (names[0] + ' et al.') if len(names) > 5 else (', '.join(names[:-1]) + ' & ' + names[-1] if len(names) > 1 else names[0])
    a = a.rstrip('.') + '.' if not a.endswith('et al.') else a
    title = re.sub(r'<[^>]+>', '', (v.get('pm_title') or v['cr_title'])).rstrip('.')
    jr = (v.get('pm_source') or v.get('cr_journal') or '').replace('.', '')
    yr = (v.get('pm_pubdate') or str(v['cr_year']))[:4]
    vol = v.get('pm_vol') or v.get('cr_vol') or ''
    pg = (v.get('pm_pages') or v.get('cr_page') or v.get('pm_elocation') or '').replace('-', '–')
    m = re.fullmatch(r'(\d+)–(\d+)', pg)
    if m and len(m.group(2)) < len(m.group(1)): s1, s2 = m.group(1), m.group(2); pg = f"{s1}–{s1[:len(s1)-len(s2)]}{s2}"
    pg = re.sub(r'^doi: ?\S+$', '', pg)
    return f"{a} {title}. <i>{jr}</i> <b>{vol}</b>{', ' + pg if pg else ''} ({yr})."

def title_page(d, cite):
    para(d, T.TITLE, cite, align='c', bold=True, indent=False, size=14); para(d, '', indent=False)
    para(d, 'Qiang Luo<sup>1</sup>, Yihang Song<sup>1</sup>, Meijia Liu<sup>2</sup>, Xin Zheng<sup>1</sup> & Yongfeng Shi<sup>1</sup>*', indent=False)
    para(d, '<sup>1</sup>Department of Cardiology, the Second Hospital of Jilin University, Changchun, China. <sup>2</sup>Department of Ultrasound, the Second Hospital of Jilin University, Changchun, China.', indent=False)
    para(d, '*e-mail: shiyf@jlu.edu.cn', indent=False)
    para(d, 'ORCID: Yongfeng Shi 0000-0002-0963-4443', indent=False)
    para(d, '', indent=False)
    page_break(d)

def body(d, cite):
    title_page(d, cite)
    heading(d, 'Abstract'); para(d, T.ABSTRACT, cite)
    page_break(d)
    for t in T.INTRO: para(d, t, cite)          # Introduction without heading
    heading(d, 'Results')
    for it in T.RESULTS():
        if isinstance(it, tuple): heading(d, it[1], 2)
        else: para(d, it, cite)
    heading(d, 'Discussion')
    for t in T.DISCUSSION(): para(d, t, cite)
    heading(d, 'Methods')
    for it in T.METHODS():
        if isinstance(it, tuple): heading(d, it[1], 2)
        else: para(d, it, cite)

def back(d, cite):
    heading(d, 'Data availability'); para(d, T.DATA_AVAIL, cite)
    heading(d, 'Code availability'); para(d, T.CODE_AVAIL, cite)
    heading(d, 'Acknowledgements'); para(d, T.ACK + ' ' + T.FUNDING, cite)
    heading(d, 'Author contributions'); para(d, T.CONTRIB, cite)
    heading(d, 'Competing interests'); para(d, T.COMPETING, cite)
    heading(d, 'Additional information'); para(d, 'Extended Data is available for this paper (Extended Data Tables 1–10). Supplementary Information (Supplementary Methods, Supplementary Tables 1–38 and Supplementary Data 1–4) is available for this paper. Correspondence should be addressed to Y.S.', cite)

def legends(d, cite):
    page_break(d); heading(d, 'Figure legends')
    for t, l in T.LEGENDS:
        p = d.add_paragraph(); r = p.add_run(t + ' '); r.bold = True; rich(p, l, cite); para(d, '', indent=False)
    heading(d, 'Extended Data table titles')
    for t, l, *_ in ED_ITEMS():
        p = d.add_paragraph(); r = p.add_run(t + ' '); r.bold = True; rich(p, l, cite)

# ---------- main tables ----------
def table_med():
    rows = []; M2 = T.M2
    lab = {('yuan','cad_aragam'): 'Yuan AF, Aragam CAD', ('yuan','cad_fg'): 'Yuan AF, FinnGen CAD', ('ukbaf','cad_aragam'): 'UKB AF, Aragam CAD', ('ukbaf','cad_fg'): 'UKB AF, FinnGen CAD'}
    for (ou, cad), lb in lab.items():
        r = []
        for q in ['prop_htn', 'prop_cad', 'joint', 'diff']:
            a = T.m2(ou, cad, q, 'v3 independent'); b = T.m2(ou, cad, q, 'cor')
            r.append((a, b))
        rows.append([lb] + [f"{100*a.est:.1f}" for a, _ in r[:1]] + [f"{100*r[0][0].lo:.1f} to {100*r[0][0].hi:.1f}", f"{100*r[0][1].lo:.1f} to {100*r[0][1].hi:.1f}"] +
                    [f"{100*r[1][0].est:.1f}", f"{100*r[1][0].lo:.1f} to {100*r[1][0].hi:.1f}", f"{100*r[1][1].lo:.1f} to {100*r[1][1].hi:.1f}"] +
                    [f"{100*r[2][0].est:.1f} ({100*r[2][1].lo:.1f} to {100*r[2][1].hi:.1f})"])
    H = ['AF and CAD GWASs', 'HTN, %', 'HTN 95% CI, independent', 'HTN 95% CI, overlap-aware', 'CAD, %', 'CAD 95% CI, independent', 'CAD 95% CI, overlap-aware', 'Joint, % (overlap-aware 95% CI)']
    notes = ("Exploratory statistical mediation; estimates depend on the instrument set and assume no pleiotropy outside the modelled paths and no exposure–mediator genetic confounding. Exposure MDD2025 (UKB-free). Product-method proportions from multivariable MR with depression, FinnGen hypertension (HTN) and CAD; each path estimated on its own instrument set (primary). "
             "Independent: CIs from independent normal draws. Overlap-aware: 200,000 multivariate normal draws with the correlation matrix of path estimates from a SNP-level parametric bootstrap in which GWAS errors were correlated according to pairwise LDSC intercepts (Methods). No combination is free of overlap across all components (Extended Data Table 8).")
    return H, neg(rows), notes

def table_primary():
    S = T.S5; B = T.B1; rows = []
    def c3(b, lo, hi): return f"{b:.3f} ({lo:.3f} to {hi:.3f})"
    spec = [('primary', 'mdd2025', 'Primary: Yuan AF; MDD2025'), ('primary', 'ipsych_exclukb', 'iPSYCH–PGC depression'), ('primary', 'finngen_dep', 'FinnGen depression'), ('primary', 'howard', 'Howard depression (includes UKB)'),
            ('ukbaf', 'mdd2025', 'UKB AF'), ('hf_fg', 'mdd2025', 'FinnGen HF'), ('hf_shah', 'mdd2025', 'Shah HF'), ('istroke', 'mdd2025', 'Ischaemic stroke')]
    SETK = {'primary': 'Primary', 'ukbaf': 'UKB AF', 'hf_fg': 'FinnGen HF', 'hf_shah': 'Shah HF', 'istroke': 'Ischaemic stroke'}
    for cn, dep, lab in spec:
        a = S.loc[f"{cn}|b_free|{dep}"]; b = S.loc[f"{cn}|afhf|b_free|{dep}"]
        va = B[(B.set.str.startswith(SETK[cn])) & (B.model == 'AF external (prespecified)')].iloc[0]; vb = B[(B.set.str.startswith(SETK[cn])) & (B.model == 'AF external + AF–HF residual covariance (post hoc)')].iloc[0]
        vs = lambda v: f"{100*v.var_expl:.1f} ({100*v.lo:.1f} to {100*v.hi:.1f})"
        rows.append([lab, c3(a.rg_DF, a.rg_DF_lo, a.rg_DF_hi), (vs(va) if dep == 'mdd2025' else '—'), c3(a.resid_rg, a.resid_lo, a.resid_hi), f"{a.CFI:.3f}/{a.SRMR:.3f}", (vs(vb) if dep == 'mdd2025' else '—'), c3(b.resid_rg, b.resid_lo, b.resid_hi), f"{b.CFI:.3f}/{b.SRMR:.3f}"])
    H = ['Specification', 'rg depression–CVD factor', 'AF h² explained by factor, %', 'Residual rg depression–AF', 'CFI/SRMR', 'AF h² explained, % (+AF–HF cov.)', 'Residual rg depression–AF (+AF–HF cov.)', 'CFI/SRMR (+AF–HF cov.)']
    notes = ("Genomic SEM (DWLS, standardized latent variables). Common cardiovascular factor from CAD (Aragam), PAD (Million Veteran Program peripheral vascular disease), HF (HERMES) and any stroke unless stated; AF regressed on the factor with its own residual; depression correlated with the factor and with the AF residual. "
             "Values are estimates (95% CI); residual rg CIs are Wald CIs. AF h² explained = squared standardized AF loading (delta-method CI); unchanged by the depression GWAS and shown once per cardiovascular set. "
             "Columns 3–5, AF–HF residual covariance fixed at zero (primary specification); +AF–HF cov., AF–HF residual covariance freed (post hoc, after inspection of misfit). rg depression–CVD factor differed by <0.01 between specifications; values without the AF–HF covariance shown. The decomposition of the total depression–AF genetic correlation into factor and residual components is in Extended Data Table 3.")
    return H, neg(rows), notes

# ---------- Extended Data ----------
DEPL = {'mdd2025': 'MDD2025', 'ipsych_exclukb': 'iPSYCH–PGC', 'finngen_dep': 'FinnGen', 'howard': 'Howard'}
TRL = {'T1_Yuan_Aragam_HERMES': 'Yuan / Aragam / HERMES', 'T2_Yuan_Aragam_FGHF': 'Yuan / Aragam / FinnGen HF', 'T3_Yuan_FGCAD_FGHF': 'Yuan / FinnGen CAD / FinnGen HF',
       'T4_UKBAF_Aragam_HERMES': 'UKB AF / Aragam / HERMES', 'T5_UKBAF_FGCAD_FGHF': 'UKB AF / FinnGen CAD / FinnGen HF', 'T6_UKBAF_Aragam_FGHF': 'UKB AF / Aragam / FinnGen HF'}
HFL = {'unconstrained': 'Unconstrained', 'bound': 'Bounded >1×10⁻⁴', 'fix10': 'Fixed 10% of h²', 'fix30': 'Fixed 30% of h²'}
def ed_gsem_fit():
    G = N4.G1; rows = []
    for hf in ['unconstrained', 'bound', 'fix10', 'fix30']:
        for dep in DEPL:
            r = G[(G.triplet == 'T1_Yuan_Aragam_HERMES') & (G.hf_resid == hf) & (G.dep == dep)].iloc[0]
            rows.append([HFL[hf], DEPL[dep], f"{r.chisq:.1f} ({int(r.df)})", f"{r.CFI:.3f}", f"{r.SRMR:.3f}", f"{r.AIC:.1f}", cis(r.lAF, r.lAF_lo, r.lAF_hi), cis(r.lCAD, r.lCAD_lo, r.lCAD_hi), cis(r.lHF, r.lHF_lo, r.lHF_hi), f2(r.hf_resvar_std, 3), cis(r.rg_F, r.F_lo, r.F_hi), cis(r.rg_U, r.U_lo, r.U_hi)])
    H = ['HF residual', 'Depression', 'χ² (df)', 'CFI', 'SRMR', 'AIC', 'Loading AF', 'Loading CAD', 'Loading HF', 'HF residual (std)', 'rg common factor', 'rg AF-specific']
    return H, rows, "Primary triplet: Yuan AF, Aragam CAD, HERMES HF. Genomic SEM, DWLS estimation, standardized latent variables. The cardiovascular measurement part (AF, CAD, HF) is just-identified (df 0); the full model has one degree of freedom, testing only whether depression relates to CAD and HF solely through the factor. Standardized loadings and rg with 95% CIs. Fixed residuals are on the unstandardized scale (10% and 30% of the HF LDSC heritability). Howard depression includes UKB."
def ed_gsem_sens():
    G = N4.G1; rows = []
    for tr in TRL:
        for dep in DEPL:
            b = G[(G.triplet == tr) & (G.hf_resid == 'bound') & (G.dep == dep)].iloc[0]; u = G[(G.triplet == tr) & (G.hf_resid == 'unconstrained') & (G.dep == dep)].iloc[0]
            rows.append([TRL[tr], DEPL[dep], f"{b.CFI:.3f}", f"{b.SRMR:.3f}", f2(b.lHF), cis(b.rg_F, b.F_lo, b.F_hi), cis(b.rg_U, b.U_lo, b.U_hi), f2(u.hf_resvar_std, 3), cis(u.rg_U, u.U_lo, u.U_hi)])
    H = ['AF / CAD / HF GWASs', 'Depression', 'CFI', 'SRMR', 'HF loading', 'rg common factor', 'rg AF-specific', 'HF residual (std), unconstrained', 'rg AF-specific, unconstrained']
    return H, rows, "Bounded HF residual (>1×10⁻⁴) unless stated. All 24 combinations of six AF, CAD and HF sources and four depression GWASs. Howard depression and UKB AF share UKB participants."
OVL = [('mdd2025', 'MDD2025'), ('ipsych_exclukb', 'iPSYCH–PGC'), ('finngen_dep', 'FinnGen dep'), ('htn_fg', 'FinnGen HTN'), ('sbp', 'SBP'), ('dbp', 'DBP'), ('cad_aragam', 'Aragam CAD'), ('cad_fg', 'FinnGen CAD'), ('yuan', 'Yuan AF'), ('ukbaf', 'UKB AF')]
def ed_overlap():
    O = N4.OV; keys = [k for k, _ in OVL if k in O.index]; lab = dict(OVL); rows = []
    for a in keys:
        rows.append([lab[a]] + [('—' if a == b else f2(O.loc[a, b], 3)) for b in keys])
    return ['Trait'] + [lab[k] for k in keys], rows, "Cross-trait LDSC intercepts (sampling-error correlation; approximately N_s·r_p/√(N₁N₂)); values near 0 indicate no participant overlap. MDD2025 includes FinnGen; FinnGen HTN and FinnGen CAD derive from the same participants; Yuan AF includes FinnGen. No mediation triplet (depression, HTN/BP, CAD, AF) has near-zero intercepts across all pairs."
def ed_med():
    M2 = T.M2; rows = []; SCL = {'v3 independent': 'Independent normal draws', 'ind': 'MVN, shared instruments', 'cor': 'MVN, shared instruments + overlap'}
    lab = {('yuan','cad_aragam'): 'Yuan AF, Aragam CAD', ('yuan','cad_fg'): 'Yuan AF, FinnGen CAD', ('ukbaf','cad_aragam'): 'UKB AF, Aragam CAD', ('ukbaf','cad_fg'): 'UKB AF, FinnGen CAD'}
    for (ou, cad), lb in lab.items():
        for sc in ['v3 independent', 'ind', 'cor']:
            x = M2[(M2.outcome == ou) & (M2.cad == cad) & (M2.scenario == sc)].set_index('quantity')
            if len(x) == 0: continue
            rows.append([lb, SCL[sc]] + [pcs(x.loc[q].est, x.loc[q].lo, x.loc[q].hi) for q in ['prop_htn', 'prop_cad', 'joint', 'diff']])
    M1 = N4.M1
    for med, ml in [('htn_fg', 'HTN'), ('sbp', 'SBP'), ('dbp', 'DBP')]:
        for ou, cad in lab:
            x = M1[(M1.dep == 'mdd2025') & (M1.mediator == med) & (M1.cad == cad) & (M1.outcome == ou)]
            if len(x) == 0: continue
            x = x.set_index('quantity')
            rows.append([lab[(ou, cad)], f'Common instrument set, mediator {ml} (overlap-aware)'] + [pcs(x.loc[q].est, x.loc[q].cor_lo, x.loc[q].cor_hi) for q in ['prop_1', 'prop_2', 'joint', 'diff']])
    H = ['AF and CAD GWASs', 'Estimator / CI method', 'Mediator 1 (HTN, or SBP/DBP), %', 'CAD, %', 'Joint, %', 'Difference method, %']
    return H, neg(rows), "Exposure MDD2025. Rows 1–3 per combination: primary separate-instrument-set estimates with three CI methods. Common-instrument-set rows (sensitivity): all paths estimated on the depression instruments, with SNP-level parametric bootstrap CIs (4,000 replicates) under overlap-correlated errors; mediator 1 is FinnGen hypertension, systolic or diastolic blood pressure. MVN, multivariate normal."
def ed_coloc():
    C = N4.C5; rows = []
    TL = {'mdd2025': 'MDD2025', 'yuan': 'Yuan AF', 'ukbaf': 'UKB AF', 'hf_henry': 'HERMES HF', 'cad_aragam': 'Aragam CAD', 'hf_fg': 'FinnGen HF', 'cad_fg': 'FinnGen CAD'}
    cols = [c for c in ['nsnps', 'PP.H0', 'PP.H1', 'PP.H2', 'PP.H3', 'PP.H4'] if c in C.columns]
    for _, r in C.iterrows():
        rows.append([f"{TL.get(r.trait1, r.trait1)} vs {TL.get(r.trait2, r.trait2)}", r.method] + [(str(int(r[c])) if c == 'nsnps' and pd.notna(r[c]) else (f"{r[c]:.3f}" if pd.notna(r[c]) else '—')) for c in cols])
    return ['Trait pair', 'Method'] + cols, rows, "Region chr5:136.95–139.41 Mb (GRCh37). coloc-ABF with default priors (p1=p2=1×10⁻⁴, p12=1×10⁻⁵); coloc-SuSiE with LD from 1000 Genomes European samples (one row per credible-set pair, or ABF fallback when SuSiE found no credible set). PP.H3, distinct causal variants; PP.H4, shared causal variant. LD mismatch between the reference panel and GWAS samples may affect fine-mapping."
def ed_loci():
    L = T.LT.copy(); rows = []
    for _, r in L.iterrows():
        rows.append([r.evidence_tier_v5.split(':')[0].replace('Tier ', ''), r.SNP, f"{int(r.CHR)}:{int(r.POS)}", f"<i>{r.nearest_gene}</i>", r.novelty_catalog.replace('reported for both', 'both').replace('new for ', 'new: '), f"{r.conjfdr:.3f}",
                     ('—' if pd.isna(r.UKBAF_p1) else f"{r.UKBAF_p1:.1e}"), ('—' if pd.isna(r.UKBAF_p1) else ('Bonf' if r.UKBAF_bonf else ('FDR' if r.UKBAF_fdr05 else 'no'))),
                     ('—' if pd.isna(r.FGdep_p1) else f"{r.FGdep_p1:.1e}"), ('—' if pd.isna(r.FGdep_p1) else ('Bonf' if r.FGdep_bonf else ('FDR' if r.FGdep_fdr05 else 'no'))),
                     f"{r.nearest_AF_catalog_dist_bp/1000:.0f}", f"{r.max_r2_AF_catalog_1Mb:.2f}", ('New for AF (>500 kb, low LD)' if r.AF_status_v4.startswith('outside') else ('Known AF region' if r.AF_status_v4.startswith('known') else 'Not reported at GWS (<500 kb, low LD)'))])
    H = ['Tier', 'Lead SNP', 'Chr:pos (GRCh37)', 'Nearest gene', 'Catalog status', 'conjFDR', 'UKB AF P (one-sided)', 'UKB AF passes', 'FinnGen dep P (one-sided)', 'FinnGen dep passes', 'Distance to nearest AF variant, kb', 'Max r² with AF variants (±1 Mb)', 'AF status']
    nt = int(L.n_rep_tests.iloc[0])
    return H, neg(rows), f"Shared loci from conjFDR (MDD2025 × Yuan AF). Tier 1 (stronger), Bonferroni in UKB AF, the only replication sample independent of the discovery data; tier 2 (exploratory), FDR or nominal support in UKB AF only; tier 3 (not independently replicated), Bonferroni only in FinnGen depression, which overlaps MDD2025, or no UKB AF support. Replication P values are one-sided in the discovery direction; Bonferroni threshold 0.05/{nt}={0.05/nt:.5f} across all {nt} replication tests in both datasets; FDR, Benjamini–Hochberg q<0.05 across the same tests. FinnGen depression overlaps MDD2025 (LDSC intercept 0.20) and is not independent. AF variants from the GWAS Catalog (AF traits) and Yuan et al.; r² from 1000 Genomes European samples. '—', variant unavailable."
def ed_compare():
    H = ['Feature', 'Zhou et al. 2024 (J Affect Disord)', 'Bergstedt et al. 2024 (Nat Cardiovasc Res)', 'This study']
    rows = [
     ['Depression GWAS', 'PGC/Howard 2019 (N=807,553; includes UKB)', 'Major depression GWAS (includes UKB)', 'MDD2025 and iPSYCH–PGC, both excluding UKB and 23andMe; Howard and FinnGen secondary'],
     ['AF GWAS', 'IEU meta-analysis (N=1,030,836; includes UKB)', 'AF among cardiovascular diseases', 'Yuan et al. without UKB (192,851 cases); UKB AF (36,075 cases)'],
     ['Hypertension data', 'UKB hypertension', '—', 'FinnGen hypertension; SBP and DBP'],
     ['Design', 'Two-step MR', 'LAVA local rg; genomic SEM of depression and atherosclerotic disease', 'Replication of the four-indicator CVD factor with AF as external outcome; genomic SEM decomposition of AF; MVMR with HTN and CAD jointly; overlap-aware CIs; LAVA; coloc'],
     ['Depression–AF estimate', 'OR 1.073 (1.005–1.146)', 'Smallest rg among CVDs for AF (0.11)', 'IVW OR 1.19 (1.12–1.27); rg with four-indicator CVD factor 0.34; factor explains 23% of AF genetic variance; residual depression–AF rg −0.07 to 0.05 across specifications; no residual was positive with a lower confidence limit above zero (upper 95% limits ≤0.10)'],
     ['Hypertension share', '74.9%', 'Not estimated', f"{100*T.c2['ua'].prop_htn:.0f}–{100*T.c2['yf'].prop_htn:.0f}% (separate sets); {100*T.N4.m1('htn_fg','cad_aragam','yuan','prop_1').est:.0f}% (common set); exploratory"],
     ['Sample overlap handling', 'Not modelled (UKB in all three)', 'Not applicable', 'UKB-free exposures; pairwise LDSC intercepts; overlap-aware MVN CIs'],
    ]
    return H, neg(rows), "Comparison of study design and results; values as reported in each publication. Zhou et al. also reported obesity as a mediator (14.3%)."

G2L = {'primary': 'CAD Aragam, PAD MVP, HF HERMES, any stroke; Yuan AF', 'ukbaf': 'As primary; UKB AF', 'hf_fg': 'As primary; FinnGen HF', 'hf_shah': 'As primary; Shah HF', 'istroke': 'As primary; ischaemic stroke'}
def ed_bergstedt():
    import pandas as pd
    R = '/workspace/afdep_mr/manuscript_v6_1/analysis/res/'
    F = pd.read_csv(R + 'G2_fit.csv').set_index('model'); Fb = pd.read_csv(R + 'G2b_fit.csv').set_index('model'); S = pd.read_csv(R + 'G2_summary_v5.csv').set_index('model')
    Pb = pd.read_csv(R + 'G2b_params.csv')
    HFN = {'primary': 'hf_henry', 'ukbaf': 'hf_henry', 'hf_fg': 'hf_fg', 'hf_shah': 'hf_shah', 'istroke': 'hf_henry'}; AFN = {'primary': 'yuan', 'ukbaf': 'ukbaf', 'hf_fg': 'yuan', 'hf_shah': 'yuan', 'istroke': 'yuan'}
    def afhf_cov(cn, k):
        q = Pb[(Pb.model == k) & (Pb.op == '~~') & (((Pb.lhs == AFN[cn]) & (Pb.rhs == HFN[cn])) | ((Pb.lhs == HFN[cn]) & (Pb.rhs == AFN[cn])))].iloc[0]
        e, se = float(q.Unstand_Est), float(q.Unstand_SE); return f"{e:.4f} ({e-1.96*se:.4f} to {e+1.96*se:.4f})"
    rows = []
    def c3(b, lo, hi): return f"{b:.3f} ({lo:.3f} to {hi:.3f})"
    def fx(r, d=None): return [f"{r.chisq:.1f} ({int(r.df)})", f"{r.chisq/r.df:.1f}", f"{r.CFI:.3f}", f"{r.SRMR:.3f}", f"{r.AIC:.1f}"]
    for cn in G2L:
        a = F.loc[cn + '|a_cvd4']; f = F.loc[cn + '|f_cvd5_AFindicator']
        rows.append([G2L[cn], 'a. CVD factor (4 indicators)'] + fx(a) + ['—', '—', '—', '—'])
        rows.append(['', 'f. AF as 5th indicator'] + fx(f) + ['—', '—', '—', '—'])
        deps = ['mdd2025', 'ipsych_exclukb', 'finngen_dep', 'howard'] if cn == 'primary' else ['mdd2025']
        for dep in deps:
            k = f"{cn}|b_free|{dep}"; r = S.loc[k]; rr = F.loc[k]
            rows.append(['', f"b. AF external, no AF–HF covariance; {DEPL[dep]}"] + fx(rr) + ['—', c3(r.rg_DF, r.rg_DF_lo, r.rg_DF_hi), c3(r.resid_rg, r.resid_lo, r.resid_hi), pfmt(r.wald_p)])
        for dep in deps:
            k = f"{cn}|afhf|b_free|{dep}"
            if k in S.index:
                r = S.loc[k]; rr = Fb.loc[k]; rows.append(['', f'c. + AF–HF residual covariance (post hoc); {DEPL[dep]}'] + fx(rr) + [afhf_cov(cn, k), c3(r.rg_DF, r.rg_DF_lo, r.rg_DF_hi), c3(r.resid_rg, r.resid_lo, r.resid_hi), pfmt(r.wald_p)])
    H = ['Indicators; AF GWAS', 'Model; depression GWAS', 'χ² (df)', 'χ²/df', 'CFI', 'SRMR', 'AIC', 'AF–HF residual covariance (unstandardized; 95% CI)', 'rg depression–CVD factor (95% CI)', 'Residual rg depression–AF (95% Wald CI)', 'Wald P, residual rg']
    return H, neg(rows), ("Genomic SEM (DWLS, standardized latent variables) following Bergstedt et al. (2024): CVD factor from CAD (Aragam), PAD, HF and stroke. PAD = Million Veteran Program peripheral vascular disease GWAS (European ancestry), a public substitute for the van Zuydam et al. PAD GWAS used by Bergstedt et al., whose full summary statistics are not public. "
        "Bergstedt et al. reported CFI >0.999 and SRMR 0.013 for the CVD factor and CFI 0.918 and SRMR 0.072 with AF as an indicator. Model a, four-indicator factor alone; model b, main model without the AF–HF residual covariance (a priori structure: AF regressed on the factor with its own residual, depression correlated with the factor and the AF residual); model c, main model with the AF–HF residual covariance freed post hoc after inspection of misfit. Residual rg = standardized covariance of depression with the AF residual, Wald 95% CI. "
        "χ² differences between nested DWLS models are not likelihood-ratio statistics (they can be negative) and are not reported; inference on the residual rg uses the Wald CI and the Wald P (two-sided z test of the unstandardized covariance). χ²/df and AIC are descriptive; χ² remains significant in every model. AIC is not comparable across rows with different indicators or AF GWASs. Correlation-scale residual matrices for models b and c are in Supplementary Tables 3.5 and 3.6. Howard depression and UKB AF include UKB participants.")
def pfmt(p):
    if p < 0.001: e = f"{p:.1e}".split('e'); return f"{e[0]}×10<sup>{int(e[1])}</sup>".replace('-', '−')
    return f"{p:.3f}" if p < 0.1 else f"{p:.2f}"
def ed_varexp():
    D = T.D1; B = T.B1; rows = []
    SETK = {'primary': 'Primary', 'ukbaf': 'UKB AF', 'hf_fg': 'FinnGen HF', 'hf_shah': 'Shah HF', 'istroke': 'Ischaemic stroke'}
    LAB = {'primary': 'Primary (Yuan AF)', 'ukbaf': 'UKB AF', 'hf_fg': 'FinnGen HF', 'hf_shah': 'Shah HF', 'istroke': 'Ischaemic stroke'}
    def c3(b, lo, hi): return f"{b:.3f} ({lo:.3f} to {hi:.3f})"
    order = [('primary', 'mdd2025'), ('primary', 'ipsych_exclukb'), ('primary', 'finngen_dep'), ('primary', 'howard'), ('ukbaf', 'mdd2025'), ('hf_fg', 'mdd2025'), ('hf_shah', 'mdd2025'), ('istroke', 'mdd2025')]
    for cn, dep in order:
        for hf in (False, True):
            k = f"{cn}|afhf|b_free|{dep}" if hf else f"{cn}|b_free|{dep}"; r = D.loc[k]
            v = B[(B.set.str.startswith(SETK[cn])) & (B.model == ('AF external + AF–HF residual covariance (post hoc)' if hf else 'AF external (prespecified)'))].iloc[0]
            rows.append([(f"{LAB[cn]}; {DEPL[dep]}" if not hf else ''), ('Yes (post hoc)' if hf else 'No'), c3(r.tot, r.tot_lo, r.tot_hi), c3(r.fac, r.fac_lo, r.fac_hi), c3(r.res, r.res_lo, r.res_hi),
                         f"{r.share:.2f} ({r.share_lo:.2f} to {r.share_hi:.2f})", f"{r.resrg:.3f} ({r.resrg_hi:.3f})", f"{100*v.var_expl:.1f} ({100*v.lo:.1f} to {100*v.hi:.1f})"])
    H = ['Specification; depression GWAS', 'AF–HF residual covariance', 'Total rg depression–AF (95% CI)', 'Factor component (95% CI)', 'Residual component (95% CI)', 'Factor/total ratio (95% CI)', 'Residual rg (upper 95% limit)', 'AF h² explained by factor, % (95% CI)']
    return H, neg(rows), ("Four-indicator genomic SEM (DWLS, standardized latent variables) with AF regressed on the common cardiovascular factor. With path b (AF on factor), AF residual variance e, depression–factor covariance c and depression–AF residual covariance ψ: total = (c·b + ψ)/√(b² + e), equal to the observed LDSC rg in every model; factor component = c·b/√(b² + e); residual component = ψ/√(b² + e); residual rg = ψ/√e. Joint 95% CIs by the delta method from the sandwich-corrected genomic SEM sampling covariance (defined parameters); a 1,000-draw parametric bootstrap of the LDSC covariance matrix gave similar intervals (Supplementary Note 3). "
                         "The factor/total ratio exceeds 1 when the residual component is negative; it is a ratio of components, not a mediated proportion. The upper 95% limit of the residual rg is the largest positive residual correlation compatible with the data; no equivalence margin was defined. "
                         "AF h² explained = squared standardized AF loading (delta-method CI); it does not depend on the depression GWAS and is not the share of the depression–AF correlation carried by the factor. AF h² explained for AF as a fifth indicator and for the auxiliary three-indicator models is in Supplementary Note 3. Howard depression and UKB AF include UKB participants.")
def ED_ITEMS():
    return [
     ('Extended Data Table 1 | Genome-wide association study and molecular data sources.', 'Sources, sample sizes, ancestry and overlap notes for all GWAS and molecular datasets.', 'src'),
     ('Extended Data Table 2 | Primary genomic SEM: four-indicator cardiovascular factor (Bergstedt et al. replication) with AF as an external outcome.', 'Fit of the four-indicator factor, AF as a fifth indicator, and the residual depression–AF genetic correlation (Wald CI and P) for all sensitivity combinations, without and with the post hoc AF–HF residual covariance.', ed_bergstedt),
     ('Extended Data Table 3 | Decomposition of the depression–AF genetic correlation into components through and outside the common cardiovascular factor.', 'Total, factor and residual components with joint 95% CIs, factor/total ratio, upper 95% limit of the residual rg and AF genetic variance explained by the factor for 16 genomic SEM specifications.', ed_varexp),
     ('Extended Data Table 4 | Auxiliary three-indicator genomic SEM: identification, fit and Heywood-case handling.', 'Fit indices, standardized loadings and depression genetic correlations under four specifications of the HF residual variance, for four depression GWASs.', ed_gsem_fit),
     ('Extended Data Table 5 | Auxiliary three-indicator genomic SEM: sensitivity to the GWAS used for each trait.', 'Every depression GWAS combined with each AF, CAD and HF source, with bounded and unconstrained HF residual.', ed_gsem_sens),
     ('Extended Data Table 6 | Colocalization at 5q31.', 'coloc-ABF and coloc-SuSiE posterior probabilities for MDD2025 versus AF, AF versus HF and AF versus CAD.', ed_coloc),
     ('Extended Data Table 7 | Candidate shared loci: evidence tiers, replication with multiple-testing correction, LD independence and novelty for AF.', 'All conjFDR loci with evidence tier, one-sided replication P values, Bonferroni and FDR status, distance and LD to reported AF variants.', ed_loci),
     ('Extended Data Table 8 | Pairwise sample overlap among mediation traits.', 'Cross-trait LDSC intercepts for all exposures, mediators and outcomes entering the mediation triplets.', ed_overlap),
     ('Extended Data Table 9 | Exploratory mediation estimates with overlap-aware confidence intervals, and hypertension versus continuous blood pressure.', 'Primary separate-set estimates with three CI methods and common-instrument-set sensitivity estimates with hypertension, SBP or DBP as mediator.', ed_med),
     ('Extended Data Table 10 | Comparison with previous studies of depression, hypertension and AF.', 'Design and results of Zhou et al. (2024) and Bergstedt et al. (2024) compared with this study.', ed_compare),
    ]

def build_ed(cite):
    d = new_doc(double=False, size=9)
    for i, (t, l, fn) in enumerate(ED_ITEMS()):
        if i: page_break(d) if i != 1 else None
        if fn == 'src':
            H, rows, grp, notes = TM.table1()
            _i = [k for k, r in enumerate(rows) if r[0] == 'Sensitivity HF'][0] + 1
            rows = rows[:_i] + [['CVD factor (PAD)', 'Peripheral vascular disease, Million Veteran Program (Verma et al; substitute for PAD)', 'EUR', '42 552/383 626', 'No', '[@verma2024]'],
                                ['CVD factor (stroke)', 'Any stroke, GIGASTROKE (Mishra et al)', 'EUR', '73 652/1 234 808', 'Yes', '[@mishra2022]'],
                                ['Sensitivity stroke', 'Ischaemic stroke, GIGASTROKE (Mishra et al)', 'EUR', '62 100/1 234 808', 'Yes', '[@mishra2022]'],
                                ['Sensitivity HF', 'HF, Shah et al (HERMES 2020)', 'EUR', '47 309/930 014', 'Yes', '[@shah2020]']] + rows[_i:]
            grp = {g + (4 if g >= _i else 0) for g in grp}
            three_line_table(d, H, neg(rows), title=t + ' ' + l, notes=notes, cite=cite, size=7.5, group_rows=grp, widths=[1.0, 2.6, 0.9, 1.3, 0.7, 0.5])
            landscape(d, True)
        else:
            H, rows, notes = fn()
            sz = 5.5 if fn is ed_loci else (6.5 if len(H) > 9 else 7.5)
            n = len(H); first = 1.6 if n > 6 else 2.0; wd = [first] + [(9.4 - first) / (n - 1)] * (n - 1)
            three_line_table(d, H, rows, title=t + ' ' + l, notes=[notes] if isinstance(notes, str) else notes, cite=cite, size=sz, widths=wd)
    return d

def main():
    cite = Cite()
    d = new_doc(double=True); add_page_number(d.sections[0], skip_first=True)
    body(d, cite); nbody = len(cite.order)
    # numbering pass for legends, tables and ED (Nature: ED references continue main numbering)
    legends(new_doc(), cite); H, rows, notes = table_med(); table_primary(); build_ed(cite)
    nall = len(cite.order)
    heading(d, 'References')
    for i, k in enumerate(cite.order, 1):
        p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.35); p.paragraph_format.first_line_indent = Inches(-0.35)
        p.add_run(f"{i}. "); rich(p, fmt_ref_nature(K[k]))
    back(d, cite); legends(d, cite)
    # tables
    page_break(d); landscape(d, True)
    H2, rows2, notes2 = table_primary()
    three_line_table(d, H2, rows2, title=T.TABLE_TITLES['T1'], notes=[notes2], cite=cite, size=8, widths=[1.7, 1.25, 1.1, 1.3, 0.8, 1.1, 1.3, 0.85])
    H, rows, notes = table_med()
    three_line_table(d, H, rows, title=T.TABLE_TITLES['T2'], notes=[notes], cite=cite, size=8.5, widths=[1.6, 0.6, 1.2, 1.2, 0.6, 1.2, 1.2, 1.6])
    landscape(d, False)
    FN = ['Figure1_study_design', 'Figure2_genomicSEM_primary', 'Figure3_MR_MVMR_forest', 'Figure4_LAVA_local', 'Figure5_mediation_HTN_CAD']
    for i, (t, l) in enumerate(T.LEGENDS):
        if i: page_break(d)
        d.add_picture(OUT + f'figures_nature/{FN[i]}.png', width=Inches(6.5))
        p = d.add_paragraph(); r = p.add_run(t); r.bold = True; r.font.size = Pt(10)
    assert len(cite.order) == nall, (len(cite.order), nall)
    d.save(OUT + 'Manuscript_v6.1.docx')
    ed = build_ed(cite); assert len(cite.order) == nall
    ed.save(OUT + 'ExtendedData_v6.1.docx')
    json.dump(dict(order=cite.order, nbody=nbody, nall=nall), open(OUT + 'work/cite_order_v6_1.json', 'w'))
    print('refs body', nbody, 'all main+ED', nall)
main()
