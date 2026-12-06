import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, pandas as pd, numpy as np, json
plt.rcParams['font.family']='Liberation Sans'; plt.rcParams['font.size']=6.5; plt.rcParams['pdf.fonttype']=42
S='/workspace/afdep_mr/stage2/results/'; N=json.load(open('numbers.json'))
mv=pd.read_csv(S+'mvmr_ext_raw_all.csv')
def mvrow(dep,smk,cov,out,method):
    r=mv[(mv.dep==dep)&(mv.smk==smk)&(mv['cov']==cov)&(mv.outcome==out)&(mv.exposure==dep)&(mv.method==method)].iloc[0]; return r
outs=[('yuan','AF (Yuan, non-UKB)'),('ukbaf','AF (UK Biobank)'),('cad_nikpay','CAD (CARDIoGRAMplusC4D)'),('cad_fg','CAD (FinnGen)'),('hf_fg','HF (FinnGen)')]
deps=[('mdd2025','MDD2025'),('ipsych_exclukb','iPSYCH–PGC')]
def uni(dep,out):
    if out=='ukbaf':
        k = 'mr_H1 replication (no overlap)_mdd2025_ukbaf_IVW (MRE)' if dep=='mdd2025' else 'ph_own IVs P<5e-08_ipsych_exclukb_ukbaf_IVW (MRE)'
    else: k=f'uni_{dep}_{out}'
    r=N[k]; return r['OR'],r['lci'],r['uci'],r['p']
rows=[]
for dk,dl in deps:
    for ok,ol in outs:
        o,l,u,p=uni(dk,ok); rows.append((dl,ol,'Univariable',o,l,u,p,None))
        for smk,lab in [('smkinit','MVMR + SmkInit'),('lsi','MVMR + LSI')]:
            r=mvrow(dk,smk,'base',ok,'MVMR-IVW (MRE)'); rows.append((dl,ol,lab,np.exp(r.b),np.exp(r.b-1.96*r.se),np.exp(r.b+1.96*r.se),r.p,r.condF))
df=pd.DataFrame(rows,columns=['dep','out','model','OR','lci','uci','p','condF']); df.to_csv('fig2A_data.csv',index=False)
col={'Univariable':'#1f4e79','MVMR + SmkInit':'#c55a11','MVMR + LSI':'#7f6000'}
mk={'Univariable':'o','MVMR + SmkInit':'s','MVMR + LSI':'D'}
fig=plt.figure(figsize=(6.6,7.6))
axA=fig.add_axes([0.30,0.43,0.40,0.53]); 
y=0; yt=[]; ylab=[]
for dl in ['MDD2025','iPSYCH–PGC']:
    axA.text(-0.62, y-0.35, dl, fontweight='bold', fontsize=7, transform=axA.get_yaxis_transform(), ha='left')
    y-=1.0
    for _,ol in outs:
        sub=df[(df.dep==dl)&(df.out==ol)]
        for j,(_,r) in enumerate(sub.iterrows()):
            yy=y-j*0.28
            axA.errorbar(r.OR,yy,xerr=[[r.OR-r.lci],[r.uci-r.OR]],fmt=mk[r.model],color=col[r.model],ms=3.6,lw=0.9,capsize=1.5)
            axA.text(1.62,yy,f"{r.OR:.2f} ({r.lci:.2f}–{r.uci:.2f})",fontsize=6.3,va='center')
            pv=r.p; ps=f"{pv:.1e}".replace('e-0','×10$^{-').replace('e-','×10$^{-')+'}$' if pv<0.001 else f"{pv:.3f}" if pv<0.01 else f"{pv:.2f}"
            axA.text(1.93,yy,ps,fontsize=6.3,va='center')
        yt.append(y-0.28); ylab.append(ol); y-=1.15
axA.axvline(1,color='grey',lw=0.7,ls='--'); axA.set_xlim(0.80,1.55); axA.set_yticks(yt); axA.set_yticklabels(ylab,fontsize=7)
axA.set_ylim(y+0.4,1.0); axA.set_xlabel('OR per unit log-odds of genetic liability to depression')
axA.spines[['top','right']].set_visible(False)
axA.text(1.62,0.9,'OR (95% CI)',fontsize=6.8,fontweight='bold'); axA.text(1.93,0.9,'P',fontsize=6.8,fontweight='bold')
for m in col: axA.plot([],[],mk[m],color=col[m],label=m,ms=4)
axA.legend(loc='lower left',bbox_to_anchor=(-0.45,-0.15),ncol=3,frameon=False,fontsize=7)
axA.text(-0.72,1.03,'a',transform=axA.transAxes,fontsize=8,fontweight='bold')
# Panel B
covs=[('base','SmkInit'),('a_bmi','SmkInit + BMI'),('b_dpw','SmkInit + alcohol'),('c_bmi_dpw_sbp','SmkInit + BMI +\nalcohol + SBP')]
meths=[('MVMR-IVW (MRE)','IVW'),('MVMR-median','Median'),('MVMR-LASSO','LASSO')]
cm={'IVW':'#1f4e79','Median':'#548235','LASSO':'#7030a0'}; mm={'IVW':'o','Median':'^','LASSO':'v'}
rowsB=[]
for i,(dk,dl) in enumerate(deps):
    ax=fig.add_axes([0.09+i*0.47,0.06,0.38,0.27])
    yy=0; yt=[]; yl=[]
    for ck,cl in covs:
        cf=mvrow(dk,'smkinit',ck,'yuan','MVMR-IVW (MRE)').condF
        for j,(mk_,ml) in enumerate(meths):
            r=mvrow(dk,'smkinit',ck,'yuan',mk_); o=np.exp(r.b); l=np.exp(r.b-1.96*r.se); u=np.exp(r.b+1.96*r.se)
            rowsB.append((dl,cl.replace('\n',' '),ml,o,l,u,r.p,cf))
            ax.errorbar(o,yy-j*0.25,xerr=[[o-l],[u-o]],fmt=mm[ml],color=cm[ml],ms=3.6,lw=0.9,capsize=1.5)
        yt.append(yy-0.25); yl.append(f"{cl}\n(cond. F {cf:.1f})"); yy-=1.1
    ax.axvline(1,color='grey',lw=0.7,ls='--'); ax.set_yticks(yt); ax.set_yticklabels(yl,fontsize=6.4); ax.set_xlim(0.85,1.45)
    ax.set_title(f'{dl} → AF (Yuan): direct effect',fontsize=7); ax.set_xlabel('OR (95% CI)'); ax.spines[['top','right']].set_visible(False)
    if i==0:
        ax.text(-0.42,1.10,'b',transform=ax.transAxes,fontsize=8,fontweight='bold')
        for ml in cm: ax.plot([],[],mm[ml],color=cm[ml],label='MVMR-'+ml,ms=4)
        ax.legend(loc='upper left',bbox_to_anchor=(0.55,-0.16),ncol=3,frameon=False,fontsize=7)
pd.DataFrame(rowsB,columns=['dep','covariates','method','OR','lci','uci','p','condF_dep']).to_csv('fig2B_data.csv',index=False)
fig.savefig('../figures_nature/Figure2_MR_MVMR_forest.png',dpi=300,bbox_inches='tight')
fig.savefig('../figures_nature/Figure2_MR_MVMR_forest.pdf',bbox_inches='tight'); fig.savefig('../figures_nature/Figure2_MR_MVMR_forest.tiff',dpi=600,bbox_inches='tight',pil_kwargs={'compression':'tiff_lzw'})
