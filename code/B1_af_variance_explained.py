# v5 B1: proportion of AF genetic variance explained by the common CVD factor (standardized loading^2), delta-method 95% CI,
# for every Genomic SEM specification; and v5 residual depression-AF summary with Wald tests (no chi-square difference tests).
import pandas as pd, numpy as np
from scipy.stats import norm
R = '/workspace/afdep_mr/manuscript_v5/analysis/res/'
rows = []
def ve(lam, se):
    p = lam**2; s = 2*abs(lam)*se; return p, max(0, p-1.959964*s), min(1, p+1.959964*s), s
P2 = pd.read_csv(R+'G2_params.csv'); P2b = pd.read_csv(R+'G2b_params.csv'); F2 = pd.read_csv(R+'G2_fit.csv').set_index('model'); F2b = pd.read_csv(R+'G2b_fit.csv').set_index('model')
AF = {'primary': 'yuan', 'ukbaf': 'ukbaf', 'hf_fg': 'yuan', 'hf_shah': 'yuan', 'istroke': 'yuan'}
LAB = {'primary': 'Primary (Aragam CAD, MVP PAD, HERMES HF, any stroke; Yuan AF)', 'ukbaf': 'UKB AF', 'hf_fg': 'FinnGen HF', 'hf_shah': 'Shah HF', 'istroke': 'Ischaemic stroke'}
def get(P, m, lhs, op, rhs):
    r = P[(P.model == m) & (P.lhs == lhs) & (P.op == op) & (P.rhs == rhs)]
    return r.iloc[0] if len(r) else None
for cn, af in AF.items():
    for spec, P, F, m, lhs, op, rhs in [
        ('AF external (prespecified)', P2, F2, f'{cn}|b_free|mdd2025', af, '~', 'F'),
        ('AF external + AF–HF residual covariance (post hoc)', P2b, F2b, f'{cn}|afhf|b_free|mdd2025', af, '~', 'F'),
        ('AF as 5th indicator', P2, F2, f'{cn}|f_cvd5_AFindicator', 'F', '=~', af),
        ('AF as 5th indicator + AF–HF residual covariance', P2b, F2b, f'{cn}|f_cvd5_afhf', 'F', '=~', af)]:
        r = get(P, m, lhs, op, rhs)
        if r is None: continue
        p, lo, hi, s = ve(r.STD_Genotype, r.STD_Genotype_SE)
        rows.append(dict(set=LAB[cn], model=spec, loading=r.STD_Genotype, loading_se=r.STD_Genotype_SE, var_expl=p, lo=lo, hi=hi, CFI=F.loc[m, 'CFI'], SRMR=F.loc[m, 'SRMR'], key=m))
G1 = pd.read_csv(R+'G1_gsem_fit.csv')
T3 = {'T1_Yuan_Aragam_HERMES': 'Three-indicator: Yuan AF / Aragam CAD / HERMES HF', 'T4_UKBAF_Aragam_HERMES': 'Three-indicator: UKB AF / Aragam CAD / HERMES HF', 'T2_Yuan_Aragam_FGHF': 'Three-indicator: Yuan AF / Aragam CAD / FinnGen HF'}
for t, lab in T3.items():
    g = G1[(G1.triplet == t) & (G1.hf_resid == 'bound') & (G1.dep == 'mdd2025')].iloc[0]
    se = (g.lAF_hi - g.lAF_lo)/(2*1.959964); p, lo, hi, s = ve(g.lAF, se)
    rows.append(dict(set=lab, model='Three-indicator (auxiliary; just-identified measurement part)', loading=g.lAF, loading_se=se, var_expl=p, lo=lo, hi=hi, CFI=g.CFI, SRMR=g.SRMR, key=t))
B = pd.DataFrame(rows); B.to_csv(R+'B1_af_variance_explained.csv', index=False)
print(B[['set','model','loading','var_expl','lo','hi','CFI','SRMR']].round(3).to_string())
# residual depression-AF summary with Wald tests
out = []
for P, F, tag in [(P2, F2, ''), (P2b, F2b, 'afhf|')]:
    for m in F.index:
        if 'b_free' not in m: continue
        pp = P[P.model == m]; r = pp[(pp.lhs == 'D') & (pp.op == '~~') & (pp.rhs != 'D')].iloc[0]; fd = pp[(pp.lhs == 'F') & (pp.rhs == 'D')].iloc[0]
        k = r.STD_All/r.Unstand_Est; se = abs(r.Unstand_SE*k); z = r.Unstand_Est/r.Unstand_SE
        out.append(dict(model=m, spec='AF–HF residual covariance freed' if 'afhf' in m else 'prespecified', chisq=F.loc[m,'chisq'], df=F.loc[m,'df'], CFI=F.loc[m,'CFI'], SRMR=F.loc[m,'SRMR'],
            rg_DF=fd.STD_All, rg_DF_lo=fd.STD_All-1.959964*fd.STD_Genotype_SE, rg_DF_hi=fd.STD_All+1.959964*fd.STD_Genotype_SE,
            resid_rg=r.STD_All, resid_lo=r.STD_All-1.959964*se, resid_hi=r.STD_All+1.959964*se, wald_z=z, wald_p=2*norm.sf(abs(z))))
S = pd.DataFrame(out); S.to_csv(R+'G2_summary_v5.csv', index=False); print(S.round(3).to_string())
