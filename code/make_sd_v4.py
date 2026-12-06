import pandas as pd, os, sys
A='/workspace/afdep_mr/'; O=A+'manuscript_v5/SupplementaryData/'; os.makedirs(O,exist_ok=True)
readme={'SD1':'Supplementary Data 1. Harmonized instrument-level summary data for depression liability (MDD2025, iPSYCH-PGC; P<5e-8, r2<0.001/10 Mb) -> Yuan AF, UKB AF, Aragam CAD, HERMES HF (bx/sx exposure, by/sy outcome, aligned alleles), plus atrial-trait two-step instruments (sheets step1/step2). GWAS summary statistics only; no individual data.',
 'SD2':'Supplementary Data 2. LAVA local genetic correlation: all tested blocks for MDD2025 with Yuan AF, Aragam CAD, HERMES HF and UKB AF (wide), partial correlations, and the classification of FDR-significant MDD2025-AF blocks.',
 'SD3':'Supplementary Data 3. conjFDR shared loci (MDD2025 x Yuan AF, genomic control) with evidence tiers (column evidence_tier_v5: Tier 1 stronger = Bonferroni in independent UKB AF; Tier 2 exploratory = FDR or nominal in UKB AF only; Tier 3 not independently replicated = Bonferroni only in overlapping FinnGen depression, or no UKB AF support) and checks: one-sided replication P in UKB AF and FinnGen depression, Bonferroni (0.05/49) and BH-FDR across all 49 replication tests, distance and r2 to GWAS Catalog AF variants, AF status (v4 rule), pairwise r2 among lead variants.',
 'SD4':'Supplementary Data 4. Proteome-wide SMR/HEIDI: summary by panel and trait, AF pass table with AF-specificity, and UKB-PPP x Yuan AF results with deCODE replication.'}
def w(name, sheets):
    with pd.ExcelWriter(O+name+'.xlsx') as x:
        pd.DataFrame({'description':[readme[name.split('_')[0]]]}).to_excel(x,sheet_name='README',index=False)
        for k,v in sheets.items(): v.to_excel(x,sheet_name=k[:31],index=False); v.to_csv(O+f'{name}_{k}.csv',index=False)
which=sys.argv[1:] or ['2','3','4','1']
if '1' in which and os.path.exists(A+'manuscript_v5/analysis/res/SD1_harmonized_ivs.csv'):
    w('SD1_instruments',{'depression_to_AF_CAD_HF':pd.read_csv(A+'manuscript_v5/analysis/res/SD1_harmonized_ivs.csv'),'step1_atrial':pd.read_csv(A+'stage2/results/instruments_step1.csv.gz'),'step2_atrial':pd.read_csv(A+'stage2/results/instruments_step2.csv.gz')})
if '2' in which: w('SD2_LAVA_blocks',{'lava_mdd2025_wide':pd.read_csv(A+'v3/novel/res/lava/lava_mdd2025_wide.csv'),'partial_cor':pd.read_csv(A+'v3/novel/res/lava/lava_pcor.csv'),'AF_blocks_classified':pd.read_csv(A+'v3/novel/res/lava/D2_final_FDR45_classified.csv')})
if '3' in which: w('SD3_conjFDR_loci',{'loci_checks':pd.read_csv(A+'manuscript_v5/analysis/res/L1_loci_checks_v5_tiers.csv'),'lead_pairwise_r2':pd.read_csv(A+'manuscript_v5/analysis/res/L1_lead_pairwise_r2.csv')})
if '4' in which: w('SD4_SMR',{'summary':pd.read_csv(A+'v3/mech/smr/B1a_smr_summary.csv'),'AF_pass':pd.read_csv(A+'v3/mech/smr/B1a_AF_pass_table.csv'),'ukbppp_yuan_decode':pd.read_csv(A+'v3/mech/smr/B1a_ukbppp_yuan_with_decode.csv')})
print(sorted(os.listdir(O)))
