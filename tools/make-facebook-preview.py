"""Shows how the Facebook cover and profile picture look on a computer and a phone (preview images, not for upload).
Run after: node tools/render.mjs facebook-page"""
import pathlib
from PIL import Image, ImageDraw, ImageFont
root = pathlib.Path(__file__).resolve().parent.parent
d = root / 'dist' / 'marketing' / 'social' / 'facebook-page'
cover = Image.open(d / 'facebook-cover-1640x924.png').convert('RGB')
prof = Image.open(d / 'facebook-profile-1080.png').convert('RGB')
font = root / 'shared' / 'fonts'
def circle(img, size, ring=6):
    im = img.resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size * 4, size * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    m = m.resize((size, size), Image.LANCZOS)
    out = Image.new('RGBA', (size + ring * 2, size + ring * 2), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, size + ring * 2 - 1, size + ring * 2 - 1), fill=(255, 255, 255, 255))
    out.paste(im, (ring, ring), m); return out
try:
    bold = ImageFont.truetype(str(font / 'poppins-latin-700-normal.woff2'), 30)
except Exception:
    bold = ImageFont.load_default()
# Computer: cover shown 1640x624 (middle band), profile overlapping bottom-left
W = 1640
desk = Image.new('RGB', (W, 624 + 230), (240, 242, 245))
desk.paste(cover.crop((0, 150, 1640, 774)), (0, 0))
pc = circle(prof, 330, 8); desk.paste(pc, (60, 624 - 170), pc)
ImageDraw.Draw(desk).text((440, 640), 'IVISION Smart Resources', fill=(5, 5, 5), font=bold)
ImageDraw.Draw(desk).text((440, 690), 'Information Technology Company', fill=(101, 103, 107), font=bold.font_variant(size=22) if hasattr(bold, 'font_variant') else bold)
desk.save(d / 'PREVIEW-computer.png')
# Phone: cover 16:9, profile centred-left under it
pw = 828
ph = Image.new('RGB', (pw, 466 + 330), (240, 242, 245))
ph.paste(cover.resize((pw, 466), Image.LANCZOS), (0, 0))
pp = circle(prof, 250, 7); ph.paste(pp, (30, 466 - 130), pp)
ImageDraw.Draw(ph).text((30, 466 + 140), 'IVISION Smart Resources', fill=(5, 5, 5), font=bold)
ph.save(d / 'PREVIEW-phone.png')
print('previews saved')
