# R1b: lead-locus z agreement for conjFDR loci (Z1 = AF, Z2 = depression in D4; inputs were genomic-control corrected).
import pandas as pd, numpy as np, gzip
D=pd.read_csv('/workspace/afdep_mr/v3/novel/res/D4_gc_loci_novelty_annot.csv'); S=set(D.SNP)
def rd(t):
    it=pd.read_csv(f'/workspace/afdep_mr/data/std/{t}.tsv.gz',sep='\t',usecols=['SNP','EA','BETA','SE'],chunksize=2_000_000)
    return pd.concat([c[c.SNP.isin(S)] for c in it])
a=rd('yuan'); d=rd('mdd2025'); z=D[['SNP','A1','Z1','Z2']].merge(a.rename(columns={'EA':'EA_af','BETA':'b_af','SE':'s_af'}),on='SNP').merge(d.rename(columns={'EA':'EA_d','BETA':'b_d','SE':'s_d'}),on='SNP')
z['z_af']=z.b_af/z.s_af*np.where(z.EA_af==z.A1,1,-1); z['z_dep']=z.b_d/z.s_d*np.where(z.EA_d==z.A1,1,-1)
z['ratio_af']=z.z_af/z.Z1; z['ratio_dep']=z.z_dep/z.Z2
print(z[['SNP','Z1','z_af','ratio_af','Z2','z_dep','ratio_dep']].round(3).to_string())
out=pd.DataFrame([dict(item='conjFDR leads: z_input/z_GC ratio, AF (median; range)',value=z.ratio_af.median(),lo=z.ratio_af.min(),hi=z.ratio_af.max(),note=f'{len(z)} of {len(D)} leads; sign agreement {int((np.sign(z.z_af)==np.sign(z.Z1)).sum())}/{len(z)}'),
 dict(item='conjFDR leads: z_input/z_GC ratio, depression (median; range)',value=z.ratio_dep.median(),lo=z.ratio_dep.min(),hi=z.ratio_dep.max(),note=f'sign agreement {int((np.sign(z.z_dep)==np.sign(z.Z2)).sum())}/{len(z)}; constant ratio = sqrt(lambda_GC)')])
out.to_csv('/workspace/afdep_mr/manuscript_v4/analysis/res/R1b_conjfdr_z.csv',index=False); print(out)
