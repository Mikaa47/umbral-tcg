from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt
from pptx import Presentation
from pptx.util import Inches, Pt as PPt
from pptx.dml.color import RGBColor
R=Path(__file__).resolve().parents[1]
d=Document(R/'Memoria Umbral TCG.docx')
for p in list(d.paragraphs):
    if 'Autor:' in p.text:
        p.paragraph_format.page_break_before=False
        p.paragraph_format.keep_with_next=False
        break
    if not p.text.strip() and not p._p.xpath('.//w:drawing'):
        p._p.getparent().remove(p._p)
for p in d.paragraphs:
    if p.text.startswith('7.5 Página de contacto'):
        p.paragraph_format.page_break_before=False
for sec in d.sections:
    for p in sec.header.paragraphs:
        for r in p.runs:
            if 'Proyecto' in r.text: r.text='Umbral TCG · Proyecto ASIR'
shape=d.inline_shapes[0]
rid=shape._inline.xpath('.//a:blip')[0].get(qn('r:embed'))
logo=R/'tmp/pdfs/logo-centro.png'
logo.write_bytes(d.part.related_parts[rid].blob)
d.save(R/'Memoria Umbral TCG.docx')
prs=Presentation(R/'Presentacion Umbral TCG.pptx')
slide=prs.slides[0]
box=slide.shapes.add_textbox(Inches(1),Inches(5.3),Inches(10),Inches(1.2))
tf=box.text_frame; tf.word_wrap=True
tf.text='C.P.R. Liceo «La Paz»\nAdministración de Sistemas Informáticos en Red\nAutor: Pablo Vázquez Uría · Tutor: José Antonio'
for p in tf.paragraphs:
    p.font.name='Arial'; p.font.size=PPt(17); p.font.color.rgb=RGBColor(246,243,235)
slide.shapes.add_picture(str(logo),Inches(11),Inches(.7),width=Inches(1.3))
prs.save(R/'Presentacion Umbral TCG.pptx')
