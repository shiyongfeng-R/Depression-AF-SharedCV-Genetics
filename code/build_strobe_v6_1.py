# -*- coding: utf-8 -*-
# STROBE-MR v5: section-based locations (Nature format; no page numbers), labels mapped to v4 items.
import sys, json, re
sys.path.insert(0, '/workspace/afdep_mr/manuscript_v6_1/work')
from docx_common import *
OUT = '/workspace/afdep_mr/manuscript_v6_1/'
def pg(*a): return '@@'
I = [
('1', 'Title and abstract', 'Indicate Mendelian randomization (MR) as the study design in the title and/or the abstract.', lambda: f"Title, {pg('A Multilayer Genetic Study')}; Abstract, {pg('We combined bidirectional Mendelian')}"),
('2', 'Background', 'Explain the scientific background and rationale; describe the exposure, the plausibility of a causal relationship, and why MR is helpful.', lambda: f"Introduction, {pg('most common sustained arrhythmia', 'uses genetic variants as instruments', 'This similarity raises a structural question')}"),
('3', 'Objectives', 'State specific objectives, including prespecified causal hypotheses; state that MR intends to estimate causal effects under specific assumptions.', lambda: f"Introduction, {pg('Here we partition AF liability')}; Supplemental Methods S1"),
('4a', 'Study design and data sources: setting', 'Present the study design early; describe the underlying populations, settings, and dates for each data source.', lambda: f"Methods, {pg('The design is shown in Figure 1', 'Data sources are listed in Table 1')}; Table 1; Figure 1; Table S2"),
('4b', 'Participants', 'Give eligibility criteria and sources of participants; report sample sizes and any power calculation.', lambda: f"Methods, {pg('The primary AF outcome was the European')}; Table 1; Table S2; power: Table S5"),
('4c', 'Genetic variants', 'Describe measurement, quality control, and selection of genetic variants.', lambda: f"Methods, {pg('Instruments were independent variants')}; Supplemental Methods S3"),
('4d', 'Variables', 'For each exposure, outcome, and other variables, describe methods of assessment and diagnostic criteria.', lambda: f"Methods, {pg('Data sources are listed in Table 1')}; Supplemental Methods S2; Table S2"),
('4e', 'Ethics', 'Provide details of ethics committee approval and participant informed consent, if relevant.', lambda: f"Methods, {pg('Each contributing study obtained ethical approval')}"),
('5', 'Assumptions', 'State the 3 core instrumental variable assumptions (relevance, independence, exclusion restriction) and assumptions for additional analyses.', lambda: f"Methods, {pg('Instruments were independent variants')}; Supplemental Methods S3; mediation assumptions, Limitations, {pg('no exposure–mediator interaction')}"),
('6a', 'Statistical methods: variables', 'Describe how quantitative variables were handled (scale, units, model).', lambda: f"Methods, {pg('Estimates are odds ratios (ORs) per unit increase')}"),
('6b', 'Genetic variants in analysis', 'Describe how genetic variants were handled and, if applicable, how weights were selected.', lambda: f"Methods, {pg('Instruments were independent variants')}; Supplemental Methods S3 and S6"),
('6c', 'MR estimator', 'Describe the MR estimator and related statistics; detail covariates.', lambda: f"Methods, {pg('The primary estimator was multiplicative', 'Depression, hypertension, and CAD were entered jointly')}"),
('6d', 'Missing data', 'Explain how missing data were addressed.', lambda: "Supplemental Methods S3 and Table S1.1 (no LD proxies; variants missing from the outcome dropped)"),
('6e', 'Multiple testing', 'If applicable, indicate how multiple testing was addressed.', lambda: f"Methods, {pg('FDR was applied within test families')}"),
('7', 'Assessment of assumptions', 'Describe methods or prior knowledge used to assess the assumptions or justify their validity.', lambda: f"Methods, {pg('Steiger filtering for direction', 'Direction and correlated pleiotropy were examined')}"),
('8', 'Sensitivity and additional analyses', 'Describe sensitivity and additional analyses (different estimators, replication, bias analyses).', lambda: f"Methods, {pg('as sensitivity analyses we fixed it', 'Local genetic correlations between MDD2025')}; Supplemental Methods S6"),
('9a', 'Software', 'Name statistical software and packages, including versions and settings.', lambda: f"Methods, {pg('Analyses were conducted in R 4.5.0')}; Supplemental Methods S4"),
('9b', 'Preregistration', 'State whether the study protocol was preregistered, and when and where.', lambda: f"Not registered; first-stage plan and later additions in Supplemental Methods S1 (Methods, {pg('The first-stage analysis plan')})"),
('10a', 'Descriptive data: individuals', 'Report numbers of individuals at each stage; consider a flow diagram.', lambda: "Table 1; Table S2; Figure 1"),
('10b', 'Descriptive data: summary statistics', 'Report summary statistics for exposures, outcomes, and other variables.', lambda: "Not applicable (summary-level data); sample sizes in Table 1 and Table S2"),
('10c', 'Heterogeneity across studies', 'If data sources include meta-analyses, provide assessments of heterogeneity across studies.', lambda: "Reported in the original GWAS publications (Table S2)"),
('10d', 'Two-sample MR: similarity and overlap', 'Justify similarity of variant-exposure associations between samples; report overlap between exposure and outcome samples.', lambda: f"Methods, {pg('the only combination without participant overlap')}; Table S5; Table S28 (LDSC intercepts)"),
('11a', 'Variant-level associations', 'Report variant-exposure and variant-outcome associations.', lambda: "Data S1–S4 (instrument-level harmonized data)"),
('11b', 'MR estimates', 'Report MR estimates with measures of uncertainty on an interpretable scale.', lambda: f"Results, {pg('With 145 instruments (mean F=41.9)')}; Tables 2 and 3; Figures 2, 3, 5; Tables S3, S4, S31"),
('11c', 'Absolute risk', 'If relevant, translate relative estimates into absolute risk.', lambda: "Not done; estimates per unit log-odds of liability do not translate directly into absolute risk"),
('11d', 'Plots', 'Consider plots to visualize results.', lambda: "Figures 2–5"),
('12a', 'Assessment of assumptions', 'Report the assessment of the validity of the assumptions.', lambda: f"Results, {pg('Robust estimators agreed')}; Tables S3, S4, S7"),
('12b', 'Additional statistics', 'Report additional statistics (eg, heterogeneity across variants, I², Q).', lambda: "Tables S3, S4, S6 (Cochran Q, I²)"),
('13a', 'Sensitivity analyses for assumptions', 'Report sensitivity analyses to assess the robustness of results to violations of the assumptions.', lambda: f"Results, {pg('robust to Heywood handling', 'methods that address correlated pleiotropy')}; Tables S29, S31, S35"),
('13b', 'Other sensitivity/additional analyses', 'Report results from other sensitivity or additional analyses.', lambda: f"Results, {pg('Of 2494 blocks', 'conjFDR identified', 'In proteome-wide SMR')}; Tables S32–S38"),
('13c', 'Direction of causality', 'Report any assessment of the direction of the causal relationship (eg, bidirectional MR).', lambda: f"Results, {pg('In the reverse direction, AF liability')}; Table S3; Table S27"),
('13d', 'Comparison with non-MR estimates', 'When relevant, report and compare with estimates from non-MR analyses.', lambda: f"Introduction, {pg('depressive symptoms precede incident AF')}"),
('13e', 'Additional plots', 'Consider additional plots (eg, leave-one-out).', lambda: "Figure 4 (local genetic correlation); MR-PRESSO outlier analysis in Table S4"),
('14', 'Key results', 'Summarize key results with reference to study objectives.', lambda: f"Discussion, {pg('the association was organized in 3 layers')}"),
('15', 'Limitations', 'Discuss limitations, including validity of the IV assumptions, other sources of bias, and imprecision; discuss direction and magnitude of bias.', lambda: f"Discussion, {pg('This study has limitations')}"),
('16a', 'Interpretation: meaning', 'Give a cautious overall interpretation in the context of limitations and other studies.', lambda: f"Discussion, {pg('These findings extend the work of Bergstedt', 'The MR layer is less clear-cut')}"),
('16b', 'Interpretation: mechanism', 'Discuss biological mechanisms and whether the gene-environment equivalence assumption is reasonable; use causal language carefully.', lambda: f"Discussion, {pg('The local analyses explain why', 'The protein layer was exclusionary')}"),
('16c', 'Interpretation: clinical relevance', 'Discuss clinical or public policy relevance and implications for interventions.', lambda: f"Clinical Perspective, {pg('What Are the Clinical Implications?')}; Conclusions, {pg('Prevention of AF in people with depression should focus')}"),
('17', 'Generalizability', 'Discuss generalizability to other populations, exposure periods, and exposure levels.', lambda: f"Discussion, {pg('mainly of European ancestry')}"),
('18', 'Funding', 'Describe sources of funding and the role of funders.', lambda: f"Sources of Funding, {pg('Sources of Funding')}"),
('19', 'Data and data sharing', 'Provide data or report where data can be accessed; provide statistical code or report its availability.', lambda: f"Methods, {pg('all data are publicly available')}; Table S2; Data S1–S4"),
('20', 'Conflicts of interest', 'All authors should declare potential conflicts of interest.', lambda: f"Disclosures, {pg('Disclosures')}"),
]
SUBS = [(r', @@', ''), (r' @@', ''), (r'@@', ''), (r'(?<![A-Za-z])Tables 2 and 3\b', 'Tables 1 and 2'), (r'(?<!Supplementary )(?<!Data )(?<![A-Za-z])Table 1\b', 'Extended Data Table 1'), (r'(?<!Supplementary )(?<!Data )(?<![A-Za-z])Table 2\b', 'Table @1'), (r'(?<!Supplementary )(?<!Data )(?<![A-Za-z])Table 3\b', 'Table @2'), ('Table @', 'Table '),
 (r'Tables S(\d+)', r'Supplementary Tables \1'), (r'Table S(\d+)', r'Supplementary Table \1'), (r'Figures 2, 3, 5', 'Figs. 2, 3 and 5'), (r'Figure 2\b', 'Fig. @3'), (r'Figure 3\b', 'Fig. @2'), (r'Figures ', 'Figs. '), (r'Figure ', 'Fig. '), ('Fig. @', 'Fig. '), ('Supplemental Methods', 'Supplementary Methods'), ('Supplemental', 'Supplementary'), (r'Data S1–S4', 'Supplementary Data 1–4'), (r'Clinical Perspective', 'Discussion'), (r'Limitations', 'Discussion (limitations)'), (r'Conclusions', 'Discussion (conclusion)')]
