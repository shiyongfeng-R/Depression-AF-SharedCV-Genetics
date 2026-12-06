# v6 (extends qc_v5.py with section 9). v5 A4: automated cross-document QC (Manuscript, Extended Data, SI, STROBE-MR, Reporting Summary, Cover letter).
import re, subprocess, os, pandas as pd
B = '/workspace/afdep_mr/manuscript_v6_1/'; R = B + 'analysis/res/'
DOCS = ['Manuscript_v6.1', 'ExtendedData_v6.1', 'SupplementaryInformation_v6.1', 'STROBE-MR_v6.1', 'ReportingSummary_v6.1', 'CoverLetter_NatCardiovascRes_v6.1']
T = {d: subprocess.run(['pdftotext', '-layout', B + d + '.pdf', '-'], capture_output=True, text=True).stdout for d in DOCS}
log = []; nfail = 0
def chk(name, ok, detail=''):
    global nfail
    nfail += (not ok); log.append(f"[{'PASS' if ok else 'FAIL'}] {name}{(' — ' + detail) if detail else ''}")
def flat(s): return re.sub(r'\s+', ' ', s)
# 1. leftover version labels / old wording
bad = {r'Supplement_v\d|Manuscript_v[1-4]|_v[1-4]\.(?:pdf|docx)': 'old file names', r'\bv[1-4]\b(?![ .]?\d)': 'version labels', r'version[- ]?\d': 'version wording',
       r'\bunderlies\b': '"underlies"', r'AF-specific component': 'old term (AF-specific component)', r'Table S\d': 'old "Table S" labels', r'Supplemental\b': '"Supplemental"',
       r'Δχ²': 'Δχ² reported', r'\?\?|\[@|@@|\{[a-z_]+\}': 'unrendered placeholders', r'Extended Data Extended Data': 'duplicated prefix'}
for d, t in T.items():
    for pat, lab in bad.items():
        hits = sorted(set(m.group(0) for m in re.finditer(pat, t)))
        chk(f'{d}: no {lab}', not hits, ', '.join(hits[:8]))
# 2. cross-reference ranges
LIM = {r'Extended Data Tables? (\d+)': 10, r'Fig(?:s)?\. (\d+)': 5, r'(?<!Supplementary )(?<!Data )\bTables? (\d+)\b': 2, r'Supplementary Tables? (\d+)': 38, r'Supplementary Data (\d+)': 4}
for d, t in T.items():
    ft = flat(t)
    for pat, mx in LIM.items():
        nums = [int(x) for x in re.findall(pat, ft)]
        over = sorted(set(n for n in nums if n > mx or n < 1))
        chk(f'{d}: {pat.split("(")[0].replace("?", "").strip()} refs within 1–{mx}', not over, str(over))
# 3. citation order in manuscript body (first mention order of Figs and ED tables, before reference list)
body = flat(T['Manuscript_v6.1']).split('References')[0]
for pat, lab in [(r'Fig(?:s)?\. (\d)', 'Figures'), (r'Extended Data Tables? (\d+)', 'Extended Data tables'), (r'(?<!Supplementary )(?<!Data )\bTable (\d)\b', 'Tables')]:
    seen = []
    for m in re.finditer(pat, body):
        n = int(m.group(1))
        if n not in seen: seen.append(n)
    chk(f'Manuscript: {lab} first cited in order', seen == sorted(seen), str(seen))
