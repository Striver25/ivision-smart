"""Builds the printing-press pack: CorelDRAW-ready vector files (PDF, EPS, SVG) and 300 dpi JPEGs for every
stationery item, plus fonts and a spec sheet.   Run after: node tools/render.mjs
Output: release/IVISION-Print-Pack-CorelDRAW-JPEG.zip"""
import pathlib, shutil, subprocess, zipfile

root = pathlib.Path(__file__).resolve().parent.parent
src = root / 'dist' / 'stationery'
out = root / 'release' / 'print-pack'
NAME = 'IVISION-Print-Pack-CorelDRAW-JPEG'

# folder, pdf, size note, page names
ITEMS = [
    ('01-Letterhead-A4', 'IVISION-Letterhead-A4.pdf', 'A4, 210 x 297 mm', ['first-page', 'continuation-page']),
    ('02-Invoice-A4', 'IVISION-Invoice-A4.pdf', 'A4, 210 x 297 mm', ['invoice']),
    ('03-Quotation-A4', 'IVISION-Quotation-A4.pdf', 'A4, 210 x 297 mm', ['quotation']),
    ('04-Receipt-A5', 'IVISION-Receipt-A5.pdf', 'A5, 148 x 210 mm', ['receipt']),
    ('05-Compliment-Slip-DL', 'IVISION-Compliment-Slip-DL.pdf', 'DL, 210 x 99 mm', ['compliment-slip']),
    ('06-Business-Cards', 'IVISION-Business-Cards-print.pdf', '85 x 55 mm trim, file 91 x 61 mm with 3 mm bleed',
     ['front', 'back-Hamisu-Bashiru', 'back-Khadijah-Umar-Abubakar']),
    ('07-Staff-ID-Cards-CR80', 'IVISION-ID-Cards-CR80-print.pdf', 'CR80 54 x 85.6 mm trim, file 58 x 89.6 mm with 2 mm bleed',
     ['front-Hamisu-Bashiru', 'front-Khadijah-Umar-Abubakar', 'back']),
    ('08-StaySuite-Letterhead-A4', 'IVISION-StaySuite-Letterhead-A4.pdf', 'A4, 210 x 297 mm', ['first-page', 'continuation-page']),
    ('09-StaySuite-Quotation-A4', 'IVISION-StaySuite-Quotation-A4.pdf', 'A4, 210 x 297 mm', ['quotation']),
    ('10-StaySuite-Business-Cards', 'IVISION-StaySuite-Business-Cards-print.pdf', '85 x 55 mm trim, file 91 x 61 mm with 3 mm bleed',
     ['front', 'back-Hamisu-Bashiru', 'back-Khadijah-Umar-Abubakar']),
]

def run(*a):
    subprocess.run(a, check=True)

if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)
for folder, pdf, size, pages in ITEMS:
    d = out / folder
    (d / 'CorelDRAW-vector').mkdir(parents=True)
    (d / 'JPEG-300dpi').mkdir()
    base = pdf.replace('.pdf', '').replace('-print', '')
    shutil.copy(src / pdf, d / 'CorelDRAW-vector' / f'{base}.pdf')
    for i, name in enumerate(pages, 1):
        stem = f'{base}-{name}'
        v = d / 'CorelDRAW-vector'
        run('pdftocairo', '-eps', '-f', str(i), '-l', str(i), str(src / pdf), str(v / f'{stem}.eps'))
        run('pdftocairo', '-svg', '-f', str(i), '-l', str(i), str(src / pdf), str(v / f'{stem}.svg'))
        run('pdftocairo', '-jpeg', '-jpegopt', 'quality=95', '-r', '300', '-singlefile', '-f', str(i), '-l', str(i),
            str(src / pdf), str(d / 'JPEG-300dpi' / stem))
    print('ok', folder, size)

# fonts + logos for the press
shutil.copytree(root / 'shared' / 'fonts', out / '11-Fonts')
logos = out / '12-Logos-vector'
logos.mkdir()
for f in (root / 'brand' / 'logo').glob('*.svg'):
    shutil.copy(f, logos / f.name)
for f in ['staysuite-lockup-1600.png', 'staysuite-lockup-reversed-1600.png']:
    shutil.copy(root / 'dist' / 'brand' / 'png' / f, logos / f)

(out / '00-READ-ME-FIRST-Printer-Specs.txt').write_text('''IVISION SMART RESOURCES · PRINT PACK
====================================
Contact: Hamisu Bashiru (CEO / MD) · 0803 388 5969 · info@i-visionsmart.com

FILES IN EACH FOLDER
  CorelDRAW-vector/  Open in CorelDRAW: File > Open (PDF) or File > Import (EPS, SVG).
                     The PDF is the master print file. All artwork is vector (no low-resolution images).
                     In CorelDRAW's PDF import dialog choose "Import text as: Curves" if the fonts below are not installed.
  JPEG-300dpi/       Full-size 300 dpi JPEG of every page, for proofs and digital printing. RGB colour.

ITEMS AND SIZES
  01 Letterhead            A4 210 x 297 mm · page 1 = first page, page 2 = continuation sheet
  02 Invoice               A4 210 x 297 mm
  03 Quotation             A4 210 x 297 mm
  04 Receipt               A5 148 x 210 mm (suitable for numbered NCR pads, 2-part)
  05 Compliment slip       DL 210 x 99 mm
  06 Business cards        Trim 85 x 55 mm · files include 3 mm bleed (91 x 61 mm) · 1 shared front, 2 backs
  07 Staff ID cards        CR80 PVC, trim 54 x 85.6 mm portrait · files include 2 mm bleed · 2 fronts, 1 shared back
  08 StaySuite letterhead  A4 210 x 297 mm
  09 StaySuite quotation   A4 210 x 297 mm
  10 StaySuite cards       Trim 85 x 55 mm · 3 mm bleed · 1 shared front, 2 backs

SUGGESTED STOCK (confirm with the press)
  Letterhead, compliment slip: 100-120 gsm bond / offset
  Invoice, quotation, receipt: NCR pads (2- or 3-part), numbered, or 80 gsm
  Business cards: 350-400 gsm matt art card; optional matt lamination and spot UV on the eye mark
  ID cards: CR80 PVC, 0.76 mm, printed both sides

BRAND COLOURS (CMYK values are conversions; please match to a printed proof)
  Midnight      #0A1B34   C81 M48 Y0  K80
  Signal Blue   #0A7CF2   C96 M49 Y0  K5
  Link Blue     #0A62C4   C95 M50 Y0  K23
  Cyan          #19C2F2   C90 M20 Y0  K5
  Spark Orange  #FF7A1A   C0  M52 Y90 K0
  Slate (text)  #4A5A72   C35 M21 Y0  K55

FONTS (in 11-Fonts, free under the SIL Open Font License)
  Poppins (headings) and Inter (text). Install before editing text in CorelDRAW.

IMPORTANT
  * Please send a printed colour proof before the full run, especially for Spark Orange and Signal Blue.
  * Keep text at least 4 mm inside the trim on cards. The navy bands on A4 items reach the page edge:
    if your press cannot print to the edge, tell us and we will supply versions with bleed and crop marks.
  * Text in the business cards and ID cards must not be changed without approval.
''', encoding='utf-8')

z = root / 'release' / f'{NAME}.zip'
if z.exists():
    z.unlink()
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(out.rglob('*')):
        if f.is_file():
            zf.write(f, f'{NAME}/{f.relative_to(out)}')
print('zip', z, round(z.stat().st_size / 1e6, 1), 'MB')
