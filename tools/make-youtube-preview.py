"""Shows how the YouTube banner looks on TV, computer and phone (preview only). Run after: node tools/render.mjs youtube-channel"""
import pathlib
from PIL import Image, ImageDraw, ImageFont
root = pathlib.Path(__file__).resolve().parent.parent
d = root / 'dist' / 'marketing' / 'social' / 'youtube-channel'
F = root / 'shared' / 'fonts'
def font(n, s):
    try: return ImageFont.truetype(str(F / n), s)
    except Exception: return ImageFont.load_default()
B, R, L = font('inter-latin-700-normal.woff2', 30), font('inter-latin-400-normal.woff2', 22), font('inter-latin-600-normal.woff2', 26)
ban = Image.open(d / 'youtube-banner-2560x1440.png').convert('RGB')
prof = Image.open(d / 'youtube-profile-800.png').convert('RGB')
def circle(img, s):
    im = img.resize((s, s), Image.LANCZOS); m = Image.new('L', (s * 4, s * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=255); return im, m.resize((s, s), Image.LANCZOS)
W = 1280; GAP = 50
tv = ban.resize((W, 720), Image.LANCZOS)
desk_strip = ban.crop((0, 508, 2560, 931)).resize((W, round(423 * W / 2560)), Image.LANCZOS)
desk = Image.new('RGB', (W, desk_strip.height + 200), (255, 255, 255)); desk.paste(desk_strip, (0, 0))
pi, pm = circle(prof, 140); desk.paste(pi, (30, desk_strip.height + 30), pm); dd = ImageDraw.Draw(desk)
dd.text((200, desk_strip.height + 50), 'IVISION Smart Resources', fill=(15, 15, 15), font=B)
dd.text((200, desk_strip.height + 96), 'IT services across Nigeria', fill=(96, 96, 96), font=R)
pw = 560; ps = ban.crop((507, 508, 2053, 931)).resize((pw, round(423 * pw / 1546)), Image.LANCZOS)
ph = Image.new('RGB', (pw, ps.height + 210), (255, 255, 255)); ph.paste(ps, (0, 0))
pi, pm = circle(prof, 110); ph.paste(pi, (20, ps.height + 24), pm); pd = ImageDraw.Draw(ph)
pd.text((150, ps.height + 50), 'IVISION Smart Resources', fill=(15, 15, 15), font=font('inter-latin-700-normal.woff2', 26))
H = 60 + tv.height + GAP + 60 + desk.height + GAP + 60 + ph.height + 30
out = Image.new('RGB', (W + 60, H), (229, 233, 238)); od = ImageDraw.Draw(out); y = 20
for label, im in (('On a TV (whole banner)', tv), ('On a computer', desk), ('On a phone', ph)):
    od.text((30, y), label, fill=(10, 27, 52), font=L); y += 44; out.paste(im, (30, y)); y += im.height + GAP
out.save(d / 'PREVIEW-youtube-channel.png'); print('preview saved')