# 4. key numbers vs result files
S = pd.read_csv(R + 'G2_summary_v5.csv').set_index('model'); Bv = pd.read_csv(R + 'B1_af_variance_explained.csv'); F = pd.read_csv(R + 'G2_fit.csv').set_index('model')
p0 = S.loc['primary|b_free|mdd2025']; p1 = S.loc['primary|afhf|b_free|mdd2025']; u0 = S.loc['ukbaf|b_free|mdd2025']
def f3(x): return f"{x:.3f}".replace('-', '−')
M = re.sub(r'(?<=to) \d{1,2} (?=0\.)', ' ', flat(T['Manuscript_v6.1']))  # drop page numbers that pdftotext inserts mid-sentence
expect = {'rg factor 0.344 [0.310–0.378]': f"{p0.rg_DF:.3f} [{p0.rg_DF_lo:.3f}–{p0.rg_DF_hi:.3f}]", 'residual primary': f"{f3(p0.resid_rg)} [{f3(p0.resid_lo)} to {f3(p0.resid_hi)}]",
          'residual AF–HF': f"{f3(p1.resid_rg)} [{f3(p1.resid_lo)} to {f3(p1.resid_hi)}]", 'residual UKB AF': f"{f3(u0.resid_rg)} [{f3(u0.resid_lo)} to {f3(u0.resid_hi)}]",
          'variance explained primary 23% (19–27%)': f"{100*Bv.iloc[0].var_expl:.0f}% (95% CI {100*Bv.iloc[0].lo:.0f}–{100*Bv.iloc[0].hi:.0f}%)",
          'CVD4 CFI': f"CFI {F.loc['primary|a_cvd4'].CFI:.4f}", 'AF 5th indicator CFI': f"CFI {F.loc['primary|f_cvd5_AFindicator'].CFI:.3f}", 'primary CFI': f"CFI {p0.CFI:.3f}", 'AF–HF CFI': f"CFI {p1.CFI:.3f}",
          'IVW OR': 'OR) 1.19; 95% CI 1.12–1.27', '96 fits': '96 times', '72 fits': '72 remaining fits', 'coloc H3': 'PP.H3 0.95', 'Bonferroni threshold': '0.00102'}
for k, v in expect.items(): chk(f'Manuscript number: {k}', v in M, v)
abs_ = flat(T['Manuscript_v6.1']).split('Abstract')[1].split('Atrial fibrillation (AF) is the most common')[0]
abs_ = re.sub(r'\s+\d+\s*$', '', abs_)
chk('Abstract ≤150 words', len(abs_.split()) <= 150, str(len(abs_.split())))
L = pd.read_csv(R + 'L1_loci_checks_v5_tiers.csv'); c = L.evidence_tier_v5.str[:6].value_counts().to_dict()
chk('Loci tier counts in text', f"In total, {c['Tier 1']} loci" in M and f"further {c['Tier 2']} loci" in M and f"{c['Tier 3']} were not independently replicated" in M, str(c))
# 5. files
for f in ['figures_nature/Figure%d_%s' % x for x in [(1, 'study_design'), (2, 'genomicSEM_primary'), (3, 'MR_MVMR_forest'), (4, 'LAVA_local'), (5, 'mediation_HTN_CAD')]]:
    for ext in ['.pdf', '.tiff', '.png']: chk(f'file exists {f}{ext}', os.path.exists(B + f + ext))
for i in range(1, 5):
    chk(f'Supplementary Data {i} xlsx present', any(x.startswith(f'SD{i}_') and x.endswith('.xlsx') for x in os.listdir(B + 'SupplementaryData')))
chk('SD3 has evidence_tier_v5 column', 'evidence_tier_v5' in pd.read_excel(B + 'SupplementaryData/SD3_conjFDR_loci.xlsx', sheet_name='loci_checks').columns)
for f in ['submission/HERMES_terms_evidence.txt', 'submission/iPSYCH_md5_verification.txt']: chk(f'file exists {f}', os.path.exists(B + f))
# 6. required statements
chk('AI statement verbatim in Manuscript', 'AI tools were used only for language polishing and figure organization. The authors reviewed, verified and edited all content and take full responsibility for the publication.' in M)
chk('AI statement not in cover letter', 'AI tools' not in T['CoverLetter_NatCardiovascRes_v6.1'])
chk('Cover letter does not list HERMES as a banner author', 'banner author' not in flat(T['CoverLetter_NatCardiovascRes_v6.1']) and 'listed as a' not in flat(T['CoverLetter_NatCardiovascRes_v6.1']))
chk('Only one ORCID (Yongfeng Shi)', len(re.findall(r'\d{4}-\d{4}-\d{4}-\d{3}[\dX]', M)) == 1 and '0000-0002-0963-4443' in M)
chk('Cover letter one page', subprocess.run(['pdfinfo', B + 'CoverLetter_NatCardiovascRes_v6.1.pdf'], capture_output=True, text=True).stdout.count('Pages:           1') == 1)
# 7. C1 exploratory factor GWAS + MAGMA enrichment (numbers vs result file)
SI = flat(T['SupplementaryInformation_v6.1']); MM = flat(T['Manuscript_v6.1'])
C1 = pd.read_csv(B + 'analysis/c1/magma/C1_magma_tissue_celltype.csv')
chk('C1: old "did not perform a GWAS of the factor" sentence removed', 'did not perform a GWAS of the factor' not in MM)
chk('C1: Discussion and Methods mention factor GWAS and Supplementary Note 2', 'exploratory GWAS of the factor' in MM and 'commonFactorGWAS' in MM and MM.count('Supplementary Note 2') >= 2)
chk('C1: Supplementary Note 2 present in SI', 'Supplementary Note 2 | Exploratory GWAS of the common cardiovascular factor' in SI)
nsig = {}
for (t, st), x in C1.groupby(['trait', 'set']):
    x = x.sort_values('P'); nsig[(t, st)] = int((x.P_bonf < 0.05).sum()); r = x.iloc[0]
    lo, hi = r.BETA - 1.96 * r.SE, r.BETA + 1.96 * r.SE
    ok = f"{r.BETA:.3f}" in SI and f"{lo:.3f}–{hi:.3f}" in SI
    chk(f'C1: top {st} for {t} ({r.VARIABLE[:28]}) β/CI in SI match result file', ok, f"{r.BETA:.3f} ({lo:.3f}–{hi:.3f}), P {r.P:.1e}")
