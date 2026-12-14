from pathlib import Path
from docx import Document
from docx.shared import Pt
R=Path(__file__).resolve().parents[1]
d=Document(R/'Memoria Umbral TCG.docx')
for sec in d.sections:
    done=False
    for p in sec.header.paragraphs:
        for r in p.runs:
            if r.text:
                r.text='' if done else 'Umbral TCG · Proyecto ASIR'
                done=True
for t in d.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing=1.15
                for r in p.runs: r.font.name='Arial'; r.font.size=Pt(12)
for p in d.paragraphs:
    if p.style.name=='Caption' or p.text.startswith('['):
        for r in p.runs: r.font.name='Arial';r.font.size=Pt(12)
d.save(R/'Memoria Umbral TCG.docx')
