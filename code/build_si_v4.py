# v4 Supplementary Information: v3 supplement content with its own reference numbering and list (Nature style),
# relabelled Supplementary Methods / Supplementary Tables / Supplementary Data, and cross-references mapped to v4 main/ED items.
import re, sys, os
sys.path.insert(0, '/workspace/afdep_mr/manuscript_v4/work')
src = open('build_supp.py').read()
src = src.replace("cite = Cite(); cite.order = list(co['order'])", "cite = Cite()")
src = src.replace("p = para(d, 'SUPPLEMENTAL MATERIAL', align='c', bold=True, indent=False, size=14)\npara(d, T.TITLE, align='c', indent=False, size=12)",
                  "p = para(d, 'Supplementary Information', align='c', bold=True, indent=False, size=14)\nimport ms_text_v4 as T4\npara(d, T4.TITLE, align='c', indent=False, size=12)\npara(d, 'Yihang Song, Meijia Liu, Xin Zheng, Yongfeng Shi & HERMES Consortium', align='c', indent=False, size=10)\n"
                  "heading(d, 'Supplementary Note 1 | HERMES Consortium membership')\n"
                  "para(d, 'The HERMES Consortium is listed as a consortium author because the data-use terms for the heart-failure GWAS summary statistics used in this study (GWAS Catalog GCST90728695) request banner authorship. Named HERMES authors may be included at the discretion of the study team; none are included here, because no HERMES investigator contributed to the conception, analysis or writing of this paper.')\n"
                  "para(d, 'Nature Portfolio policy states that a list of consortium members who did not directly contribute to a paper may be placed in the Supplementary Information. Rather than transcribe that list, we refer readers to the official membership list published with the primary analysis of these summary statistics: Henry, A. et al. Genome-wide association study meta-analysis provides insights into the etiology of heart failure and its subtypes. Nat. Genet. 57, 815–828 (2025); doi: 10.1038/s41588-024-02064-3. That paper states that full lists of members appear in its Supplementary Information.')")
src = src.replace("d.save(OUT + 'Supplement_v4.docx'); print('saved')", "SI_DOC = d; SI_CITE = cite")
src = src.replace("'Data S1–S4 (separate files). Instrument-level harmonized data'", "'Supplementary Data 1–4 (separate files): instruments; LAVA blocks; conjFDR loci with v4 replication/LD checks; SMR results', 'Supplementary References'")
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
        (r'(?<![A-Za-z])Table 1\b', 'Extended Data Table 1'), (r'(?<![A-Za-z])Table 2\b', 'Table @1'), (r'(?<![A-Za-z])Table 3\b', 'Table @2'), ('Table @', 'Table '),
        (r'Tables S(\d+)', r'Supplementary Tables \1'), (r'Table S(\d+)', r'Supplementary Table \1'), (r'Figure ([1-5])\b', r'Fig. \1'), (r'Figures ([1-5])', r'Figs. \1'),
        (r'(?<=[–,] )S(\d+)\b', r'\1'), (r'(?<=–)S(\d+)\b', r'\1'),
        (r'new AF loci', 'candidate shared loci'), (r'four new AF', 'four candidate shared')]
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
d.save('/workspace/afdep_mr/manuscript_v4/SupplementaryInformation_v4.docx'); print('SI refs', len(cite.order))
