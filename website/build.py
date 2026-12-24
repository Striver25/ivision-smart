#!/usr/bin/env python3
"""Build the IVISION static website.

    python3 website/build.py

Reads   website/src/pages/*.html   (each starts with a metadata comment)
        website/src/layout.html
        website/static/            (copied as-is)
Writes  website/public/            (upload this folder to any web host)

Page metadata block, first thing in each page file:
<!--
title: Page title
description: Meta description (150-160 characters)
path: /services/
nav: services
-->
Inside pages, {{icon:name}} inserts an inline SVG icon from ICONS below.
"""
import json, re, shutil, datetime, pathlib, html

SITE = 'https://www.i-visionsmart.com'
# Google Analytics 4 Measurement ID (e.g. 'G-ABC123XYZ9'). Leave empty to switch analytics off.
GA_ID = ''
# Google Business Profile review link (from Business Profile > Ask for reviews), e.g. 'https://g.page/r/XXXX/review'.
# When set: /review redirects to it, and review buttons appear in the footer and on the contact page.
REVIEW_URL = ''
ROOT = pathlib.Path(__file__).resolve().parent
SRC, STATIC, OUT = ROOT / 'src', ROOT / 'static', ROOT / 'public'

def svg(body, extra=''):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" {extra}>{body}</svg>')

