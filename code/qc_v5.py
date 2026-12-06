# v5 A4: automated cross-document QC (Manuscript, Extended Data, SI, STROBE-MR, Reporting Summary, Cover letter).
import re, subprocess, os, pandas as pd
B = '/workspace/afdep_mr/manuscript_v5/'; R = B + 'analysis/res/'
DOCS = ['Manuscript_v5', 'ExtendedData_v5', 'SupplementaryInformation_v5', 'STROBE-MR_v5', 'ReportingSummary_v5', 'CoverLetter_NatCardiovascRes_v5']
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
body = flat(T['Manuscript_v5']).split('References')[0]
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
M = re.sub(r'(?<=to) \d{1,2} (?=0\.)', ' ', flat(T['Manuscript_v5']))  # drop page numbers that pdftotext inserts mid-sentence
expect = {'rg factor 0.344 [0.310–0.378]': f"{p0.rg_DF:.3f} [{p0.rg_DF_lo:.3f}–{p0.rg_DF_hi:.3f}]", 'residual primary': f"{f3(p0.resid_rg)} [{f3(p0.resid_lo)} to {f3(p0.resid_hi)}]",
          'residual AF–HF': f"{f3(p1.resid_rg)} [{f3(p1.resid_lo)} to {f3(p1.resid_hi)}]", 'residual UKB AF': f"{f3(u0.resid_rg)} [{f3(u0.resid_lo)} to {f3(u0.resid_hi)}]",
          'variance explained primary 23% (19–27%)': f"{100*Bv.iloc[0].var_expl:.0f}% (95% CI {100*Bv.iloc[0].lo:.0f}–{100*Bv.iloc[0].hi:.0f}%)",
          'CVD4 CFI': f"CFI {F.loc['primary|a_cvd4'].CFI:.4f}", 'AF 5th indicator CFI': f"CFI {F.loc['primary|f_cvd5_AFindicator'].CFI:.3f}", 'primary CFI': f"CFI {p0.CFI:.3f}", 'AF–HF CFI': f"CFI {p1.CFI:.3f}",
          'IVW OR': 'OR) 1.19; 95% CI 1.12–1.27', '96 fits': '96 times', '72 fits': '72 remaining fits', 'coloc H3': 'PP.H3 0.95', 'Bonferroni threshold': '0.00102'}
for k, v in expect.items(): chk(f'Manuscript number: {k}', v in M, v)
abs_ = flat(T['Manuscript_v5']).split('Abstract')[1].split('Atrial fibrillation (AF) is the most common')[0]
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
chk('AI statement not in cover letter', 'AI tools' not in T['CoverLetter_NatCardiovascRes_v5'])
chk('HERMES banner sentence in cover letter', 'banner author' in flat(T['CoverLetter_NatCardiovascRes_v5']))
chk('Only one ORCID (Yongfeng Shi)', len(re.findall(r'\d{4}-\d{4}-\d{4}-\d{3}[\dX]', M)) == 1 and '0000-0002-0963-4443' in M)
chk('Cover letter one page', subprocess.run(['pdfinfo', B + 'CoverLetter_NatCardiovascRes_v5.pdf'], capture_output=True, text=True).stdout.count('Pages:           1') == 1)
# 7. C1 exploratory factor GWAS + MAGMA enrichment (numbers vs result file)
SI = flat(T['SupplementaryInformation_v5']); MM = flat(T['Manuscript_v5'])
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
chk('C1: no new Extended Data table (10 tables)', len(re.findall(r'Extended Data Table (\d+) \|', flat(T['ExtendedData_v5']))) >= 1 and max(int(n) for n in re.findall(r'Extended Data Table (\d+)', flat(T['ExtendedData_v5']))) == 10)
out = B + 'submission/QC_log_v5.txt'
open(out, 'w').write(f"v5 automated QC ({len(log)} checks, {nfail} FAIL)\n" + '\n'.join(log) + '\n')
print(f"{len(log)} checks, {nfail} FAIL"); [print(l) for l in log if l.startswith('[FAIL')]
