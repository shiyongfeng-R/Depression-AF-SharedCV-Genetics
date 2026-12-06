# v4 M2: re-draw the v3 product/difference-method mediation CIs from a multivariate normal whose correlation matrix comes from M1
# (SNP-level parametric bootstrap; 'ind' = shared instruments only, 'cor' = shared instruments + overlap-induced error correlation from LDSC intercepts).
import pandas as pd, numpy as np
A='/workspace/afdep_mr/'; O=A+'manuscript_v4/analysis/res/'
C=pd.read_csv(A+'v2/audit/C_htn_cad_mediation.csv'); R=pd.read_csv(O+'M1_corr_matrices.csv')
cc=['total','a_1','a_2','b_1','b_2','direct']; rng=np.random.default_rng(20261206); B=200000; out=[]
q=lambda x: np.quantile(x,[.025,.975])
for dep in ['mdd2025']:
  for ou in ['yuan','ukbaf']:
    for cad in ['cad_aragam','cad_fg']:
      c1=C[(C.block=='C1')&(C.dep==dep)&(C.outcome==ou)&(C.cad==cad)].iloc[0]; c2=C[(C.block=='C2')&(C.dep==dep)&(C.outcome==ou)&(C.cad==cad)].iloc[0]
      c3=C[(C.block=='C3')&(C.dep==dep)&(C.outcome==ou)&(C.cad==cad)].iloc[0]
      mu=np.array([c2.total_b,c3.a1_dep_htn,c1.a_depcad_b,c2.htn_b,c2.cad_b,c2.direct_b]); se=np.array([c2.total_se,c3.a1_se,c1.a_depcad_se,c2.htn_se,c2.cad_se,c2.direct_se])
      for sc in ['v3 independent','ind','cor']:
        if sc=='v3 independent': Rm=np.eye(6)
        else:
          r=R[(R.dep==dep)&(R.mediator=='htn_fg')&(R.cad==cad)&(R.outcome==ou)&(R.scenario==sc)]
          if len(r)==0: continue
          Rm=r.set_index('var').loc[cc,cc].values
        X=rng.multivariate_normal(mu,np.outer(se,se)*Rm,size=B,method='eigh')
        t,aH,aC,bH,bC,dr=X.T
        for nm,v,pt in [('prop_htn',aH*bH/t,mu[1]*mu[3]/mu[0]),('prop_cad',aC*bC/t,mu[2]*mu[4]/mu[0]),('joint',(aH*bH+aC*bC)/t,(mu[1]*mu[3]+mu[2]*mu[4])/mu[0]),('diff',1-dr/t,1-mu[5]/mu[0])]:
          lo,hi=q(v); out.append(dict(dep=dep,outcome=ou,cad=cad,scenario=sc,quantity=nm,est=pt,lo=lo,hi=hi,width=hi-lo))
D=pd.DataFrame(out); D.to_csv(O+'M2_mediation_mvn.csv',index=False)
W=D.pivot_table(index=['outcome','cad','quantity'],columns='scenario',values='width'); print(D.round(3).to_string()); print((W.div(W['v3 independent'],axis=0)).round(2))