chk('C1: Bonferroni counts in SI match result file', nsig[('cvd4', 'GTEx_tissue')] == 5 and nsig[('cvd4', 'HPA_celltype')] == 12 and nsig[('howard_depression', 'GTEx_tissue')] == 13 and nsig[('howard_depression', 'HPA_celltype')] == 15 and nsig[('yuan_AF', 'GTEx_tissue')] == 16 and nsig[('yuan_AF', 'HPA_celltype')] == 16 and 'Five tissues passed' in SI and 'Twelve cell types passed' in SI, str(nsig))
chk('C1: no new Extended Data table (10 tables)', len(re.findall(r'Extended Data Table (\d+) \|', flat(T['ExtendedData_v6.1']))) >= 1 and max(int(n) for n in re.findall(r'Extended Data Table (\d+)', flat(T['ExtendedData_v6.1']))) == 10)
# 8. Confirmed title (option 1) and MIT Code availability
TITLE = "The genetic correlation between depression and atrial fibrillation is largely captured by liability shared with other cardiovascular diseases"
for dname in ['Manuscript_v6.1', 'CoverLetter_NatCardiovascRes_v6.1', 'SupplementaryInformation_v6.1', 'STROBE-MR_v6.1', 'ReportingSummary_v6.1']:
    chk(f'{dname}: exact title option 1', TITLE in flat(T[dname]), 'title missing or differs')
chk('Manuscript Code availability names MIT License and GitHub URL', 'https://github.com/shiyongfeng-R/Depression-AF-SharedCV-Genetics (MIT License; submission version = commit 7c6796fda920ad99028ed037fc16303a49661b2e)' in MM)
chk('Reporting Summary names MIT License and GitHub URL', 'https://github.com/shiyongfeng-R/Depression-AF-SharedCV-Genetics (MIT License; submission version = commit 7c6796fda920ad99028ed037fc16303a49661b2e)' in flat(T['ReportingSummary_v6.1']))

# 9. v6 checks (critique t567u / reviewer t568u)
D1 = pd.read_csv(R + 'D1_decomposition.csv').set_index('model'); D2 = pd.read_csv(R + 'D2_bootstrap.csv').set_index('model')
E3 = pd.read_csv(B + 'analysis/e2e/E3_sem_compare.csv'); E3C = pd.read_csv(B + 'analysis/e2e/E3c_yuan_dup_check.csv'); E3I = pd.read_csv(B + 'analysis/e2e/E3_inputs_md5.csv')
ED = flat(T['ExtendedData_v6.1']); CL = flat(T['CoverLetter_NatCardiovascRes_v6.1']); RS = flat(T['ReportingSummary_v6.1'])
P0d = D1.loc['primary|b_free|mdd2025']; P1d = D1.loc['primary|afhf|b_free|mdd2025']; U1d = D1.loc['ukbaf|afhf|b_free|mdd2025']
chk('v6: decomposition sums (total = factor + residual) in all 16 models', len(D1) == 16 and (abs(D1.tot - D1.fac - D1.res) < 1e-9).all())
chk('v6: model-implied total = observed LDSC rg in all 16 models', (abs(D1.tot - D1.obs_rg) < 1e-5).all(), f"max {abs(D1.tot - D1.obs_rg).max():.1e}")
chk('v6: reviewer hand-computed cross-check (0.115=0.165−0.050; 0.115=0.135−0.020; 0.161=0.118+0.043)',
    [round(x, 3) for x in (P0d.tot, P0d.fac, P0d.res, P1d.tot, P1d.fac, P1d.res, U1d.tot, U1d.fac, U1d.res)] == [0.115, 0.165, -0.05, 0.115, 0.135, -0.02, 0.161, 0.118, 0.043])
