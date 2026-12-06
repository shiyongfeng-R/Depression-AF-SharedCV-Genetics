# v5 Supplementary Information (built from v4 builder): v3 supplement content with its own reference numbering and list (Nature style),
# relabelled Supplementary Methods / Supplementary Tables / Supplementary Data, and cross-references mapped to v4 main/ED items.
import re, sys, os
sys.path.insert(0, '/workspace/afdep_mr/manuscript_v5/work')
src = open('build_supp.py').read()
src = src.replace("cite = Cite(); cite.order = list(co['order'])", "cite = Cite()")
src = src.replace("p = para(d, 'SUPPLEMENTAL MATERIAL', align='c', bold=True, indent=False, size=14)\npara(d, T.TITLE, align='c', indent=False, size=12)",
                  "p = para(d, 'Supplementary Information', align='c', bold=True, indent=False, size=14)\nimport ms_text_v5 as T4\npara(d, T4.TITLE, align='c', indent=False, size=12)\npara(d, 'Yihang Song, Meijia Liu, Xin Zheng, Yongfeng Shi & HERMES Consortium', align='c', indent=False, size=10)\n"
                  "heading(d, 'Supplementary Note 1 | HERMES Consortium membership')\n"
                  "para(d, 'The HERMES Consortium is listed as a consortium author because the data-use terms for the heart-failure GWAS summary statistics used in this study (GWAS Catalog GCST90728695) request banner authorship. Named HERMES authors may be included at the discretion of the study team; none are included here, because no HERMES investigator contributed to the conception, analysis or writing of this paper.')\n"
                  "para(d, 'Nature Portfolio policy states that a list of consortium members who did not directly contribute to a paper may be placed in the Supplementary Information. Rather than transcribe that list, we refer readers to the official membership list published with the primary analysis of these summary statistics: Henry, A. et al. Genome-wide association study meta-analysis provides insights into the etiology of heart failure and its subtypes. Nat. Genet. 57, 815–828 (2025); doi: 10.1038/s41588-024-02064-3. That paper states that full lists of members appear in its Supplementary Information.')\n"
                  "heading(d, 'Supplementary Note 2 | Exploratory GWAS of the common cardiovascular factor and tissue and cell-type enrichment')\n"
                  "for _t in C1_NOTE: para(d, _t, cite)")
src = src.replace("d.save(OUT + 'Supplement_v4.docx'); print('saved')", "SI_DOC = d; SI_CITE = cite")
src = src.replace("'Data S1–S4 (separate files). Instrument-level harmonized data'", "'Supplementary Data 1–4 (separate files): instruments; LAVA blocks; conjFDR loci with evidence tiers and replication/LD checks; SMR results', 'Supplementary References'")
C1_NOTE = [
 "This analysis was added during revision and is exploratory. A GWAS of the four-indicator common factor (CAD, Aragam; PAD, Million Veteran Program; HF, HERMES; any stroke, GIGASTROKE) was run with the commonFactorGWAS function of GenomicSEM (GitHub build da95d43) on 1,122,359 HapMap3 variants (1000 Genomes European reference; minor allele frequency from the same panel), using the multivariable LDSC matrix of the primary model.[@gsem] No variant failed estimation; one returned a negative estimated residual variance, and all other warnings were lavaan option notices. The factor GWAS had 4,028 variants at <i>P</i><5×10<sup>−8</sup>, of which 161 also showed heterogeneity across indicators (Q <i>P</i><5×10<sup>−8</sup>); the genomic inflation factor was 1.61, consistent with polygenicity and the large effective sample size; LDSC intercepts were not used to rescale the factor GWAS. Effective sample size was approximated as the mean of 1/(2<i>pq</i>SE<sup>2</sup>) over variants with minor allele frequency 0.1–0.4 (761,788).",
 "MAGMA v1.10 SNP-wise gene analysis (1000 Genomes European reference, protein-coding genes, gene symbols) gave 17,855 genes, of which 540 passed Bonferroni correction (<i>P</i><2.8×10<sup>−6</sup>); the most significant included <i>LPL</i>, <i>ALDH2</i>, <i>ZPR1</i>, <i>FURIN</i>, <i>ADAMTS7</i>, <i>APOA5</i>, <i>TOMM40</i>, <i>IL6R</i> and <i>GUCY1A1</i>.[@magma] Gene-property analyses (one-sided, conditioned on average expression) used GTEx v8 average log<sub>2</sub> TPM for 54 tissues (Ensembl identifiers mapped to gene symbols with the Human Protein Atlas annotation; 18,520 genes with unique symbols) and Human Protein Atlas single-cell expression for 155 cell types.[@gtex,hpa] Bonferroni thresholds were <i>P</i><9.3×10<sup>−4</sup> (tissues) and <i>P</i><3.2×10<sup>−4</sup> (cell types). The same analyses were run for Howard depression and Yuan AF for comparison. Estimates are MAGMA regression coefficients (β) with 95% CIs.",
 "Common factor. Five tissues passed Bonferroni correction: coronary artery (β 0.065, 95% CI 0.034–0.096; <i>P</i>=1.8×10<sup>−5</sup>), aorta (0.054, 0.027–0.080; <i>P</i>=3.4×10<sup>−5</sup>), uterus (0.047, 0.019–0.076; <i>P</i>=6.1×10<sup>−4</sup>), tibial artery (0.042, 0.016–0.068; <i>P</i>=7.6×10<sup>−4</sup>) and atrial appendage (0.040, 0.015–0.064; <i>P</i>=8.2×10<sup>−4</sup>); left ventricle ranked seventh (<i>P</i>=0.0096). Twelve cell types passed, led by vascular smooth muscle cells (0.054, 0.038–0.069; <i>P</i>=4.0×10<sup>−12</sup>), pericytes (0.047, 0.031–0.062; <i>P</i>=2.2×10<sup>−9</sup>), hepatic stellate cells, smooth muscle cells, cardiomyocytes (0.026, 0.015–0.036; <i>P</i>=1.6×10<sup>−6</sup>), fibroblasts, vascular endothelial cells (0.036, 0.020–0.051; <i>P</i>=4.6×10<sup>−6</sup>), peritubular myoid cells, bone-marrow mesenchymal stromal cells, adipocytes (0.023, 0.011–0.035; <i>P</i>=7.1×10<sup>−5</sup>), endometrial stromal cells and lymphatic endothelial cells. Brain tissues (for example, frontal cortex <i>P</i>=0.96), brain neurons (inhibitory <i>P</i>=0.36; excitatory <i>P</i>=0.45), liver (<i>P</i>=0.30), hepatocytes (<i>P</i>=0.21), whole blood (<i>P</i>=0.83) and macrophages (<i>P</i>=0.29) showed no enrichment. The uterus signal is probably driven by smooth-muscle and stromal genes rather than a reproductive mechanism.",
 "Comparison traits. Depression was enriched in 13 tissues, all brain regions or pituitary (top, frontal cortex BA9: β 0.045, 95% CI 0.030–0.060; <i>P</i>=4.6×10<sup>−9</sup>), and in 15 cell types, led by inhibitory neurons (0.036, 0.027–0.046; <i>P</i>=2.3×10<sup>−15</sup>) and excitatory neurons. AF was enriched in 16 tissues, led by atrial appendage (0.117, 0.090–0.145; <i>P</i>=3.9×10<sup>−17</sup>) and left ventricle, and in 16 cell types, led by cardiomyocytes (0.077, 0.065–0.089; <i>P</i>=8.6×10<sup>−37</sup>). No tissue or cell type passed correction for both the factor and depression; all five of the factor's tissues and 10 of its 12 cell types (all except hepatic stellate and endometrial stromal cells) also passed correction for AF.",
 "Interpretation and limitations. The factor's enrichment is vascular and, to a lesser extent, myocardial, consistent with atherosclerotic and myocardial components. Tissue-level enrichment of a composite factor cannot show which genes or pathways carry the depression–factor correlation. Expression panels are from bulk tissue (GTEx) and pooled single-cell atlases (HPA) and do not include disease states; the effective sample size is approximate; and the analyses were not prespecified."]
