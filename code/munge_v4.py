# Munge new public GWAS to LDSC .sumstats.gz exactly as before: HapMap3 SNPs, allele-matched to w_hm3 A1/A2, Z oriented to A1, N = effective 4/(1/ncase+1/nctrl).
import pandas as pd, numpy as np, sys
LD = sys.argv[1]; OUT = '/workspace/afdep_mr/v4dl/munged/'
import os; os.makedirs(OUT, exist_ok=True)
hm3 = pd.read_csv(LD + '/w_hm3.snplist', sep=r'\s+')
bim = pd.read_csv('/workspace/afdep_mr/data/ref/eur_maf01.bim', sep='\t', header=None, usecols=[0, 1, 3], names=['chr', 'SNP', 'pos'])
bim = bim[bim.SNP.isin(hm3.SNP)]
def fin(d, name, ncase, nctrl):
    d = d.merge(hm3, on='SNP'); d = d[((d.EA == d.A1) & (d.OA == d.A2)) | ((d.EA == d.A2) & (d.OA == d.A1))]
    d = d[np.isfinite(d.Z)]; d['Z'] = np.where(d.EA == d.A1, d.Z, -d.Z); d['N'] = 4 / (1 / ncase + 1 / nctrl)
    d = d.drop_duplicates('SNP'); d[['SNP', 'A1', 'A2', 'Z', 'N']].to_csv(OUT + name + '.sumstats.gz', sep='\t', index=False); print(name, len(d), flush=True)
def bypos(f):
    it = pd.read_csv(f, sep='\t', usecols=['chromosome', 'base_pair_location', 'effect_allele', 'other_allele', 'beta', 'standard_error'], chunksize=2_000_000, dtype={'chromosome': str})
    out = []
    for c in it:
        c['chr'] = pd.to_numeric(c.chromosome, errors='coerce'); c = c.merge(bim, left_on=['chr', 'base_pair_location'], right_on=['chr', 'pos'])
        out.append(pd.DataFrame({'SNP': c.SNP, 'EA': c.effect_allele.str.upper(), 'OA': c.other_allele.str.upper(), 'Z': c.beta / c.standard_error}))
    return pd.concat(out)
which = sys.argv[2:]
if 'stroke' in which: fin(bypos('/workspace/afdep_mr/v4dl/stroke_Mishra2022_GCST90104539.tsv.gz'), 'stroke_gs', 73652, 1234808)
if 'istroke' in which: fin(bypos('/workspace/afdep_mr/v4dl/ischemicstroke_Mishra2022_GCST90104540.tsv.gz'), 'istroke_gs', 62100, 1234808)
if 'pad' in which:
    it = pd.read_csv('/workspace/afdep_mr/v4dl/pvd_MVP_Verma2024_GCST90475996.tsv.gz', sep='\t', usecols=['rsid', 'effect_allele', 'other_allele', 'odds_ratio', 'ci_upper', 'ci_lower'], chunksize=2_000_000, na_values=['#NA', 'NA'])
    out = []
    for c in it:
        c = c[c.rsid.isin(hm3.SNP)]; b = np.log(c.odds_ratio); se = (np.log(c.ci_upper) - np.log(c.ci_lower)) / (2 * 1.959964)
        out.append(pd.DataFrame({'SNP': c.rsid, 'EA': c.effect_allele.str.upper(), 'OA': c.other_allele.str.upper(), 'Z': b / se}))
    fin(pd.concat(out), 'pad_mvp', 42552, 383626)
if 'hfshah' in which:
    d = pd.read_csv('/workspace/afdep_mr/v4dl/hf_Shah2020_GCST009541.gz', sep=r'\s+')
    d = d.rename(columns={'SNP': 'SNP', 'A1': 'EA', 'A2': 'OA'}); d['Z'] = d.b / d.se; fin(d[['SNP', 'EA', 'OA', 'Z']].assign(EA=lambda x: x.EA.str.upper(), OA=lambda x: x.OA.str.upper()), 'hf_shah', 47309, 930014)
