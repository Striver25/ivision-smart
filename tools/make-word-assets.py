"""Prepares PNG images used by tools/make-word-stationery.js (Word can't use the SVG/HTML originals directly).
Run after: node tools/render.mjs   (needs dist/brand/png and dist/stationery PDFs)"""
import pathlib, subprocess, segno, segno.helpers
from PIL import Image, ImageDraw
root = pathlib.Path(__file__).resolve().parent.parent
out = root / 'tools' / 'word-assets'; out.mkdir(exist_ok=True)
png = root / 'dist' / 'brand' / 'png'
# logos and marks (transparent)
for name in ['logo-horizontal-1000', 'logo-horizontal-reversed-2000', 'mark-1024', 'mark-reversed-1024']:
    Image.open(png / f'{name}.png').save(out / f'{name}.png')
# brand gradient bar: cyan -> signal blue (65%) -> spark orange
W, H = 2400, 24
bar = Image.new('RGB', (W, H)); d = ImageDraw.Draw(bar)
stops = [(0, (0x19, 0xC2, 0xF2)), (0.65, (0x0A, 0x7C, 0xF2)), (1, (0xFF, 0x7A, 0x1A))]
for x in range(W):
    t = x / (W - 1)
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0); d.line([(x, 0), (x, H)], fill=tuple(round(a + (b - a) * k) for a, b in zip(c0, c1)))
bar.save(out / 'brand-bar.png')
# QR codes as PNG
def vcard(name, first, last, title, phone, email=None):
    return segno.helpers.make_vcard_data(name=f'{last};{first}', displayname=name, org='IVISION Smart Resources', title=title,
        phone=phone, email=email, url='https://www.i-visionsmart.com', street='2 Sokoto Close, Sokoto Road',
        city='Kaduna', region='Kaduna State', country='Nigeria')
for n, data in {'qr-website': 'https://www.i-visionsmart.com',
                'qr-staysuite': 'https://www.i-visionsmart.com/staysuite/',
                'qr-vcard-hamisu-bashiru': vcard('Hamisu Bashiru', 'Hamisu', 'Bashiru', 'CEO / Managing Director', '+2348033885969', 'info@i-visionsmart.com'),
                'qr-vcard-khadijah-umar-abubakar': vcard('Khadijah Umar Abubakar', 'Khadijah', 'Umar Abubakar', 'General Manager', '+2348133959129')}.items():
    segno.make(data, error='m').save(str(out / f'{n}.png'), scale=12, border=0, dark='#0A1B34')
# business card front, cropped to trim size (page has 3 mm bleed: 91x61 mm -> 85x55 mm)
pdf = root / 'dist' / 'stationery' / 'IVISION-Business-Cards-print.pdf'
subprocess.run(['pdftoppm', '-r', '600', '-png', '-f', '1', '-l', '1', '-singlefile', str(pdf), str(out / 'tmp-front')], check=True)
im = Image.open(out / 'tmp-front.png'); px = 600 / 25.4 * 3
im.crop((round(px), round(px), round(im.width - px), round(im.height - px))).save(out / 'business-card-front.png', optimize=True)
(out / 'tmp-front.png').unlink()
pdf2 = root / 'dist' / 'stationery' / 'IVISION-StaySuite-Business-Cards-print.pdf'
if pdf2.exists():
    subprocess.run(['pdftoppm', '-r', '600', '-png', '-f', '1', '-l', '1', '-singlefile', str(pdf2), str(out / 'tmp-front2')], check=True)
    im = Image.open(out / 'tmp-front2.png')
    im.crop((round(px), round(px), round(im.width - px), round(im.height - px))).save(out / 'staysuite-card-front.png', optimize=True)
    (out / 'tmp-front2.png').unlink()
print(sorted(p.name for p in out.iterdir()))
