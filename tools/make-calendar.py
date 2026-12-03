"""Builds the 90-day content calendar as CSV (for Sheets/Excel) and as a printable HTML page.
Run: python3 tools/make-calendar.py   then   node tools/render.mjs calendar
"""
import csv, datetime, html, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
start = datetime.date(2026, 12, 7)  # Monday
TAGS = '#Nigeria #IVISION'

# (pillar, topic, caption, visual, CTA, extra hashtags)
POSTS = [
 ('Offer', 'Brand introduction', "Meet IVISION Smart Resources. We design, secure and support the networks, servers, CCTV and smart-home systems that homes and businesses across Nigeria rely on. One partner for the whole connected system, done properly and documented.", 'post-01-brand-intro.png', 'WhatsApp 0803 388 5969 for a free consultation', '#ITSupport #Networking'),
 ('Teach', 'Why Wi-Fi dies in some rooms', "Strong Wi-Fi in the parlour, nothing in the bedroom? Thick walls, distance and one router trying to cover three floors are the usual causes. The fix is planned access points, not a bigger router. Comment WIFI and we'll share a free placement guide.", 'post-02-wifi-deadzones.png', 'Book a Wi-Fi health check', '#WiFi #HomeNetwork'),
 ('Show', 'Behind the scenes: tidy network cabinet', "Before and after: a messy cabinet becomes a labelled, tested, documented network. Tidy cabling isn't just about looks. It makes faults faster to find and changes cheaper to make.", 'Photo pair from a real job (with client permission)', 'Ask us about a network health check', '#StructuredCabling'),
 ('Teach', '5 security quick wins', "Five things every business can do this week to block most cyber attacks: two-step verification, change default passwords, separate guest Wi-Fi, keep an offline backup, and call to confirm before paying new bank details. Save this post.", 'post-03-security-quick-wins.png', 'Save and share with your team', '#Cybersecurity #SmallBusiness'),
 ('Teach', 'Festive season scam alert', "Scam season is here. Watch for fake delivery messages, 'urgent' bank alerts and too-good-to-be-true promos. Never share OTPs or PINs. If in doubt, call the company on a number you already trust.", 'Carousel: 4 scam examples (redacted)', 'Share with family', '#ScamAlert #StaySafeOnline'),
 ('Offer', 'Internet failover for businesses', "When your internet drops, does your business stop? A second provider with automatic failover keeps POS, calls and email working. We design it for offices, pharmacies, supermarkets and clinics.", 'post-05-internet-failover.png', 'Ask about dual-internet setup', '#BusinessContinuity'),
 ('Teach', 'Travelling for the holidays? Secure your home', "Travelling for Christmas? Check your CCTV is recording, phone viewing works, motion alerts are on, and outdoor lights are on a schedule. Test it before you leave, not after.", 'Checklist carousel', 'Need a quick CCTV check before you travel? WhatsApp us', '#HomeSecurity #CCTV'),
 ('Show', 'How we work', "Survey before we quote. Written design and itemised price. Neat installation, fully tested. Documents and passwords handed to you. That's how every IVISION job is done.", 'post-06-how-we-work.png', 'Book your free site consultation', '#QualityWork'),
 ('Prove', 'Merry Christmas', "Merry Christmas from all of us at IVISION Smart Resources. Thank you to every client and partner who trusted us this year. Wishing you peace, joy and a fast connection to your loved ones.", 'Branded greeting card (navy with logo)', 'None (greeting only)', '#MerryChristmas'),
 ('Teach', 'Back up before the new year', "Your phone and laptop hold years of photos and documents. Before the year ends, follow the 3-2-1 rule: 3 copies, 2 different places, 1 kept offline. We set this up automatically for businesses.", 'Graphic: 3-2-1 backup rule', 'Ask us about automatic backups', '#Backup #DataProtection'),
 ('Teach', 'Smart home that works without internet', "A smart home should not stop working when the internet does. We design local-first: lights, locks, scenes and cameras keep running on your inverter, even offline.", 'post-04-smart-home-local.png', 'Plan your smart home', '#SmartHome #HomeAutomation'),
 ('Prove', 'Happy New Year', "Happy New Year from IVISION Smart Resources. This year, let's build it right and keep it secure. Here's to connected, secure and supported homes and businesses across Nigeria.", 'Branded new year card', 'Free consultation in January', '#HappyNewYear'),
 ('Teach', 'Router password myth', "Myth: 'Nobody will guess my router password.' Reality: many routers and cameras still use factory passwords listed online. Change the admin password, not just the Wi-Fi one.", 'Myth vs fact graphic', 'Need help? WhatsApp us', '#CyberAwareness'),
 ('Show', 'Ceiling access point install (Reel)', "15 seconds: from bare ceiling to seamless Wi-Fi. Ceiling access points spread coverage evenly and let your phone roam without dropping calls.", 'Reel: install time-lapse', 'Book a Wi-Fi survey', '#WiFi #Installation'),
 ('Offer', 'Free site consultation', "Starting a new office, school or home project this year? Get a free consultation. We'll advise on network, CCTV, power backup and smart features before you spend a kobo.", 'story-01-free-consultation.png', 'WhatsApp 0803 388 5969', '#Construction #BuildingInNigeria'),
 ('Teach', 'Payment diversion fraud', "One of the costliest scams for businesses: a fake email says a supplier changed bank details. Always confirm by phone on a known number before changing payment details.", 'Simple warning graphic', 'Share with your accounts team', '#FraudPrevention #BEC'),
 ('Teach', 'Building? Pre-wire now', "Building or renovating? Running network cables and smart-home back-boxes before plastering costs a fraction of retrofitting. Talk to us at the drawing stage.", 'Photo: conduits in a wall during construction', 'Send us your floor plan', '#BuildingInNigeria #SmartHome'),
 ('Offer', 'Introducing iVision StaySuite', 'Introducing iVision StaySuite: hotel management software made in Nigeria. Bookings, front desk, housekeeping, restaurants, stores, payroll and accounts in one system, priced in naira and running on your own server. See it at i-visionsmart.com/staysuite', 'post-08-staysuite-launch.png', 'Book a 30-minute demo on WhatsApp', '#HotelSoftware #Hospitality'),
 ('Teach', 'UPS for your router and CCTV', "Short power cuts can corrupt CCTV hard disks and reset routers. A correctly sized UPS keeps them running and protects your recordings. Here's how to choose one.", 'Carousel: UPS sizing basics', 'Ask us to size yours', '#PowerBackup #CCTV'),
 ('Prove', 'Client review', "\"[Client quote, used with written permission]\" Thank you, [client name or sector], for trusting IVISION with your [project].", 'Review card template with stars', 'Read more reviews on Google', '#ClientReview'),
 ('Teach', 'Guest Wi-Fi done right', "Visitors on the same network as your accounts PC and CCTV? That's a risk. A separate guest network keeps them online and your business systems private.", 'Diagram: guest vs staff network', 'Ask for a network health check', '#NetworkSecurity'),
 ('Teach', 'Data Privacy Day (28 January)', "This Thursday, 28 January, is Data Privacy Day. If your business collects customer names and phone numbers, the Nigeria Data Protection Act 2023 applies to you. Start with three steps: know what you collect, protect it, and only keep what you need.", 'Graphic: 3 steps', 'Ask us about data-protection security', '#DataPrivacyDay #NDPA'),
 ('Offer', 'Business security check', "Not sure how exposed your business is? Our business security check reviews passwords, router, Wi-Fi, backups and email settings, and gives you a clear fix list.", 'Offer graphic', 'Book your security check', '#Cybersecurity #SME'),
 ('Show', 'CCTV placement for identification', "Cameras that only show the top of heads are useless after an incident. We place cameras to identify faces and plates at gates and entrances, with night vision that works.", 'Side-by-side: poor vs good placement', 'Get a CCTV assessment', '#CCTV #Security'),
 ('Teach', 'Phishing: spot the signs', "Urgent tone, unknown sender, strange link, request for login or payment. Pause before you click. Hover to check links. When in doubt, call.", 'Carousel: annotated phishing email', 'Share with your team', '#Phishing #CyberAwareness'),
 ('Teach', 'Safer Internet Day (9 February)', "Next Tuesday, 9 February, is Safer Internet Day. Parents: turn on content filters on the home router, set screen-time rules and talk to your children about what they share online.", 'Family-safe internet checklist', 'We set up family filtering', '#SaferInternetDay'),
 ('Show', 'Smart home scene demo (Reel)', "One tap 'Good night': gate locked, outside lights on, AC set, cameras armed. That's a smart home that makes life easier.", 'Reel: phone tapping scene, lights responding', 'Plan your smart home', '#SmartHome'),
 ('Prove', 'Standards we follow', "We build to recognised standards: TIA cabling, IEEE Wi-Fi and PoE, NIST Cybersecurity Framework 2.0. That means your system performs as promised and any qualified engineer can support it.", 'Standards chips graphic', 'See our process on the website', '#Standards #Quality'),
 ('Teach', 'Hotels: keep working when the internet drops', 'If your hotel software lives only in the cloud, the front desk stops when the internet does. StaySuite runs on a server inside the hotel, so check-ins, tills, kitchen screens and printers keep going, with backups copied off site every night.', 'post-09-staysuite-offline.png', 'Ask for a StaySuite demo', '#HotelSoftware #HotelManagement'),
 ('Teach', 'Energy monitoring saves diesel', "Do you know how much your generator, inverter and solar really deliver? IoT energy monitoring shows usage per circuit and helps you cut diesel costs.", 'Dashboard mock-up graphic', 'Ask about energy monitoring', '#Solar #IoT #Energy'),
 ('Offer', 'What we do (services overview)', "Networking and Wi-Fi. Cybersecurity. Servers and cloud. Smart homes. CCTV and access control. IoT monitoring. One accountable partner for all of it.", 'post-07-services-portrait-1080x1350.png', 'WhatsApp 0803 388 5969', '#ITServices'),
 ('Show', 'Case study: [project]', "Case study: [sector] in [area]. Challenge: [problem]. Solution: [what we did]. Result: [outcome agreed with client]. Full story on our website.", 'Before/after photos with permission', 'Read the case study', '#CaseStudy'),
 ('Show', 'StaySuite: every department on the same page', "A drink charged at the bar lands on the guest's bill, the stock it used leaves the store, and the day's figures reach the accounts after the night audit. Nobody types the same thing twice. That's iVision StaySuite.", 'story-03-staysuite-demo.png + room-map screenshot', 'See StaySuite at i-visionsmart.com/staysuite', '#HotelSoftware #Hospitality'),
 ('Teach', 'Access control for offices', "Keys get copied. Cards and fingerprints can be revoked in seconds and leave an audit trail. Here's how modern access control works.", 'Carousel: access control basics', 'Get an access control quote', '#AccessControl'),
 ('Show', 'StaySuite guest app (Reel)', 'Guests scan a QR code: no app to download. Room service, the Wi-Fi code, spa bookings, their live bill and a 24-hour concierge, all on their phone. Part of iVision StaySuite.', 'Reel: phone screen recording of the StaySuite guest app (demo hotel)', 'Book a StaySuite demo', '#GuestExperience #HotelSoftware'),
 ('Offer', 'Managed support plans', "Predictable support, predictable cost. Our managed plans include monitoring, patching, backups and agreed response times, so problems are fixed before they stop your work.", 'Support plans graphic', 'Ask for a monthly quote', '#ManagedIT'),
 ('Teach', 'Think you have been hacked?', "If you think you've been hacked: unplug the device from the network (don't switch it off), don't pay or reply to the attacker, and call IVISION immediately on 0803 388 5969.", 'story-02-been-hacked.png', 'Save our number', '#IncidentResponse'),
 ('Offer', 'Book a StaySuite demo', 'Hotel owners and managers: see iVision StaySuite running with your own room types and prices. 30 minutes, online or at your property. WhatsApp 0803 388 5969.', 'story-03-staysuite-demo.png', 'WhatsApp 0803 388 5969', '#HotelSoftware #Nigeria'),
 ('Prove', 'Quarter recap', "Three months of building it right. Thank you, Nigeria. Here's what we've learned and what's coming next.", 'Collage of the quarter (with permission)', 'Follow for more tips', '#ThankYou'),
]