exec(compile(src, 'build_supp_v4', 'exec'))
from build_v4_refs import fmt_ref_nature
d = SI_DOC; cite = SI_CITE
page_break(d); heading(d, 'Supplementary References')
for i, k in enumerate(cite.order, 1):
    p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.35); p.paragraph_format.first_line_indent = Inches(-0.35)
    p.add_run(f"{i}. "); rich(p, fmt_ref_nature(K[k]))
# relabel
SUBS = [(r'Supplemental Methods', 'Supplementary Methods'), (r'Supplemental Material', 'Supplementary Information'), (r'SUPPLEMENTAL', 'SUPPLEMENTARY'),
        (r'Data S1–S4', 'Supplementary Data 1–4'), (r'\bData S([1-4])\b', r'Supplementary Data \1'),
        (r'(?<!Supplementary )(?<!Data )(?<![A-Za-z])Table 1\b', 'Extended Data Table 1'), (r'(?<!Supplementary )(?<!Data )(?<![A-Za-z])Table 2\b', 'Extended Data Table @4'), (r'(?<!Supplementary )(?<!Data )(?<![A-Za-z])Table 3\b', 'Table @2'), ('Table @', 'Table '),
        (r'Tables S(\d+)', r'Supplementary Tables \1'), (r'Table S(\d+)', r'Supplementary Table \1'), (r'Figure 2\b', 'Fig. @3'), (r'Figure 3\b', 'Fig. @2'), (r'Figure ([1-5])\b', r'Fig. \1'), (r'Figures ([1-5])', r'Figs. \1'), ('Fig. @', 'Fig. '),
        (r'(?<=[–,] )S(\d+)\b', r'\1'), (r'(?<=–)S(\d+)\b', r'\1'),
        (r'\bv1 main\b', 'first-stage main'), (r'MRlap v1:', 'MRlap (first stage):'), (r' \(v2\)', ''), (r' \(v3\)', ''), (r'Page numbers refer to Manuscript_v4\.pdf\.', 'Locations refer to sections of the manuscript.'), (r'new AF loci', 'candidate shared loci'), (r'four new AF', 'four candidate shared')]
def fix(t):
    for a, b in SUBS: t = re.sub(a, b, t)
    return t
def fixpar(p):
    for r in p.runs:
        if r.text: r.text = fix(r.text)
for p in d.paragraphs: fixpar(p)
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs: fixpar(p)
d.save('/workspace/afdep_mr/manuscript_v5/SupplementaryInformation_v5.docx'); print('SI refs', len(cite.order))
