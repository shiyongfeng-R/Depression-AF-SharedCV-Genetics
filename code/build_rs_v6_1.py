# Nature Portfolio Reporting Summary — answers aligned with the official fillable form
# (https://www.nature.com/documents/nr-reporting-summary.pdf). Corresponding author should
# check the filled official PDF in Adobe Reader.
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
import sys
sys.path.insert(0, '/workspace/afdep_mr/manuscript_v6_1/work')
import ms_text_v6_1 as T
d = Document(); st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(10); st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
def H(t, l=1): d.add_heading(t, l)
def Q(q, a): p = d.add_paragraph(); r = p.add_run(q + ' '); r.bold = True; p.add_run(a)
d.add_heading('Reporting Summary — completed content for the official Nature Portfolio form (author confirmation required)', 0)
d.add_paragraph(T.TITLE)
d.add_paragraph('Corresponding author: Yongfeng Shi. Last updated by authors: 2026-12-07. The official fillable PDF has been filled from this content (reporting_summary_official/); please open it in Adobe Reader, check every field, and confirm the items marked as needing author judgement.')
H('Statistics')
for q, a in [
 ('Exact sample size (n) for each group:', 'Confirmed — GWAS sample sizes (cases/controls or N) for every dataset are given in Extended Data Table 1 and Supplementary Table 2.'),
 ('Statement on repeated measurements:', 'n/a — this study used summary-level genetic data only; no repeated measurements of participants were taken by the authors.'),
 ('Statistical tests, one- or two-sided:', 'Confirmed — two-sided unless stated; replication tests of conjFDR loci are one-sided in the discovery direction (Methods).'),
 ('Covariates tested:', 'Confirmed — MVMR covariates (smoking, BMI, SBP, hypertension, CAD) described in Methods.'),
 ('Assumptions and corrections (multiple comparisons):', 'Confirmed — FDR within test families; Bonferroni and BH across all locus replication tests.'),
 ('Full description of statistical parameters:', 'Confirmed — point estimates with 95% confidence intervals throughout (CI-only reporting; equivalence margins are not used).'),
 ('Test statistic, df and P values:', 'Confirmed — e.g., Genomic SEM χ² with df, CFI and SRMR, and Wald 95% CIs and P values for residual genetic correlations (Extended Data Tables 2–5); χ² differences between DWLS models are not used as tests.'),
 ('Bayesian analysis:', 'Confirmed — coloc-ABF and coloc-SuSiE with default priors (p1=p2=1e-4, p12=1e-5); posterior probabilities reported (Extended Data Table 6).'),
 ('Hierarchical designs:', 'n/a — no hierarchical or nested experimental design.'),
 ('Effect sizes:', 'Confirmed — ORs, betas, rg, mediated proportions with 95% CIs.')]: Q(q, a)
H('Software and code')
Q('Data collection:', 'No data were collected; public GWAS summary statistics were downloaded from the sources listed in Extended Data Table 1.')
Q('Data analysis:', 'R 4.5.0 (TwoSampleMR 0.7.14, MendelianRandomization 0.10.0, MRPRESSO 1.0, mr.raps 0.4.3, MRlap 0.0.3.3, MVMR 0.4.9, MVMRcML, GenomicSEM 0.0.5, LAVA 0.1.5, coloc 5.2.3, susieR 0.14.2, cause, lhcMR, data.table 1.17.0), Python 3 (pandas, numpy, statsmodels), PLINK 1.9, SMR 1.03, MAGMA 1.10. The exploratory common-factor GWAS used GenomicSEM GitHub build da95d43, because the 0.0.5 release does not run commonFactorGWAS. Session information: repro/R1_sessionInfo.txt. Code: https://github.com/shiyongfeng-R/Depression-AF-SharedCV-Genetics (MIT License; submission version = commit 7c6796fda920ad99028ed037fc16303a49661b2e); will be archived at Zenodo upon acceptance.')
H('Data')
Q('Data availability statement:', 'See manuscript Data availability: all GWAS summary statistics are publicly available (accessions in Extended Data Table 1 and Supplementary Table 2); no individual-level data were used; Supplementary Data 1–4 and figure source data are provided.')
H('Research involving human participants, their data, or biological material')
for q, a in [
 ('Reporting on sex and gender:', 'Summary statistics from sex-combined GWASs were used; sex-stratified analyses were not performed. (Corresponding author: please confirm this wording.)'),
 ('Reporting on race, ethnicity, or other socially relevant groupings:', 'Analyses used GWASs of predominantly European genetic ancestry as defined by the original studies; findings may not generalize to other ancestries.'),
 ('Population characteristics:', 'As described in the original GWAS publications (Extended Data Table 1).'),
 ('Recruitment:', 'No participants were recruited for this study; all analyses used publicly available GWAS summary statistics.'),
 ('Ethics oversight:', 'This study used only publicly available, de-identified GWAS summary statistics. All contributing studies obtained ethical approval from their respective institutional review boards and informed consent from participants; no additional ethical approval was required for this secondary analysis.')]: Q(q, a)
H('Field-specific reporting: Life sciences')
for q, a in [
 ('Sample size:', 'Determined by the available GWAS consortia; no sample-size calculation was performed. Power and minimum detectable effects are reported in Supplementary Table 5.'),
 ('Data exclusions:', 'Depression GWASs excluding UK Biobank and 23andMe were used as primary exposures to avoid overlap with outcome data; variant-level QC as described in the Supplementary Methods.'),
 ('Replication:', 'Associations were examined in a second AF dataset (UK Biobank AF) and secondary depression, HF and stroke datasets; these are robustness checks drawn from overlapping consortia, not independent replication (FinnGen depression overlaps the discovery depression GWAS). The primary four-indicator genomic SEM was reproduced end to end (MD5 check, munging, LDSC, SEM) by the same team; UKB AF models matched exactly and Yuan AF models within 0.0003 (rg) because of duplicate records in the original Yuan AF file (Supplementary Note 3). Other headline estimates were re-run from harmonized or standardized inputs or stored LDSC matrices (repro/README); internal re-run, not independent replication.'),
 ('Randomization:', 'This study analysed publicly available GWAS summary statistics only; no participants were assigned to experimental groups, so randomization of group allocation was not used. Mendelian randomization relies on the random segregation of alleles at conception.'),
 ('Blinding:', 'This study analysed publicly available GWAS summary statistics only; no outcome assessment of participants was performed by the authors, so blinding was not used.')]: Q(q, a)
H('Reporting for specific materials, systems and methods')
d.add_paragraph('Antibodies, eukaryotic cell lines, palaeontology and archaeology, animals and other organisms, clinical data, dual use research of concern, plants, ChIP-seq, flow cytometry, and MRI-based neuroimaging: n/a (not involved in the study). Tick n/a for each item on the official form. Downstream sections for those methods were left blank.')
d.save('/workspace/afdep_mr/manuscript_v6_1/ReportingSummary_v6.1.docx'); print('ok')
