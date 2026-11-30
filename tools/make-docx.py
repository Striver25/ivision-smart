"""Builds an editable Word letterhead (dist/stationery/IVISION-Letterhead.docx). Run after tools/render.mjs (needs the PNG logo)."""
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
logo = root / 'dist/brand/png/logo-horizontal-1000.png'
out = root / 'dist/stationery/IVISION-Letterhead.docx'
NAVY, SLATE, BLUE = RGBColor(0x0A,0x1B,0x34), RGBColor(0x4A,0x5A,0x72), RGBColor(0x0A,0x62,0xC4)

doc = Document()
st = doc.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(10.5); st.font.color.rgb = NAVY
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.25
sec = doc.sections[0]
sec.page_width, sec.page_height = Mm(210), Mm(297)
sec.left_margin = sec.right_margin = Mm(18); sec.top_margin = Mm(42); sec.bottom_margin = Mm(28)
sec.header_distance = Mm(10); sec.footer_distance = Mm(8)

def border(p, side='bottom', color='DCE5F0', sz=6):
    pPr = p._p.get_or_add_pPr(); b = OxmlElement('w:pBdr'); e = OxmlElement(f'w:{side}')
    for k, v in (('val','single'),('sz',str(sz)),('space','4'),('color',color)): e.set(qn(f'w:{k}'), v)
    b.append(e); pPr.append(b)

# Header: logo left, contacts right (2-column table without borders)
hdr = sec.header; hdr.is_linked_to_previous = False
t = hdr.add_table(rows=1, cols=2, width=Mm(174))
t.columns[0].width = t.cell(0,0).width = Mm(95); t.cell(0,1).width = Mm(79)
t.cell(0,0).paragraphs[0].add_run().add_picture(str(logo), width=Mm(62))
p = t.cell(0,1).paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
for i, (txt, bold) in enumerate([('2 Sokoto Close, Sokoto Road', True), ('Kaduna, Kaduna State, Nigeria', False),
        ('0803 388 5969 · 0813 395 9129', False), ('hamisubashiru@gmail.com', False), ('www.ivisionsmart.com.ng', True)]):
    r = p.add_run(txt + ('\n' if i < 4 else '')); r.font.size = Pt(8); r.bold = bold; r.font.color.rgb = NAVY if bold else SLATE
hp = hdr.add_paragraph(); border(hp); hdr.paragraphs[0].paragraph_format.space_after = Pt(0)

# Footer
fp = sec.footer.paragraphs[0]; border(fp, 'top')
r = fp.add_run('IVISION SMART RESOURCES'); r.bold = True; r.font.size = Pt(7.5)
r = fp.add_run(' · Registered business name, CAC BN 8903771 · TIN 33602313-0001\nNetworking · Cybersecurity · Server Administration · Smart Home & IoT')
r.font.size = Pt(7.5); r.font.color.rgb = SLATE

# Body: letter skeleton with fields to overwrite
p = doc.add_paragraph(); p.add_run('Ref: IVS/2026/___'); p.add_run('\t\t\t\t\t\tDate: ___ ________ 2026')
doc.add_paragraph('Recipient name\nTitle\nOrganisation\nAddress')
doc.add_paragraph('Dear Sir/Madam,')
p = doc.add_paragraph(); r = p.add_run('SUBJECT LINE IN CAPITALS'); r.bold = True
doc.add_paragraph('Type your letter here. Keep Arial 10.5 pt, left-aligned, with one line between paragraphs. '
                  'The header and footer repeat automatically on every page.')
doc.add_paragraph('Yours faithfully,\n\n\n')
p = doc.add_paragraph(); r = p.add_run('Hamisu Bashiru'); r.bold = True
p.add_run('\nCEO / Managing Director\nIVISION Smart Resources')
out.parent.mkdir(parents=True, exist_ok=True); doc.save(out); print('saved', out)
