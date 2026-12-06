# Cover letter: one page, Times New Roman 11 pt, 1.15 line spacing, left-aligned. No AI statement (not required in cover letter by Nature Portfolio policy).
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
import ms_text_v6 as T
d = Document(); st = d.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(11); st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
st.paragraph_format.line_spacing = 1.15; st.paragraph_format.space_after = Pt(6)
for s in d.sections: s.top_margin = s.bottom_margin = Inches(0.9); s.left_margin = s.right_margin = Inches(1.0)
P = ["[DATE — to be set by the corresponding author on the day of submission]",
 "The Editors\nNature Cardiovascular Research",
 "Dear Editors,",
 f"We are pleased to submit our Article, “{T.TITLE}”, for consideration in Nature Cardiovascular Research.",
 "Our central finding is that the genetic link between depression and atrial fibrillation (AF) is not specific to AF. It is largely captured by liability that AF shares with coronary artery disease, peripheral artery disease, heart failure and stroke. Depression is genetically correlated with this common cardiovascular liability. Decomposing the depression–AF genetic correlation directly, we find that the component through the shared cardiovascular factor is as large as or larger than the whole correlation in 13 of 16 model specifications, whereas the remaining AF residual component is small: positive residual correlations above 0.10 are excluded.",
 "This changes how the depression–AF association should be understood. AF is often studied as a distinct consequence of depression, through arrhythmic or autonomic mechanisms. Our results instead place AF within a broader cardiovascular liability that depression shares with atherosclerotic, myocardial and cerebrovascular disease. For cardiovascular research, this suggests that work on depression and AF should focus on the causes common to cardiovascular diseases, not on AF-specific pathways alone.",
 "The study builds directly on the work of Bergstedt and colleagues, published in Nature Cardiovascular Research in 2024, which showed that genetic risk for cardiovascular disease overlaps extensively with depression and that AF has the weakest overlap. Their study did not quantify how much of the depression–AF correlation this shared liability carries. We reproduce their common cardiovascular factor, place AF outside it as an outcome, and split the depression–AF genetic correlation into a component through the shared factor and an AF residual component, with joint confidence intervals, using depression data free of UK Biobank and two AF datasets without overlapping participants. We believe the findings will interest readers working on cardiovascular disease aetiology, cardiovascular genetics and the interface between psychiatry and cardiology.",
 "HERMES Consortium is listed as a banner author because the HERMES data-use terms for the heart failure summary statistics (GWAS Catalog GCST90728695) request it; its members did not contribute to the design, analysis or writing, as stated on the title page.",
 "All analyses used publicly available summary statistics. The manuscript has not been published or submitted elsewhere, and all authors have approved the submission. The authors declare no competing interests.",
 "Thank you for considering our manuscript.",
 "Yours sincerely,",
 "Yongfeng Shi, PhD\nDepartment of Cardiology, the Second Hospital of Jilin University, Changchun, China\nshiyf@jlu.edu.cn"]
for t in P:
    p = d.add_paragraph(); p.alignment = 0
    for i, line in enumerate(t.split('\n')):
        if i: p.add_run().add_break()
        p.add_run(line)
d.save('/workspace/afdep_mr/manuscript_v6/CoverLetter_NatCardiovascRes_v6.docx'); print('ok')
