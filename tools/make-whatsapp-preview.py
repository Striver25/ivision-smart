"""Preview of the WhatsApp Business profile screen (not for upload). Run after: node tools/render.mjs whatsapp"""
import pathlib
from PIL import Image, ImageDraw, ImageFont
root = pathlib.Path(__file__).resolve().parent.parent
d = root / 'dist' / 'marketing' / 'social' / 'whatsapp-business'
F = root / 'shared' / 'fonts'
def font(n, s):
    try: return ImageFont.truetype(str(F / n), s)
    except Exception: return ImageFont.load_default()
B, R, S, Sm = font('inter-latin-700-normal.woff2', 40), font('inter-latin-400-normal.woff2', 30), font('inter-latin-600-normal.woff2', 30), font('inter-latin-400-normal.woff2', 26)
W = 780
pv = Image.new('RGB', (W, 1690), (255, 255, 255)); dr = ImageDraw.Draw(pv)
cover = Image.open(d / 'whatsapp-cover-1600x900.png').convert('RGB')
ch = round(W * 9 / 16); pv.paste(cover.resize((W, ch), Image.LANCZOS), (0, 0))
sz = 220; ph = Image.open(d / 'whatsapp-profile-photo-1080.png').convert('RGB').resize((sz, sz), Image.LANCZOS)
m = Image.new('L', (sz * 4, sz * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, sz * 4 - 1, sz * 4 - 1), fill=255); m = m.resize((sz, sz), Image.LANCZOS)
cx = (W - sz) // 2; cy = ch - sz // 2
dr.ellipse((cx - 8, cy - 8, cx + sz + 8, cy + sz + 8), fill=(255, 255, 255)); pv.paste(ph, (cx, cy), m)
y = cy + sz + 24
def center(t, f, col, yy):
    w = dr.textlength(t, font=f); dr.text(((W - w) / 2, yy), t, fill=col, font=f)
center('IVISION Smart Resources', B, (17, 27, 33), y); center('Business account', Sm, (102, 119, 129), y + 54)
y += 120
dr.line((40, y, W - 40, y), fill=(233, 237, 239), width=2); y += 30
rows = [('IT Services', (102, 119, 129)), ('Networks · Cybersecurity · Servers · Smart homes ·', (17, 27, 33)),
        ('CCTV · IoT · StaySuite hotel software.', (17, 27, 33)), ('Across Nigeria. Free consultation.', (17, 27, 33)),
        ('2 Sokoto Close, Sokoto Road, Kaduna', (17, 27, 33)), ('Open · Mon–Fri 8:00–17:00 · Sat by appointment', (0, 128, 105)),
        ('info@i-visionsmart.com', (0, 128, 105)), ('www.i-visionsmart.com', (0, 128, 105))]
for t, c in rows:
    dr.text((50, y), t, fill=c, font=R if c != (102, 119, 129) else Sm); y += 50
y += 20; dr.line((40, y, W - 40, y), fill=(233, 237, 239), width=2); y += 30
dr.text((50, y), 'Catalogue', fill=(17, 27, 33), font=S); dr.text((W - 150, y), 'See all', fill=(0, 128, 105), font=Sm); y += 60
tw = (W - 100 - 3 * 16) // 4
for i, n in enumerate(['01-networking-wifi', '02-cybersecurity', '04-smart-home', '08-staysuite-hotel-software']):
    im = Image.open(d / f'catalogue-{n}.png').convert('RGB').resize((tw, tw), Image.LANCZOS)
    pv.paste(im, (50 + i * (tw + 16), y))
pv = pv.crop((0, 0, W, y + tw + 40))
pv.save(d / 'PREVIEW-whatsapp-profile.png'); print('preview saved')