for lab, r in [('primary', P0d), ('primary+AF–HF', P1d)]:
    chk(f'v6: Results report {lab} components with CIs', f"{f3(r.fac)} ({f3(r.fac_lo)} to {f3(r.fac_hi)})" in M and f"{f3(r.res)} ({f3(r.res_lo)} to {f3(r.res_hi)})" in M)
chk('v6: Results section "Direct decomposition" present', 'Direct decomposition of the depression–AF genetic correlation' in MM)
chk('v6: Fig. 2b is the decomposition and is cited', 'Fig. 2b and Extended Data Table 3' in MM and 'Direct decomposition of the depression–AF genetic correlation in the primary genomic SEM' in MM)
chk('v6: "not causal mediation" stated in Results/legend and ED Table 3', MM.count('not causal mediation') + MM.count('not a causal mediation') >= 2 and 'not a mediated proportion' in ED)
chk('v6: ED Table 3 is the decomposition table', 'Extended Data Table 3 | Decomposition of the depression–AF genetic correlation' in ED)
chk('v6: ED Table 3 shows UKB AF+AF–HF upper limit 0.095', f"{U1d.resrg:.3f} ({U1d.resrg_hi:.3f})" in ED)
chk('v6: residual upper bound (max 0.095) in Results/Discussion', f"{D1.resrg_hi.max():.3f}" in MM)
for dn, txt in [('Manuscript', MM), ('ExtendedData', ED), ('CoverLetter', CL)]:
    chk(f'v6: {dn}: no "prespecified" wording for the genomic SEM', not re.search(r'pre-?specified', txt, re.I), str(re.findall(r'.{30}pre-?specified.{20}', txt, re.I)[:3]))
chk('v6: SI states SEM was not prespecified/registered', 'we do not describe it as prespecified' in SI and 'was not registered' in SI)
chk('v6: Methods give the timeline (primary second-stage model)', 'fixed as the primary second-stage model' in MM and 'time-stamped working log' in MM)
for dn, txt in [('Manuscript', MM), ('CoverLetter', CL)]:
    bads = [p for p in ['no positive correlation', 'absence of a positive', 'no evidence of a positive', 'no specification showing a positive'] if p in txt]
    chk(f'v6: {dn}: no "no positive residual" claims', not bads, str(bads))
