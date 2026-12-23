"""Splits the Instagram grid banner into three posts and draws a preview of the whole profile.
Run after: node tools/render.mjs instagram-profile && node tools/render.mjs social && python3 tools/make-social-kit.py"""
import pathlib
from PIL import Image, ImageDraw, ImageFont
root = pathlib.Path(__file__).resolve().parent.parent
d = root / 'dist' / 'marketing' / 'social' / 'instagram-profile'
banner = Image.open(d / 'instagram-grid-banner-3240x1350.png').convert('RGB')
# Post the tiles right-to-left (3, 2, 1) so tile 1 ends up on the left, then pin all three.
for i in range(3):
    banner.crop((i * 1080, 0, (i + 1) * 1080, 1350)).save(d / f'grid-banner-tile-{i + 1}-of-3.png', optimize=True)

F = root / 'shared' / 'fonts'
def font(name, size):
    try: return ImageFont.truetype(str(F / name), size)
    except Exception: return ImageFont.load_default()
bold, reg, semi = font('inter-latin-700-normal.woff2', 30), font('inter-latin-400-normal.woff2', 28), font('inter-latin-600-normal.woff2', 26)
def circle(img, size, ring=0, ring_col=(219, 224, 230)):
    im = img.convert('RGB').resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size * 4, size * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    m = m.resize((size, size), Image.LANCZOS)
    out = Image.new('RGBA', (size + ring * 2, size + ring * 2), (0, 0, 0, 0))
    if ring: ImageDraw.Draw(out).ellipse((0, 0, size + ring * 2 - 1, size + ring * 2 - 1), fill=ring_col + (255,))
    out.paste(im, (ring, ring), m); return out

W = 1080
cell_w = (W - 4) // 3; cell_h = round(cell_w * 4 / 3)
grid_rows = 4
H = 900 + grid_rows * (cell_h + 2)
pv = Image.new('RGB', (W, H), (255, 255, 255)); dr = ImageDraw.Draw(pv)
dr.text((40, 40), 'ivisionsmartresources.232', fill=(0, 0, 0), font=bold)
av = circle(Image.open(d / 'instagram-profile-1080.png'), 230, 6); pv.paste(av, (40, 110), av)
for x, (n, l) in zip((380, 600, 820), (('9', 'posts'), ('—', 'followers'), ('—', 'following'))):
    dr.text((x, 170), n, fill=(0, 0, 0), font=bold); dr.text((x, 210), l, fill=(0, 0, 0), font=reg)
y = 370
for line, f in (('IVISION Smart Resources', bold), ('Information Technology Company', font('inter-latin-400-normal.woff2', 26)),
                ('Networks · Cybersecurity · Servers · Smart homes · CCTV · IoT', reg),
                ('Hotel software: iVision StaySuite', reg), ('Serving all of Nigeria', reg), ('Free consultation below', reg)):
    dr.text((40, y), line, fill=(115, 115, 115) if 'Company' in line else (0, 0, 0), font=f); y += 40
dr.text((40, y), 'www.i-visionsmart.com', fill=(0, 55, 107), font=semi)
hy = 680
for i, (f, lab) in enumerate((('highlight-1-services', 'Services'), ('highlight-2-projects', 'Projects'), ('highlight-3-staysuite', 'StaySuite'),
                              ('highlight-4-security-tips', 'Security tips'), ('highlight-5-contact', 'Contact'))):
    hl = Image.open(d / f'{f}.png').convert('RGB'); s = hl.width
    hl = hl.crop((0, (hl.height - s) // 2, s, (hl.height + s) // 2))
    c = circle(hl, 130, 5); x = 40 + i * 205; pv.paste(c, (x, hy), c)
    tw = dr.textlength(lab, font=font('inter-latin-400-normal.woff2', 22))
    dr.text((x + 70 - tw / 2, hy + 150), lab, fill=(0, 0, 0), font=font('inter-latin-400-normal.woff2', 22))
first9 = root / 'dist' / 'marketing' / 'social' / 'first-9'
posts = [d / f'grid-banner-tile-{i}-of-3.png' for i in (1, 2, 3)] + sorted(first9.glob('*.png'), reverse=True)
gy = 900
for k, f in enumerate(posts[:grid_rows * 3]):
    im = Image.open(f).convert('RGB')
    tw = round(im.height * 3 / 4); im = im.crop(((im.width - tw) // 2, 0, (im.width + tw) // 2, im.height)).resize((cell_w, cell_h), Image.LANCZOS)
    x = (k % 3) * (cell_w + 2); yy = gy + (k // 3) * (cell_h + 2); pv.paste(im, (x, yy))
pv.save(d / 'PREVIEW-instagram-profile.png')
print('tiles + preview saved')