ICONS = {
    'network': svg('<rect x="9" y="2" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="16" y="16" width="6" height="6" rx="1"/><path d="M12 8v4M5 16v-4h14v4"/>'),
    'shield': svg('<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>'),
    'server': svg('<rect x="2" y="2" width="20" height="8" rx="2"/><rect x="2" y="14" width="20" height="8" rx="2"/><path d="M6 6h.01M6 18h.01"/>'),
    'home': svg('<path d="M3 10.5 12 3l9 7.5V21H3z"/><path d="M9 21v-6h6v6"/>'),
    'camera': svg('<path d="M3 7h11l4-3v12l-4-3H3z"/><circle cx="8.5" cy="10" r="2"/><path d="M6 13v5h5"/>'),
    'cpu': svg('<rect x="5" y="5" width="14" height="14" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>'),
    'wifi': svg('<path d="M5 12.5a10 10 0 0 1 14 0M8.5 16a5 5 0 0 1 7 0M2 9a14.5 14.5 0 0 1 20 0"/><path d="M12 20h.01"/>'),
    'lock': svg('<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'),
    'zap': svg('<path d="M13 2 3 14h9l-1 8 10-12h-9z"/>'),
    'cloud': svg('<path d="M17.5 19a4.5 4.5 0 0 0 0-9 6 6 0 0 0-11.7 1.5A4 4 0 0 0 6 19z"/>'),
    'backup': svg('<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l3 3"/>'),
    'doc': svg('<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>'),
    'users': svg('<circle cx="9" cy="8" r="4"/><path d="M2 21v-1a6 6 0 0 1 12 0v1M16 3.5a4 4 0 0 1 0 9M22 21v-1a6 6 0 0 0-4-5.6"/>'),
    'check': svg('<path d="m5 12 5 5L20 7"/>'),
    'arrow': svg('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    'phone': svg('<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>'),
    'mail': svg('<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 6-10 7L2 6"/>'),
    'map': svg('<path d="M12 22s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>'),
    'clock': svg('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
    'globe': svg('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>'),
    'search': svg('<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>'),
    'tool': svg('<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>'),
    'whatsapp': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.7-.8-2-.9-.3-.1-.5-.1-.7.1l-.9 1.2c-.2.2-.3.2-.6.1-.3-.1-1.2-.5-2.3-1.4-.9-.8-1.4-1.7-1.6-2-.2-.3 0-.5.1-.6l.4-.5c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.7-.7 2-1.4.2-.7.2-1.2.2-1.4-.1-.1-.3-.2-.6-.3zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4A9.8 9.8 0 1 1 12 21.8zm8.4-18.2A11.8 11.8 0 0 0 1.7 17.9L0 24l6.3-1.6a11.8 11.8 0 0 0 5.7 1.5c6.5 0 11.8-5.3 11.8-11.8 0-3.2-1.2-6.1-3.4-8.5z"/></svg>',
    'linkedin': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4V21H3zM9.5 9.5h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.2c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4z"/></svg>',
    'instagram': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>',
    'facebook': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 22v-8h2.7l.4-3.2h-3.1V8.8c0-.9.3-1.5 1.6-1.5h1.6V4.4c-.3 0-1.3-.1-2.4-.1-2.4 0-4 1.4-4 4.1v2.4H7.6V14h2.7v8z"/></svg>',
    'linkedin': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4V21H3zM9.5 9.5h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.2c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4z"/></svg>',
    'linkedin': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4V21H3zM9.5 9.5h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.2c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4z"/></svg>',
    'instagram': svg('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>'),
    'menu': svg('<path d="M4 7h16M4 12h16M4 17h16"/>'),
}

BUSINESS_LD = {
    "@context": "https://schema.org",
    "@type": ["LocalBusiness", "ProfessionalService"],
    "@id": SITE + "/#business",
    "name": "IVISION Smart Resources",
    "legalName": "IVISION SMART RESOURCES",
    "url": SITE + "/",
    "logo": SITE + "/assets/img/app-icon-512.png",
    "image": SITE + "/assets/img/og-image.png",
    "description": "Networking, cybersecurity, server administration, smart-home and IoT solutions for homes, businesses and institutions across Nigeria.",
    "telephone": "+2348033885969",
    "email": "info@i-visionsmart.com",
    "address": {"@type": "PostalAddress", "streetAddress": "2 Sokoto Close, Sokoto Road", "addressLocality": "Kaduna",
                "addressRegion": "Kaduna State", "addressCountry": "NG"},
    "areaServed": {"@type": "Country", "name": "Nigeria"},
    "founder": {"@type": "Person", "name": "Hamisu Bashiru", "jobTitle": "CEO / Managing Director"},
    "identifier": {"@type": "PropertyValue", "propertyID": "CAC Business Name Registration", "value": "BN 8903771"},
    "sameAs": ["https://www.facebook.com/profile.php?id=61596993516653", "https://www.instagram.com/ivisionsmartresources.232/", "https://www.linkedin.com/in/i-vision-smart-resources-ba35b3458/"],
    "knowsAbout": ["Computer networking", "Cybersecurity", "Server administration", "Smart home automation", "Internet of Things", "CCTV", "Access control"],
}

NAV = [('/', 'Home', 'home'), ('/services/', 'Services', 'services'), ('/staysuite/', 'StaySuite', 'staysuite'),
       ('/smart-home/', 'Smart home', 'smart-home'), ('/about/', 'About', 'about'), ('/contact/', 'Contact', 'contact')]

CTA = '''<section>
  <div class="wrap">
    <div class="cta">
      <div>
        <h2 class="mb-0">Ready to talk about your project?</h2>
        <p class="mt-2 mb-0">Free initial consultation by phone or WhatsApp. We reply during business hours, usually the same day.</p>
      </div>
      <div class="btn-row">
        <a class="btn btn-primary" href="https://wa.me/2348033885969" rel="noopener">{{icon:whatsapp}} WhatsApp us</a>
        <a class="btn btn-ghost" href="/contact/" style="color:#fff">Send an enquiry</a>
      </div>
    </div>
  </div>
</section>'''

STAR = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg>'
REVIEW_FOOTER = f'<a class="btn btn-ghost review-btn" href="/review" rel="noopener">{STAR} Review us on Google</a>'
REVIEW_BLOCK = f'''<div class="panel mt-2 review-box"><h3>Happy with our work?</h3>
        <p class="muted">A short Google review helps other homes and businesses find a partner they can trust. It takes under a minute.</p>
        <a class="btn btn-primary" href="/review" rel="noopener">{STAR} Review us on Google</a></div>'''

def page_hero(crumb, eyebrow, title, lead):
    return f'''<section class="hero page-hero"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / {crumb}</nav>
  <span class="eyebrow">{eyebrow}</span><h1>{title}</h1><p class="lead">{lead}</p>
</div></section>'''

def render_icons(s):
    return re.sub(r'\{\{icon:([a-z-]+)\}\}', lambda m: ICONS[m.group(1)], s)

def parse(page):
    raw = page.read_text(encoding='utf-8')
    m = re.match(r'\s*<!--(.*?)-->\s*', raw, re.S)
    meta = {}
    for line in m.group(1).strip().splitlines():
        k, _, v = line.partition(':'); meta[k.strip()] = v.strip()
    return meta, raw[m.end():]

def build():
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(STATIC, OUT)
    layout = (SRC / 'layout.html').read_text(encoding='utf-8')
    today = datetime.date.today().isoformat()
    urls = []
    for page in sorted((SRC / 'pages').glob('*.html')):
        meta, body = parse(page)
        path = meta['path']
        if meta.get('hero_title'):
            body = page_hero(meta.get('crumb', meta['title']), meta.get('hero_eyebrow', ''), meta['hero_title'], meta.get('hero_lead', '')) + '\n' + body
        body = body.replace('{{cta}}', CTA)
        nav_html = ''.join(
            ('<a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if meta.get('nav') == key else '', label)) for href, label, key in NAV)
        ld = [BUSINESS_LD]
        if meta.get('service'):
            ld.append({"@context": "https://schema.org", "@type": "Service", "name": meta['service'], "serviceType": meta['service'],
                       "provider": {"@id": SITE + "/#business"}, "areaServed": "Nigeria", "url": SITE + path,
                       "description": meta['description']})
        if meta.get('software'):
            ld.append({"@context": "https://schema.org", "@type": "SoftwareApplication", "name": meta['software'],
                       "applicationCategory": "BusinessApplication", "applicationSubCategory": "Hotel property management system",
                       "operatingSystem": "Web browser; on-premises server", "url": SITE + path, "description": meta['description'],
                       "inLanguage": "en-NG", "countriesSupported": "NG",
                       "publisher": {"@id": SITE + "/#business"}, "provider": {"@id": SITE + "/#business"}})
        if path != '/':
            crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                      {"@type": "ListItem", "position": 2, "name": re.sub('<[^>]+>', '', meta.get('crumb', meta['title'])).split('/')[-1].strip(), "item": SITE + path}]
            ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs})
        faq = re.findall(r'<details><summary>(.*?)</summary>\s*<p>(.*?)</p></details>', body, re.S)
        if faq:
            ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": html.unescape(re.sub('<[^>]+>', '', q)),
                 "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub('<[^>]+>', '', a))}} for q, a in faq]})
        full_title = meta['title'] if path == '/' else f"{meta['title']} | IVISION Smart Resources"
        out = (layout.replace('{{title}}', html.escape(full_title))
               .replace('{{description}}', html.escape(meta['description']))
               .replace('{{canonical}}', SITE + path)
               .replace('{{nav}}', nav_html)
               .replace('{{jsonld}}', '\n'.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld))
               .replace('{{robots}}', meta.get('robots', 'index,follow'))
               .replace('{{ga}}', GA_ID)

               .replace('{{analytics}}', '<script src="/assets/js/analytics.js" defer></script>' if GA_ID else '')
               .replace('{{extra_head}}', f'<link rel="stylesheet" href="{meta["css"]}">' if meta.get('css') else '')
               .replace('{{content}}', body))
        out = (out.replace('{{review_footer}}', REVIEW_FOOTER if REVIEW_URL else '')
                  .replace('{{review_block}}', REVIEW_BLOCK if REVIEW_URL else ''))
        out = render_icons(out)
        dest = OUT / path.strip('/') / 'index.html' if path.endswith('/') else OUT / path.lstrip('/')
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(out, encoding='utf-8')
        if meta.get('robots', '').startswith('noindex') is False:
            urls.append((path, meta.get('priority', '0.7')))
        print('built', path)
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f'  <url><loc>{SITE}{p}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>' for p, pr in urls]
    sm.append('</urlset>')
    (OUT / 'sitemap.xml').write_text('\n'.join(sm) + '\n', encoding='utf-8')
    if REVIEW_URL:
        rd = OUT / '_redirects'
        rd.write_text((rd.read_text() if rd.exists() else '') + f'/review {REVIEW_URL} 302\n/review/ {REVIEW_URL} 302\n', encoding='utf-8')
        # Fallback that works on any host: a tiny page that forwards to the review form
        (OUT / 'review').mkdir(exist_ok=True)
        (OUT / 'review' / 'index.html').write_text(f'''<!doctype html><html lang="en-NG"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>Review IVISION Smart Resources on Google</title><meta http-equiv="refresh" content="0;url={html.escape(REVIEW_URL)}">
<link rel="stylesheet" href="/assets/css/site.css"></head><body><main class="wrap" style="padding:64px 16px">
<h1 style="font-size:1.6rem">Taking you to Google reviews…</h1>
<p><a class="btn btn-primary" href="{html.escape(REVIEW_URL)}">Open the review form</a></p></main></body></html>''', encoding='utf-8')
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n', encoding='utf-8')
    print('sitemap', len(urls), 'urls')

if __name__ == '__main__':
    build()