rows = []
d = start
for i, p in enumerate(POSTS):
    week, slot = divmod(i, 3)
    date = start + datetime.timedelta(days=week * 7 + (0, 2, 4)[slot])
    pillar, topic, cap, visual, cta, tags = p
    b2b = 'StaySuite' in topic or 'Hotels' in topic
    platforms = 'Facebook, Instagram, WhatsApp Status' + (', LinkedIn' if b2b or (pillar in ('Teach', 'Prove') and slot != 2) else '')
    rows.append({'Week': week + 1, 'Date': date.isoformat(), 'Day': date.strftime('%a'), 'Pillar': pillar, 'Topic': topic,
                 'Platforms': platforms, 'Caption': cap, 'Visual': visual, 'Call to action': cta, 'Hashtags': f'{tags} {TAGS}', 'Status': 'Planned'})

out = root / 'marketing'
with open(out / 'content-calendar.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('csv rows', len(rows), rows[0]['Date'], '->', rows[-1]['Date'])

pc = {'Teach': '#0A62C4', 'Show': '#0A1B34', 'Prove': '#4A5A72', 'Offer': '#B8470A'}
pages = []
per = 8
for k in range(0, len(rows), per):
    trs = ''.join(
        f'<tr><td><b>{html.escape(r["Day"])} {datetime.date.fromisoformat(r["Date"]).strftime("%d %b")}</b><br><span class="xs muted">Week {r["Week"]}</span></td>'
        f'<td><span class="tag" style="background:{pc[r["Pillar"]]}">{r["Pillar"]}</span><br><b style="color:var(--ink)">{html.escape(r["Topic"])}</b><br><span class="xs muted">{html.escape(r["Platforms"])}</span></td>'
        f'<td class="cap">{html.escape(r["Caption"])}<br><span class="xs" style="color:var(--link)">{html.escape(r["Hashtags"])}</span></td>'
        f'<td class="xs">{html.escape(r["Visual"])}<br><b style="color:var(--spark-ink)">CTA:</b> {html.escape(r["Call to action"])}</td></tr>'
        for r in rows[k:k + per])
    pages.append(f'<section class="page" data-sec="Content calendar"><div class="eyebrow">Posts {k+1}–{min(k+per,len(rows))} of {len(rows)}</div>'
                 f'<table class="t cal"><tr><th style="width:22mm">Date</th><th style="width:42mm">Topic</th><th>Caption</th><th style="width:38mm">Visual and CTA</th></tr>{trs}</table></section>')

intro = '''<section class="page" data-sec="Content calendar">
<div class="eyebrow">Content calendar · 7 December 2026 – 5 March 2027</div>
<h1>90 days of ready-to-post content</h1>
<p class="lead">39 posts on Monday, Wednesday and Friday, following the 4-1-1 mix of helpful, proof and offer content. Captions are ready to copy; adjust details to real jobs.</p>
<div class="grid g4" style="gap:3mm">
<div class="card mist"><h3 style="color:#0A62C4">Teach</h3><p>Tips, myths, scam alerts. Builds trust and shares.</p></div>
<div class="card mist"><h3>Show</h3><p>Real installs and process. Proves competence.</p></div>
<div class="card mist"><h3 style="color:#4A5A72">Prove</h3><p>Reviews, standards, thanks. Builds credibility.</p></div>
<div class="card mist"><h3 style="color:#B8470A">Offer</h3><p>Consultations and checks. Generates enquiries.</p></div>
</div>
<h2>How to use this calendar</h2>
<ul class="ticks">
<li>Import <b>content-calendar.csv</b> into Google Sheets; update the Status column (Planned, Designed, Scheduled, Posted).</li>
<li>Schedule Facebook and Instagram posts in <b>Meta Business Suite</b>; post LinkedIn items from the company page and reshare from the CEO's profile.</li>
<li>Ready-made graphics are in <b>marketing/social</b>; for photo posts, use your own job photos with client permission.</li>
<li>Replace anything in [square brackets] with real, approved details before posting. Never invent reviews or results.</li>
<li>Reply to every comment and message within one business hour.</li>
<li>Every Friday, note the best-performing post in the lead sheet and make more like it.</li>
</ul>
<h2>Daily WhatsApp Status ideas</h2>
<div class="grid g2"><ul class="dots"><li>Today's job (no client details)</li><li>A one-line tip</li><li>Tools and equipment that just arrived</li></ul>
<ul class="dots"><li>Repost this week's feed graphic</li><li>A client thank-you (with permission)</li><li>"We're in [area] today; need a quick check?"</li></ul></div>
</section>'''

doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>IVISION Content Calendar</title>
<link rel="stylesheet" href="../shared/print.css">
<style>table.cal td{{font-size:8pt;line-height:1.45}} .cap{{color:var(--ink)!important}} .tag{{display:inline-block;color:#fff;font:600 6.5pt var(--font-body);letter-spacing:.1em;text-transform:uppercase;padding:.6mm 2mm;border-radius:99px;margin-bottom:1mm}}</style>
</head><body data-root="../" data-foot="Content calendar">{intro}{"".join(pages)}<script src="../shared/doc.js"></script></body></html>'''
(out / 'content-calendar.html').write_text(doc, encoding='utf-8')
print('html pages', len(pages) + 1)
