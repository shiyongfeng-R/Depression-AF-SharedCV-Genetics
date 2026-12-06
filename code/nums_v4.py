# -*- coding: utf-8 -*-
# v4 numbers from manuscript_v4/analysis/res (Genomic SEM fit, overlap-aware mediation, loci checks, 5q31 coloc, re-run)
import pandas as pd, numpy as np, os
from nums_v3 import *
import nums_v3 as N3
A = '/workspace/afdep_mr/manuscript_v4/analysis/res/'
G1 = pd.read_csv(A + 'G1_gsem_fit.csv'); GP = pd.read_csv(A + 'G1_gsem_params.csv')
def g1(trip='T1_Yuan_Aragam_HERMES', hf='bound', dep='mdd2025'): return G1[(G1.triplet == trip) & (G1.hf_resid == hf) & (G1.dep == dep)].iloc[0]
S_HF = {'hf_henry': 0.0245, 'hf_fg': 0.0445}
def hfres(trip='T1_Yuan_Aragam_HERMES', hf='unconstrained', dep='mdd2025'):
    r = GP[(GP.triplet == trip) & (GP.hf_resid == hf) & (GP.dep == dep) & (GP.op == '~~') & (GP.lhs == GP.rhs) & (GP.lhs.isin(['hf_henry', 'hf_fg']))].iloc[0]
    s = S_HF[r.lhs]; return r.Unstand_Est / s, (r.Unstand_Est - 1.96 * r.Unstand_SE) / s, (r.Unstand_Est + 1.96 * r.Unstand_SE) / s
NONOV = G1[G1.dep != 'howard']
OV = pd.read_csv('/workspace/afdep_mr/v2/audit/ldsc/allpairs_overlap.txt', sep=r'\s+')
M1 = pd.read_csv(A + 'M1_mediation_corrMC.csv') if os.path.exists(A + 'M1_mediation_corrMC.csv') else None
def m1(med, cad, ou, q, dep='mdd2025'):
    return M1[(M1.dep == dep) & (M1.mediator == med) & (M1.cad == cad) & (M1.outcome == ou) & (M1.quantity == q)].iloc[0]
L1 = pd.read_csv(A + 'L1_loci_checks.csv') if os.path.exists(A + 'L1_loci_checks.csv') else None
C5 = pd.read_csv(A + 'C5_coloc_5q31.csv') if os.path.exists(A + 'C5_coloc_5q31.csv') else None
R1 = pd.read_csv(A + 'R1_repro_headline.csv') if os.path.exists(A + 'R1_repro_headline.csv') else None
