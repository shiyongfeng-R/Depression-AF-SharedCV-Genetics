# v5 E1: evidence tiers for conjFDR shared loci (MDD2025 x Yuan AF).
# Tier 1 (stronger): Bonferroni (0.05/49) in UKB AF, the only replication sample independent of the discovery data.
# Tier 2 (exploratory): BH-FDR<0.05 or nominal one-sided P<0.05 in UKB AF, no Bonferroni pass in either replication dataset.
# Tier 3 (not independently replicated): Bonferroni pass only in FinnGen depression (overlaps MDD2025, LDSC intercept 0.20),
#   or no nominal support in UKB AF / variant unavailable.
import pandas as pd
R = '/workspace/afdep_mr/manuscript_v5/analysis/res/'
L = pd.read_csv(R + 'L1_loci_checks.csv')
def tier(r):
    if r.UKBAF_bonf == True: return 'Tier 1: stronger (Bonferroni in independent UKB AF)'
    if r.FGdep_bonf == True: return 'Tier 3: not independently replicated (Bonferroni only in overlapping FinnGen depression)'
    if pd.notna(r.UKBAF_p1) and r.UKBAF_p1 < 0.05: return 'Tier 2: exploratory (FDR or nominal in UKB AF)'
    return 'Tier 3: not independently replicated (no nominal support in UKB AF or unavailable)'
L.insert(3, 'evidence_tier_v5', L.apply(tier, axis=1))
L.to_csv(R + 'L1_loci_checks_v5_tiers.csv', index=False)
print(L.evidence_tier_v5.str[:6].value_counts().to_dict())
print(L[['nearest_gene', 'evidence_tier_v5', 'AF_status_v4']].assign(t=lambda x: x.evidence_tier_v5.str[:6]).query("AF_status_v4.str.startswith('outside')", engine='python')[['nearest_gene', 't']].to_string())
