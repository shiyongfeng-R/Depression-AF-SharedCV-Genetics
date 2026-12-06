# v5 C1b (exploratory): MAGMA gene analysis of the CVD-factor GWAS, then gene-property tissue (GTEx v8, 54 tissues) and
# cell-type (HPA single-cell, 154 types) enrichment; depression (Howard; existing genes.raw) and AF (Yuan) profiles for comparison.
import pandas as pd, numpy as np, subprocess, os
R = '/workspace/afdep_mr/'; M = R + 'tools/gsamixer_rootfs/usr/bin/magma'; C = R + 'manuscript_v5/analysis/c1/'; O = C + 'magma/'; os.makedirs(O, exist_ok=True)
G = pd.read_csv(C + 'xfer/cvd4_commonfactorGWAS.tsv.gz', sep='\t', usecols=['SNP', 'CHR', 'BP', 'MAF', 'est', 'se_c', 'Z_Estimate', 'Pval_Estimate', 'Q_pval', 'fail'])
pcol = [c for c in G.columns if c.lower().startswith('pval')][0]; secol = [c for c in G.columns if c.upper() == 'SE' or c.lower() == 'se_c' or c == 'se'][0]
G = G[(G.fail == 0) if 'fail' in G.columns else slice(None)]
q = G[(G.MAF >= 0.1) & (G.MAF <= 0.4)]; Neff = float(np.mean(1/((2*q.MAF*(1-q.MAF))*q[secol]**2)))
print('SNPs', len(G), 'pcol', pcol, 'se', secol, 'Neff', round(Neff))
G[['SNP', pcol]].rename(columns={pcol: 'P'}).assign(N=round(Neff)).to_csv(O + 'cvd4.pval', sep='\t', index=False)
procs = [subprocess.Popen([M, '--batch', str(b), '8', '--bfile', R + 'gwas/LDref_1000G_EUR_MAGMA/g1000_eur', '--pval', O + 'cvd4.pval', 'ncol=N', '--gene-annot', R + 'data/magma/annot.genes.annot', '--out', O + 'cvd4'], stdout=subprocess.DEVNULL) for b in range(1, 9)] if not os.path.exists(O + 'cvd4.genes.raw') else []  # MAGMA appends .batchK_8 itself
[p.wait() for p in procs]
if not os.path.exists(O + 'cvd4.genes.raw'): subprocess.run([M, '--merge', O + 'cvd4', '--out', O + 'cvd4'], check=True, stdout=subprocess.DEVNULL)
# GTEx v8 matrix is keyed by Ensembl ID; MAGMA gene results by symbol -> map via HPA (Gene, Gene name), drop ambiguous symbols
if not os.path.exists(C + 'gtex_v8_ts_avg_log2TPM_symbol.txt'):
    mp = pd.read_csv(R + 'v3/mech/dl/hpa/rna_single_cell_type.tsv', sep='\t', usecols=['Gene', 'Gene name']).drop_duplicates()
    gt = pd.read_csv(C + 'gtex_v8_ts_avg_log2TPM.txt', sep='\t'); gt['GENE'] = gt.GENE.str.split('.').str[0]
    gt = gt.merge(mp, left_on='GENE', right_on='Gene'); gt['GENE'] = gt['Gene name']; gt = gt.drop(columns=['Gene', 'Gene name'])
    gt = gt[~gt.GENE.duplicated(keep=False)]; gt.to_csv(C + 'gtex_v8_ts_avg_log2TPM_symbol.txt', sep='\t', index=False); print('GTEx genes mapped', len(gt), 'tissues', gt.shape[1] - 2)
res = []
for t, raw in [('cvd4', O + 'cvd4.genes.raw'), ('howard_depression', R + 'results/magma/howard.genes.raw'), ('yuan_AF', R + 'results/magma/yuan.genes.raw')]:
    for nm, cov in [('GTEx_tissue', C + 'gtex_v8_ts_avg_log2TPM_symbol.txt'), ('HPA_celltype', R + 'v3/mech/b2/magma/hpa_celltype_log2.txt')]:
        out = O + f'{t}_{nm}'
        subprocess.run([M, '--gene-results', raw, '--gene-covar', cov, '--model', 'condition-hide=Average', 'direction=greater', '--out', out], check=True, stdout=subprocess.DEVNULL)
        d = pd.read_csv(out + '.gsa.out', sep=r'\s+', comment='#'); d['trait'] = t; d['set'] = nm; d['P_bonf'] = np.minimum(d.P*len(d), 1); res.append(d)
D = pd.concat(res); D.to_csv(O + 'C1_magma_tissue_celltype.csv', index=False)
gl = pd.read_csv(O + 'cvd4.genes.out', sep=r'\s+'); print('genes', len(gl), 'Bonferroni genes', int((gl.P < 0.05/len(gl)).sum()))
for (t, nm), x in D.groupby(['trait', 'set']):
    x = x.sort_values('P').head(6); print(t, nm, '; '.join(f"{r.VARIABLE} P={r.P:.1e}{'*' if r.P_bonf < 0.05 else ''}" for r in x.itertuples()))
print('C1 MAGMA DONE')
