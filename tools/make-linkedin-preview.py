"""Previews of the LinkedIn company page and a personal profile with the new banner (not for upload).
Run after: node tools/render.mjs linkedin-page"""
import pathlib
from PIL import Image, ImageDraw, ImageFont
root = pathlib.Path(__file__).resolve().parent.parent
d = root / 'dist' / 'marketing' / 'social' / 'linkedin-page'
F = root / 'shared' / 'fonts'
def font(n, s):
    try: return ImageFont.truetype(str(F / n), s)
    except Exception: return ImageFont.load_default()
B, R = font('inter-latin-700-normal.woff2', 30), font('inter-latin-400-normal.woff2', 22)
def rounded(img, size, radius, border=6):
    im = img.convert('RGB').resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size * 4, size * 4), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size * 4 - 1, size * 4 - 1), radius * 4, fill=255)
    m = m.resize((size, size), Image.LANCZOS)
    out = Image.new('RGBA', (size + border * 2, size + border * 2), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, size + border * 2 - 1, size + border * 2 - 1), radius + border, fill=(255, 255, 255, 255))
    out.paste(im, (border, border), m); return out
W = 1128
# company page: cover 1128x191, logo square overlapping bottom-left
cover = Image.open(d / 'linkedin-company-cover-2256x382.png').convert('RGB').resize((W, 191), Image.LANCZOS)
pg = Image.new('RGB', (W, 191 + 190), (255, 255, 255)); pg.paste(cover, (0, 0))
lg = rounded(Image.open(d / 'linkedin-company-logo-800.png'), 128, 10); pg.paste(lg, (24, 191 - 70), lg)
dr = ImageDraw.Draw(pg)
dr.text((24, 191 + 80), 'IVISION Smart Resources', fill=(0, 0, 0), font=B)
dr.text((24, 191 + 120), 'Networks, cybersecurity, servers, smart homes and IoT, plus iVision StaySuite hotel software.', fill=(60, 60, 60), font=R)
dr.text((24, 191 + 152), 'IT Services and IT Consulting · Kaduna, Nigeria', fill=(110, 110, 110), font=R)
pg.save(d / 'PREVIEW-company-page.png')
# personal profile: banner 1128 wide (scaled), round photo overlapping bottom-left (placeholder)
bh = round(W * 396 / 1584)
ban = Image.open(d / 'linkedin-personal-banner-3168x792.png').convert('RGB').resize((W, bh), Image.LANCZOS)
pp = Image.new('RGB', (W, bh + 190), (255, 255, 255)); pp.paste(ban, (0, 0))
dr = ImageDraw.Draw(pp); s = 152; x0, y0 = 24, bh - 100
dr.ellipse((x0 - 5, y0 - 5, x0 + s + 5, y0 + s + 5), fill=(255, 255, 255)); dr.ellipse((x0, y0, x0 + s, y0 + s), fill=(200, 208, 218))
dr.text((x0 + 42, y0 + 62), 'Photo', fill=(90, 100, 115), font=R)
dr.text((24, bh + 70), 'Hamisu Bashiru', fill=(0, 0, 0), font=B)
dr.text((24, bh + 110), 'CEO / Managing Director at IVISION Smart Resources · Networks, cybersecurity, smart homes, StaySuite', fill=(60, 60, 60), font=R)
pp.save(d / 'PREVIEW-personal-profile.png')
print('previews saved')
