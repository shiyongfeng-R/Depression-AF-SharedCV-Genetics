# v4 L1: conjFDR shared loci - multiple-testing-corrected replication, LD among leads, distance/LD to known AF loci (GWAS Catalog, hg19 via 1000G EUR bim)
import pandas as pd, numpy as np, subprocess, os
R='/workspace/afdep_mr/'; O=R+'manuscript_v4/analysis/'
REF=R+'data/ref/eur_maf01'; PLINK=R+'gwas/tools_plink1.9/plink'
d=pd.read_csv(R+'v3/novel/res/D4_gc_loci_novelty_annot.csv')
bim=pd.read_csv(REF+'.bim',sep=r'\s+',header=None,usecols=[0,1,3],names=['CHR','SNP','POS'])
cat=pd.read_csv(R+'v3/novel/dl/catalog_dep_af_snps.tsv',sep='\t'); af=cat[cat.group=='AF'].merge(bim,on='SNP')
# replication tests: all non-missing UKB AF and FinnGen dep tests across the 38 loci
tests=[]
for i,r in d.iterrows():
    if pd.notna(r.rep_UKBAF_P): tests.append((i,'UKBAF',r.rep_UKBAF_P,bool(r.rep_UKBAF_samedir)))
    if pd.notna(r.rep_FGdep_P): tests.append((i,'FGdep',r.rep_FGdep_P,bool(r.rep_FGdep_samedir)))
T=pd.DataFrame(tests,columns=['i','set','p','same']); m=len(T); T['p1']=np.where(T.same,T.p/2,1-T.p/2)  # one-sided in discovery direction
T=T.sort_values('p1'); T['bh']=np.minimum.accumulate((T.p1*m/np.arange(1,m+1))[::-1])[::-1]; T=T.sort_index()
for s in ['UKBAF','FGdep']:
    x=T[T.set==s].set_index('i'); d[f'{s}_p1']=x.p1; d[f'{s}_bonf']=x.p1<0.05/m; d[f'{s}_fdr']=x.bh; d[f'{s}_fdr05']=x.bh<0.05
d['n_rep_tests']=m; d['bonf_threshold']=0.05/m
# distance to nearest catalog AF hit and LD with AF hits within 1 Mb
near=[];ld=[]
os.makedirs(O+'tmp',exist_ok=True)
for i,r in d.iterrows():
    a=af[af.CHR==r.CHR].copy(); a['dist']=(a.POS-r.POS).abs(); a=a.sort_values('dist')
    if len(a)==0: near.append((np.nan,None)); ld.append(np.nan); continue
    near.append((int(a.dist.iloc[0]),a.SNP.iloc[0]))
    w=a[a.dist<=1_000_000].SNP.unique().tolist()
    if r.SNP in set(bim.SNP) and w:
        f=O+f'tmp/ld{i}'; open(f+'.snps','w').write('\n'.join(set(w)|{r.SNP}))
        subprocess.run([PLINK,'--bfile',REF,'--extract',f+'.snps','--r2','--ld-snp',r.SNP,'--ld-window-kb','1000','--ld-window','99999','--ld-window-r2','0','--out',f],capture_output=True)
        try:
            L=pd.read_csv(f+'.ld',sep=r'\s+'); L=L[L.SNP_B!=r.SNP]; ld.append(L.R2.max() if len(L) else 0.0)
        except Exception: ld.append(np.nan)
    else: ld.append(np.nan if r.SNP not in set(bim.SNP) else 0.0)
d['nearest_AF_catalog_dist_bp']=[x[0] for x in near]; d['nearest_AF_catalog_snp']=[x[1] for x in near]; d['max_r2_AF_catalog_1Mb']=ld
d['AF_status_v4']=np.where(d.nearGWS_AF|(d.nearest_AF_catalog_dist_bp<=500_000)&(d.max_r2_AF_catalog_1Mb>=0.1),'known AF region',
    np.where((d.nearest_AF_catalog_dist_bp<=500_000)|(d.max_r2_AF_catalog_1Mb>=0.1),'not previously reported at genome-wide significance for AF (within 500 kb of a reported AF variant, low LD)','outside ±500 kb and low LD with reported AF variants'))
# LD among all lead SNPs
f=O+'tmp/leads'; open(f+'.snps','w').write('\n'.join(d.SNP))
subprocess.run([PLINK,'--bfile',REF,'--extract',f+'.snps','--r2','--ld-window-kb','10000','--ld-window','99999','--ld-window-r2','0.01','--out',f],capture_output=True)
try: LL=pd.read_csv(f+'.ld',sep=r'\s+'); LL.to_csv(O+'res/L1_lead_pairwise_r2.csv',index=False); print('lead pairs r2>=0.01:',len(LL), 'max r2', LL.R2.max() if len(LL) else 0)
except Exception as e: print('no LD pairs', e)
d.to_csv(O+'res/L1_loci_checks.csv',index=False)
print('tests',m,'bonf',0.05/m)
k=d.novelty_catalog=='new for AF'
print(d.loc[k,['SNP','nearest_gene','CHR','POS','rep_UKBAF_P','UKBAF_p1','UKBAF_bonf','UKBAF_fdr','rep_FGdep_P','FGdep_bonf','FGdep_fdr','nearGWS_AF','nearest_AF_catalog_dist_bp','max_r2_AF_catalog_1Mb','AF_status_v4']].to_string())
print('UKBAF bonf pass:',d.loc[d.UKBAF_bonf==True,['SNP','nearest_gene']].values.tolist()); print('UKBAF fdr pass:',d.loc[d.UKBAF_fdr05==True,['SNP','nearest_gene']].values.tolist())
print('FG bonf pass:',d.loc[d.FGdep_bonf==True,['SNP','nearest_gene']].values.tolist())
