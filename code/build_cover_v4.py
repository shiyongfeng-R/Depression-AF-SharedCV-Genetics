# Cover letter: one page, Times New Roman 11 pt, 1.15 line spacing, left-aligned. No AI statement (not required in cover letter by Nature Portfolio policy).
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
import ms_text_v4 as T
d = Document(); st = d.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(11); st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
st.paragraph_format.line_spacing = 1.15; st.paragraph_format.space_after = Pt(6)
for s in d.sections: s.top_margin = s.bottom_margin = Inches(0.9); s.left_margin = s.right_margin = Inches(1.0)
P = ["[Date]",
 "The Editors\nNature Cardiovascular Research",
 "Dear Editors,",
 f"We are pleased to submit our Article, “{T.TITLE}”, for consideration in Nature Cardiovascular Research.",
 "Depression is associated with atrial fibrillation (AF), and genetic studies have suggested that liability to depression contributes to this link. What has remained unknown is whether the link reflects cardiovascular liability that AF shares with coronary artery disease (CAD) and heart failure (HF), or biology specific to AF. This distinction matters for how the depression–AF association is understood and studied.",
 "Using genome-wide data from depression GWASs without UK Biobank and large AF, CAD and HF GWASs, we decomposed AF liability into a component shared with CAD and HF and an AF-specific component. Depression liability was genetically correlated with the shared cardiovascular component and not positively with the AF-specific component, consistently across four depression datasets and alternative model specifications. Hypertension liability accounted for part of the depression–AF association, with sample overlap between datasets modelled explicitly. Locally, AF-specific overlap was limited; at the strongest region, 5q31, colocalization indicated distinct rather than shared causal variants.",
 "The work builds directly on Bergstedt and colleagues’ study in Nature Cardiovascular Research (2024), which showed that genetic risk for cardiovascular disease overlaps extensively with depression and reported the weakest overlap for AF without decomposing AF liability. Our study takes the next step by asking which part of AF liability carries the overlap, and answers it with genome-wide, local and locus-level analyses. We believe the findings will interest the journal’s readership in cardiovascular genetics, psychiatry–cardiology interactions and cardiovascular risk biology.",
 "All analyses used publicly available summary statistics. The manuscript has not been published or submitted elsewhere, and all authors have approved the submission. The authors declare no competing interests.",
 "Thank you for considering our manuscript.",
 "Yours sincerely,",
 "Yongfeng Shi, PhD\nDepartment of Cardiology, the Second Hospital of Jilin University, Changchun, China\nshiyf@jlu.edu.cn"]
for t in P:
    p = d.add_paragraph()
    for i, line in enumerate(t.split('\n')):
        if i: p.add_run().add_break()
        p.add_run(line)
d.save('/workspace/afdep_mr/manuscript_v4/CoverLetter_NatCardiovascRes_v4.docx'); print('ok')