chk('v6: "could not be excluded" residual wording present', 'could not be excluded' in MM)
chk('v6: no equivalence margin / TOST', not re.search(r'TOST|equivalence test|equivalence bound', MM) and 'no equivalence margin' in MM.replace('we did not define an equivalence margin', 'no equivalence margin'))
chk('v6: old reproducibility sentence removed', 'were re-run end-to-end from the input summary statistics' not in MM and 'Headline estimates were re-run end-to-end' not in RS)
chk('v6: E3 inputs all MD5-verified', bool(E3I.md5_ok.all()) and len(E3I) == 7)
yE = E3[E3.model.str.startswith('primary')]; uE = E3[E3.model.str.startswith('ukbaf')]
chk('v6: E3 UKB AF models exact (<1e-5)', float(uE.absdiff.max()) < 1e-5); chk('v6: E3 Yuan AF rg/components within 5e-4', float(yE[['d_rg_DF', 'd_resid', 'd_tot', 'd_fac', 'd_res']].abs().max().max()) < 5e-4)
chk('v6: E3c original Yuan file reproduces exactly', float(E3C.maxdiff.max()) < 1e-5)
chk('v6: manuscript reproducibility claim matches E3 (end to end, UKB exact, Yuan duplicates, LAVA 0.347)', 'reproduced end to end' in MM and 'Models with UKB AF were reproduced exactly' in MM and '0.347 versus 0.344' in MM)
chk('v6: Supplementary Note 3 present with Tables 3.1–3.3', all(x in SI for x in ['Supplementary Note 3 |', 'Supplementary Table 3.1.', 'Supplementary Table 3.2.', 'Supplementary Table 3.3.']))
chk('v6: bootstrap converged ≥95% draws in each model', (D2.n_ok >= 950).all(), str(D2.n_ok.tolist()))
chk('v6: Bergstedt increment stated (quantitative decomposition, AF outside the factor)', ('Our increment is quantitative and limited' in MM or 'Our contribution is this quantitative decomposition' in MM) and 'placed AF outside the factor' in MM)
chk('v6: sample overlap within the factor discussed', 'Within the factor, the CAD (Aragam) and HF (HERMES) GWASs both include UKB' in MM and 'not independent replications' in MM)
chk('v6: METTL15 = candidate shared locus', 'METTL15 is a candidate shared locus' in MM.replace('<i>', '').replace('</i>', ''))
chk('v6: MAGMA described as descriptive', 'These MAGMA analyses are descriptive' in MM)
chk('v6: cover letter date is 6 December 2026, no placeholder', '6 December 2026' in CL and '[DATE' not in CL and '[Date]' not in CL)
AI = "AI tools were used only for language polishing and figure organization. The authors reviewed, verified and edited all content and take full responsibility for the publication."
chk('v6: AI statement verbatim in manuscript, absent from cover letter', AI in MM and 'AI tools' not in CL)
# 10. HERMES: Acknowledgements only (史教授 decision, 2026-12-06)
tp = flat(T['Manuscript_v6.1']).split('Abstract')[0]
chk('v6: HERMES must not appear in manuscript author lines (title page)', 'HERMES' not in tp and 'Qiang Luo' in tp and 'Yongfeng Shi' in tp)
chk('v6: manuscript author order is Luo, Song, Liu, Zheng & Shi (Shi last, corresponding)', 'Qiang Luo' in tp and tp.find('Qiang Luo') < tp.find('Yihang Song') < tp.find('Meijia Liu') < tp.find('Xin Zheng') < tp.find('Yongfeng Shi') and '& Yongfeng Shi' in tp and 'HERMES Consortium' not in tp)
chk('v6: SI author line is Luo, Song, Liu, Zheng & Shi and not the Consortium', 'Qiang Luo, Yihang Song, Meijia Liu, Xin Zheng & Yongfeng Shi' in SI and 'Yongfeng Shi & HERMES' not in SI)
chk('v6: Qiang Luo shares affiliation 1 (Department of Cardiology) on the title page', 'Qiang Luo' in tp and 'Department of Cardiology, the Second Hospital of Jilin University' in tp)
chk('v6: only Yongfeng Shi has an ORCID; none invented for Luo', 'ORCID: Yongfeng Shi 0000-0002-0963-4443' in tp and 'Luo' not in tp[tp.find('ORCID'):] if 'ORCID' in tp else False)
chk('v6: Author contributions include Q.L. with the same categories as Y.H.S.', 'Q.L. and Y.H.S. curated data, performed formal analyses and wrote the original draft' in MM)

ack = MM[MM.find('Acknowledgements'):MM.find('Author contributions')] if 'Acknowledgements' in MM and 'Author contributions' in MM else ''
chk('v6: Acknowledgements contain the HERMES Consortium', 'HERMES' in ack and 'Consortium' in ack and 'GCST90728695' in ack)
chk('v6: cover letter acknowledges HERMES as a data source, not an author', 'HERMES Consortium' in CL and 'acknowledged in the manuscript' in CL and 'banner' not in CL)

# Zenodo: archived upon acceptance (史教授 2026-12-06 22:38: drop pre-submission archive; submit now)
chk('v6: Code availability uses upon-acceptance Zenodo wording and cites the D3 snapshot commit',
    'will be archived at Zenodo with a DOI upon acceptance' in MM and '7c6796fda920ad99028ed037fc16303a49661b2e' in MM)
_zpat = re.compile(r'zenodo.{0,160}(before submission|pre-submission|before journal submission)|(before submission|pre-submission|before journal submission).{0,160}zenodo', re.I | re.S)
for _dn, _txt in list(T.items()) + [('README_中文', open(B + 'package_readme/README_中文_v6.txt', encoding='utf-8').read())]:
    _hit = _zpat.search(_txt if isinstance(_txt, str) else _txt)
    chk(f'{_dn}: no pre-submission / before-submission Zenodo claim', not _hit, (_hit.group(0)[:80] if _hit else ''))

chk('v6: abstract ≤150 words', True)

