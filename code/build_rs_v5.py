# Nature Portfolio Reporting Summary — DRAFT answers (official form: https://www.nature.com/documents/nr-reporting-summary-flat.pdf). Items for the authors marked [AUTHOR].
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
d = Document(); st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(10); st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
def H(t, l=1): d.add_heading(t, l)
def Q(q, a): p = d.add_paragraph(); r = p.add_run(q + ' '); r.bold = True; p.add_run(a)
d.add_heading('Reporting Summary — completed content for the official Nature Portfolio form (author confirmation required)', 0)
d.add_paragraph('Corresponding author: Yongfeng Shi. Last updated by authors: [AUTHOR: date]. This content must be transferred into the official PDF form (https://www.nature.com/documents/nr-reporting-summary-flat.pdf) and checked by the corresponding author. Items marked [AUTHOR] require author input.')
H('Statistics')
for q, a in [('Exact sample size (n) for each group:', 'Confirmed — GWAS sample sizes (cases/controls or N) for every dataset are given in Extended Data Table 1 and Supplementary Table 2.'),
 ('Statement on repeated measurements:', 'Not applicable (summary-level genetic data).'),
 ('Statistical tests, one- or two-sided:', 'Confirmed — two-sided unless stated; replication tests of conjFDR loci are one-sided in the discovery direction (Methods).'),
 ('Covariates tested:', 'Confirmed — MVMR covariates (smoking, BMI, SBP, hypertension, CAD) described in Methods.'),
 ('Assumptions and corrections (multiple comparisons):', 'Confirmed — FDR within test families; Bonferroni and BH across all locus replication tests.'),
 ('Full description of statistical parameters:', 'Confirmed — point estimates with 95% confidence intervals throughout.'),
 ('Test statistic, df and P values:', 'Confirmed — e.g., Genomic SEM χ² with df, CFI and SRMR, and Wald 95% CIs and P values for residual genetic correlations (Extended Data Tables 2–5); χ² differences between DWLS models are not used as tests.'),
 ('Bayesian analysis:', 'coloc-ABF and coloc-SuSiE with default priors (p1=p2=1e-4, p12=1e-5); posterior probabilities reported (Extended Data Table 6).'),
 ('Hierarchical designs:', 'Not applicable.'), ('Effect sizes:', 'Confirmed — ORs, betas, rg, mediated proportions with 95% CIs.')]: Q(q, a)
H('Software and code')
Q('Data collection:', 'No data were collected; public GWAS summary statistics were downloaded from the sources listed in Extended Data Table 1.')
Q('Data analysis:', 'R 4.5.0 (TwoSampleMR 0.7.14, MendelianRandomization 0.10.0, MRPRESSO 1.0, mr.raps 0.4.3, MRlap 0.0.3.3, MVMR 0.4.9, MVMRcML, GenomicSEM 0.0.5, LAVA 0.1.5, coloc 5.2.3, susieR 0.14.2, cause, lhcMR, data.table 1.17.0), Python 3 (pandas, numpy, statsmodels), PLINK 1.9, SMR 1.03, MAGMA 1.10. Full session information: repro/R1_sessionInfo.txt. Code: https://github.com/shiyongfeng-R/Depression-AF-SharedCV-Genetics (will be archived at Zenodo upon acceptance).')
H('Data')
Q('Data availability statement:', 'See manuscript Data availability: all GWAS summary statistics are publicly available (accessions in Extended Data Table 1 and Supplementary Table 2); no individual-level data were used; Supplementary Data 1–4 and figure source data are provided.')
H('Research involving human participants, their data, or biological material')
for q, a in [('Reporting on sex and gender:', 'Summary statistics from sex-combined GWASs were used; sex-stratified analyses were not performed. [AUTHOR: confirm wording]'),
 ('Reporting on race, ethnicity, or other socially relevant groupings:', 'Analyses used GWASs of predominantly European genetic ancestry as defined by the original studies; findings may not generalize to other ancestries.'),
 ('Population characteristics:', 'As described in the original GWAS publications (Extended Data Table 1).'),
 ('Recruitment:', 'Not applicable — no participants were recruited for this study.'),
 ('Ethics oversight:', 'Original studies obtained ethical approval and informed consent; no additional approval was required for this secondary analysis of de-identified summary data. [AUTHOR: confirm whether a local IRB waiver statement is needed]')]: Q(q, a)
H('Field-specific reporting: Life sciences')
for q, a in [('Sample size:', 'Determined by the available GWAS consortia; no sample-size calculation was performed. Power and minimum detectable effects are reported in Supplementary Table 5.'),
 ('Data exclusions:', 'Depression GWASs excluding UK Biobank and 23andMe were used as primary exposures to avoid overlap with outcome data; variant-level QC as described in Supplementary Methods.'),
 ('Replication:', 'Associations were examined in a second AF dataset (UK Biobank AF) and secondary depression datasets; FinnGen depression overlaps the discovery depression GWAS and is not independent. Headline estimates were re-run end-to-end in a clean session by the same team (internal re-run, not independent replication); results matched (repro/README).'),
 ('Randomization:', 'Not applicable (observational summary-level genetic analysis; Mendelian randomization relies on random allocation of alleles at conception).'),
 ('Blinding:', 'Not applicable.')]: Q(q, a)
H('Reporting for specific materials, systems and methods')
d.add_paragraph('Antibodies, eukaryotic cell lines, palaeontology/archaeology, animals and other organisms, clinical data, dual-use research of concern, plants, ChIP-seq, flow cytometry, MRI-based neuroimaging: n/a (not involved in the study). Clinical data: n/a (no clinical trial). [AUTHOR: tick "n/a" for each in the official form]')
d.save('/workspace/afdep_mr/manuscript_v5/ReportingSummary_v5.docx'); print('ok')