def fx(t):
    for a, b in SUBS: t = re.sub(a, b, t)
    t = re.sub(r'(?<=[,–] )S(\d+)', r'\1', t); t = re.sub(r'(?<=–)S(\d+)', r'\1', t); t = t.replace('Sources of Funding', 'Acknowledgements (funding)').replace('Disclosures', 'Competing interests'); t = t.replace('Discussion; Discussion (conclusion)', 'Discussion (final paragraph)')
    return t.replace(' ;', ';').strip(' ,;')
rows = [[a, b, c, fx(fn())] for a, b, c, fn in I]
rows[0][3] = 'Title (genetic correlation/decomposition); Abstract (Mendelian randomization named); Methods, Mendelian randomization'
rows[2][3] = 'Introduction (final paragraph: two competing hypotheses); Supplementary Methods S1'
for r in rows:
    if r[0] == '11b': r[3] = 'Results (Complementary Mendelian randomization; Exploratory statistical mediation); Tables 1 and 2; Figs. 2, 3 and 5; Supplementary Tables 3, 4 and 31'
    if r[0] == '11d': r[3] = 'Figs. 2–5'
    if r[0] == '13a': r[3] = 'Results (residual correlation across specifications; auxiliary three-indicator model; Complementary Mendelian randomization); Extended Data Tables 2–5; Supplementary Tables 3, 4 and 7'

json.dump(rows, open(OUT + 'work/strobe_rows.json', 'w'), ensure_ascii=False)
# standalone checklist docx
d = new_doc(double=False, size=10)
from docx.enum.section import WD_ORIENT
s = d.sections[0]; s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = Inches(11), Inches(8.5)
for m in ('top_margin', 'bottom_margin', 'left_margin', 'right_margin'): setattr(s, m, Inches(0.7))
add_page_number(s)
import ms_text_v6_1 as T
para(d, '<b>STROBE-MR Checklist</b>', indent=False, size=13)
para(d, T.TITLE, indent=False, size=10)
para(d, 'Locations refer to manuscript sections, figures and tables (Nature format; no page numbers). Recommendations are abbreviated from the STROBE-MR checklist (Skrivankova VW, et al. BMJ. 2021;375:n2233).', indent=False, size=9)
para(d, '', indent=False)
three_line_table(d, ['Item', 'Section', 'Recommendation (abbreviated)', 'Where reported'], rows, size=8.5, widths=[0.5, 1.4, 4.4, 3.3])
d.save(OUT + 'STROBE-MR_v6.1.docx'); print(len(rows), 'items'); [print(r[0], r[3]) for r in rows]