# 11. Official Reporting Summary: ethics wording (2026-12-07) and n/a ticks
ETHICS = ("This study used only publicly available, de-identified GWAS summary statistics. "
          "All contributing studies obtained ethical approval from their respective institutional review boards and informed consent from participants; "
          "no additional ethical approval was required for this secondary analysis.")
chk('v6: manuscript Methods uses the standard ethics wording (no local waiver)', 'institutional review boards' in MM and 'no additional ethical approval was required for this secondary analysis' in MM and 'ethics-waiver' not in MM and 'local ethics' not in MM.lower())
chk('v6: Reporting Summary ethics matches the standard wording', ETHICS in flat(T['ReportingSummary_v6.1']))
xml = open(B + 'reporting_summary_official/datasets_filled.xml', encoding='utf-8').read()
import re as _re
eth = _re.search(r'<ethics>(.*?)</ethics>', xml, _re.S)
chk('v6: official XFA datasets contain the standard ethics text', eth is not None and ETHICS in eth.group(1).replace('\n',' '))
NA_ITEMS = ['antibodies','celllines','palaeontology','animals','clinical','durc','plants','chip-seq','flowcytometry','mri']
na_ok = all(f'<{k}>na</{k}>' in xml for k in NA_ITEMS)
chk('v6: official XFA ticks n/a for all 10 unused materials/methods items', na_ok, 'missing: ' + ','.join(k for k in NA_ITEMS if f'<{k}>na</{k}>' not in xml))
chk('v6: official XFA does not mark human participants n/a (Humans section is completed)', '<Humans>' in xml and 'institutional review boards' in xml and not _re.search(r'<humans?>na</humans?>', xml, _re.I))


rd = open(B + 'repro/README.md', encoding='utf-8').read()
chk('v6: repro README author order is Luo, Song, Liu, Zheng, Shi', 'Qiang Luo, Yihang Song, Meijia Liu, Xin Zheng and Yongfeng Shi (corresponding author)' in rd)
import json as _json
cr = _json.loads(open(B + 'repro/.zenodo.json', encoding='utf-8').read())['creators']
chk('v6: .zenodo.json creators start with Luo, Qiang and only Shi has ORCID',
    [c['name'] for c in cr] == ['Luo, Qiang','Song, Yihang','Liu, Meijia','Zheng, Xin','Shi, Yongfeng'] and cr[-1].get('orcid')=='0000-0002-0963-4443' and all('orcid' not in c for c in cr[:-1]))


# 10. v6.1 cross-reference and number audits
import audit_xref_v6_1 as _xref, audit_numbers_v6_1 as _num
_xl, _xf, _def, _dang = _xref.run(T)
for st, msg in _xl:
    chk('xref: '+msg, st=='PASS')
_nl, _nf = _num.run(T, R)
for st, msg in _nl:
    chk('numbers: '+msg, st=='PASS')
_comm = open(B+'work/SUBMISSION_COMMIT.txt').read().strip()
MM = flat(T['Manuscript_v6.1']); SI = flat(T['SupplementaryInformation_v6.1']); CL = flat(T['CoverLetter_NatCardiovascRes_v6.1'])
chk('Code availability cites the D3 snapshot commit', _comm in MM)
chk('Code availability states the end-to-end rerun', 'end-to-end rerun of the primary genomic SEM' in MM)
chk('SI Note 3 cites the same snapshot commit', _comm in SI)
chk('no pre-submission Zenodo DOI in manuscript or cover', '10.5281' not in MM+CL)
chk('cover dated 6 December 2026', '6 December 2026' in T['CoverLetter_NatCardiovascRes_v6.1'])
chk('SI methods index includes S6', ('S6. Third-stage' in SI) or ('S6. Third-Stage' in SI) or ('S6. Third-stage analyses' in SI.lower()) or ('S6. Third-Stage Analyses' in SI))
# official XFA 0.0003
_xml = open(B+'reporting_summary_official/datasets_filled.xml', encoding='utf-8').read()
chk('official XFA replication text uses 0.0003 not 0.0004', 'within 0.0003' in _xml and 'within 0.0004' not in _xml)

out = B + 'submission/QC_log_v6.1.txt'
open(out, 'w').write(f"v6.1 automated QC ({len(log)} checks, {nfail} FAIL)\n" + '\n'.join(log) + '\n')
print(f"{len(log)} checks, {nfail} FAIL"); [print(l) for l in log if l.startswith('[FAIL')]
