"""Builds the social media setup kit: 4:5 versions of the first nine posts, the PDF guide, a copy-paste bios file
and one folder of images per platform, zipped.
Run: node tools/render.mjs social && python3 tools/make-social-kit.py && node tools/render.mjs setup-kit && python3 tools/make-social-kit.py --zip"""
import pathlib, shutil, sys, zipfile
from PIL import Image

root = pathlib.Path(__file__).resolve().parent.parent
social = root / 'dist' / 'marketing' / 'social'
first9 = social / 'first-9'
NAVY, WHITE = (10, 27, 52), (255, 255, 255)

# posting order -> source post (light background posts get white padding)
ORDER = ['post-09-staysuite-offline', 'post-06-how-we-work', 'post-02-wifi-deadzones', 'post-04-smart-home-local',
         'post-03-security-quick-wins', 'post-05-internet-failover', 'post-07-services-portrait-1080x1350',
         'post-01-brand-intro', 'post-08-staysuite-launch']
LIGHT = {'post-04-smart-home-local'}

def make_first9():
    first9.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(ORDER, 1):
        im = Image.open(social / f'{name}.png').convert('RGB')
        if im.size != (1080, 1350):  # pad square posts to Instagram's 4:5 portrait size
            canvas = Image.new('RGB', (1080, 1350), WHITE if name in LIGHT else NAVY)
            canvas.paste(im, (0, 135))
            im = canvas
        short = name.replace('-portrait-1080x1350', '-portrait')
        im.save(first9 / f'{i:02d}-{short}.png', optimize=True)
    print('first-9 ready')

BIOS = '''IVISION SMART RESOURCES · BIOS TO COPY AND PASTE
================================================

DISPLAY NAME (all platforms)
IVISION Smart Resources

INSTAGRAM BIO (142/150)
Networks · Cybersecurity · Servers · Smart homes · CCTV · IoT
Hotel software: iVision StaySuite
Serving all of Nigeria
Free consultation below

INSTAGRAM LINKS
https://www.i-visionsmart.com
https://www.i-visionsmart.com/staysuite

FACEBOOK INTRO (99/101)
Networks, cybersecurity, servers, smart homes, CCTV and IoT across Nigeria. Built right, supported.

FACEBOOK MESSENGER INSTANT REPLY
Thank you for contacting IVISION Smart Resources. Please tell us your name, location and what you need. For a faster reply, WhatsApp us on 0803 388 5969.

LINKEDIN TAGLINE (109/120)
Networks, cybersecurity, servers, smart homes and IoT, plus iVision StaySuite hotel software. Across Nigeria.

LINKEDIN ABOUT (also YouTube description)
IVISION Smart Resources designs, installs, secures and supports the technology that homes, businesses and institutions across Nigeria depend on: networks and Wi-Fi, cybersecurity, servers and cloud, CCTV and access control, smart homes and IoT monitoring.

We survey before we quote, give itemised prices, build to recognised standards (TIA cabling, IEEE Wi-Fi, NIST Cybersecurity Framework 2.0) and hand over full documentation and passwords, so clients own their systems.

We also make iVision StaySuite, hotel management software built in Nigeria: bookings, front desk, housekeeping, restaurants, stores, payroll and accounts in one system, running on the hotel's own server so it keeps working offline.

CAC-registered business name BN 8903771. Free initial consultation: 0803 388 5969 · info@i-visionsmart.com

LINKEDIN SPECIALITIES
Network installation, Wi-Fi, Structured cabling, Cybersecurity, Server administration, Microsoft 365, Backup and disaster recovery, CCTV, Access control, Smart home, IoT, Hotel management software

WHATSAPP BUSINESS ABOUT (124/139)
Networks · Cybersecurity · Servers · Smart homes · CCTV · IoT · StaySuite hotel software. Across Nigeria. Free consultation.

WHATSAPP GREETING MESSAGE
Thank you for contacting IVISION Smart Resources. Please send your name, location and what you need, and we'll reply within business hours.

WHATSAPP AWAY MESSAGE
Thank you for your message. We're currently closed and will reply first thing during business hours. For a security emergency, call 0803 388 5969.

WHATSAPP QUICK REPLIES
/survey    We'd be happy to visit and assess your site. Which day and time suit you this week, and what is the address?
/wifi      Our Wi-Fi health check tests coverage room by room and gives you a written fix list. How many floors or rooms?
/cctv      How many entrances and areas do you want covered, and do you need phone viewing?
/staysuite iVision StaySuite runs the whole hotel in one system. See i-visionsmart.com/staysuite. Can we book a 30-minute demo with your room types?
/location  We're at 2 Sokoto Close, Sokoto Road, Kaduna, and work across Nigeria.

TIKTOK BIO (78/80)
Networks · Security · Smart homes · CCTV
Across Nigeria · WhatsApp 08033885969

X (TWITTER) BIO (150/160)
Networks, cybersecurity, servers, smart homes, CCTV & IoT across Nigeria. Makers of iVision StaySuite hotel software. Free consultation: 0803 388 5969
'''

PLATFORMS = {
    'Instagram': ['story-01-free-consultation.png', 'story-02-been-hacked.png', 'story-03-staysuite-demo.png'],
    'Facebook': ['facebook-cover-1640x624.png'],
    'LinkedIn': ['linkedin-cover-1128x191.png'],
    'WhatsApp-Business': [],
    'TikTok': [],
    'X-Twitter': ['x-header-1500x500.png'],
    'YouTube': ['youtube-banner-2560x1440.png'],
    'Google-Business-Profile': ['google-business-post-1200x900.png'],
}

def make_zip():
    NAME = 'IVISION-Social-Media-Setup-Kit'
    out = root / 'release' / 'social-kit'
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copy(root / 'dist' / 'marketing' / 'IVISION-Social-Media-Setup-Kit.pdf', out / '00-IVISION-Social-Media-Setup-Kit.pdf')
    (out / 'bios-copy-paste.txt').write_text(BIOS, encoding='utf-8')
    shutil.copy(root / 'dist' / 'brand' / 'png' / 'avatar-navy-1080.png', out / 'profile-photo-1080.png')
    shutil.copytree(first9, out / 'first-9-posts')
    for plat, files in PLATFORMS.items():
        d = out / plat
        d.mkdir()
        shutil.copy(root / 'dist' / 'brand' / 'png' / 'avatar-navy-1080.png', d / 'profile-photo-1080.png')
        for f in files:
            shutil.copy(social / f, d / f)
    z = root / 'release' / f'{NAME}.zip'
    if z.exists():
        z.unlink()
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(out.rglob('*')):
            if f.is_file():
                zf.write(f, f'{NAME}/{f.relative_to(out)}')
    print('zip', z, round(z.stat().st_size / 1e6, 1), 'MB')

if __name__ == '__main__':
    make_zip() if '--zip' in sys.argv else make_first9()
