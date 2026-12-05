"""Generate brand QR codes (SVG) used on cards, profile and marketing. Run: python3 tools/make-qr.py"""
import segno, segno.helpers, pathlib
out = pathlib.Path(__file__).resolve().parent.parent / 'shared' / 'qr'
out.mkdir(parents=True, exist_ok=True)
def vcard(name, first, last, title, phone, email=None):
    return segno.helpers.make_vcard_data(name=f'{last};{first}', displayname=name, org='IVISION Smart Resources',
        title=title, phone=phone, email=email, url='https://www.i-visionsmart.com',
        street='2 Sokoto Close, Sokoto Road', city='Kaduna', region='Kaduna State', country='Nigeria')
codes = {
    'website': 'https://www.i-visionsmart.com',
    'whatsapp': 'https://wa.me/2348033885969',
    'staysuite': 'https://www.i-visionsmart.com/staysuite/',
    'vcard-hamisu-bashiru': vcard('Hamisu Bashiru', 'Hamisu', 'Bashiru', 'CEO / Managing Director', '+2348033885969', 'info@i-visionsmart.com'),
    'vcard-khadijah-umar-abubakar': vcard('Khadijah Umar Abubakar', 'Khadijah', 'Umar Abubakar', 'General Manager', '+2348133959129'),
}
for name, data in codes.items():
    q = segno.make(data, error='m', micro=False)
    q.save(str(out / f'{name}.svg'), scale=1, border=0, dark='#0A1B34', light=None, xmldecl=False, svgns=True)
    q.save(str(out / f'{name}-white.svg'), scale=1, border=0, dark='#FFFFFF', light=None, xmldecl=False, svgns=True)
    print(name, q.version)

# add a viewBox so the SVGs scale cleanly when sized with CSS
import re
for f in out.glob('*.svg'):
    s = f.read_text()
    if 'viewBox' not in s:
        m = re.search(r'width="(\d+)" height="(\d+)"', s)
        s = s.replace(m.group(0), f'{m.group(0)} viewBox="0 0 {m.group(1)} {m.group(2)}" shape-rendering="crispEdges"', 1)
        f.write_text(s)
