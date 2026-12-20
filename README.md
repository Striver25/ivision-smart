# IVISION Smart Resources — Brand, Profile, Stationery, Website & Marketing

Everything for **IVISION SMART RESOURCES** (CAC BN 8903771, Nigeria) in one place: the brand identity, company profile, print stationery, the website for **www.i-visionsmart.com**, and the digital marketing kit.

## Ready-to-use files (`dist/`)

| Folder | What's inside |
|---|---|
| `dist/brand/` | **Brand Guidelines** (13-page PDF, including the iVision StaySuite product brand) and `png/` logo exports: transparent logos, avatars, app icons and favicons |
| `dist/profile/` | **Company Profile 2026** (30-page A4 PDF, including iVision StaySuite on pages 19–20) |
| `dist/stationery/` | Print-ready PDFs: letterhead, invoice, quotation, A5 receipt, DL compliment slip, business cards (CEO + GM, with 3 mm bleed), **iVision StaySuite business cards** and staff ID cards (CR80) |
| `dist/stationery/word/` | **Editable Word versions** of the stationery: letterhead, invoice, quotation, receipt, compliment slip, business cards and staff ID cards, plus **StaySuite business cards**, a **StaySuite letterhead** (with a sample demo-invitation letter) and a **StaySuite quotation** (with StaySuite items pre-filled). They use Arial, the brand fallback font. |
| `dist/marketing/` | **Digital Marketing Strategy** (PDF), **90-day Content Calendar** (PDF), **SEO and Google Setup Guide** (PDF) and `social/` graphics (posts, stories, Facebook/LinkedIn covers, Google post, link-preview image) |

Also:
- `brand/logo/*.svg`: master vector logos. Give printers and sign-makers SVG or PDF only.
- `marketing/content-calendar.csv`: import it into Google Sheets to track posting.
- `marketing/email-signature.html`: copy-paste signatures for Gmail and Outlook.
- `marketing/social-media-setup-kit.html` → `dist/marketing/IVISION-Social-Media-Setup-Kit.pdf`: step-by-step setup for Instagram, Facebook, LinkedIn, WhatsApp Business, TikTok, X and YouTube (handles, bios, settings, first nine posts and captions). Run `python3 tools/make-social-kit.py --zip` to build the kit ZIP with images sorted by platform.
- `marketing/staysuite-pack/`: the original **iVision StaySuite** marketing pack (logos, screenshots, website copy). The product page is live at https://www.i-visionsmart.com/staysuite/.
- `website/public/`: the finished website, ready to upload.

## For the printing press

`python3 tools/make-print-pack.py` builds `release/IVISION-Print-Pack-CorelDRAW-JPEG.zip`. For every stationery item it contains CorelDRAW-ready vector files (PDF, EPS and SVG; CorelDRAW opens or imports all three), 300 dpi JPEGs, the fonts, vector logos and a spec sheet for the printer with sizes, bleed, paper and CMYK colours. CorelDRAW's own `.cdr` format can only be saved from CorelDRAW itself.

## Repository layout

```
brand/          logo SVGs, logo export sheet, brand guidelines source
profile/        company profile source (HTML)
stationery/     letterhead, invoice, quotation, receipt, slip, business cards, ID cards
marketing/      strategy, calendar, SEO guide, email signature, social/ templates
website/        src/ (pages + layout), static/ (CSS, JS, fonts, images), build.py, public/ (built site)
shared/         brand tokens, print CSS, fonts (SIL OFL), QR codes, document script
tools/          render.mjs (HTML → PDF/PNG), check-overflow.mjs, make-qr.py, make-docx.py, make-calendar.py
dist/           rendered outputs
```

## Rebuilding

Everything is plain HTML and CSS, so edit the source and rebuild.

```bash
python3 tools/make-qr.py          # QR codes (needs: pip install segno)
python3 tools/make-calendar.py    # content calendar CSV + HTML
node tools/render.mjs             # all PDFs and PNGs into dist/ (needs Playwright + Chromium)
python3 tools/make-word-assets.py && node tools/make-word-stationery.js   # Word stationery (needs: npm i docx)
python3 website/build.py          # website into website/public/
```

Run `node tools/render.mjs profile` (or `stationery`, `social`, …) to render only matching items.

## Website

- Static site: no database or CMS to maintain or hack. It is fast and works on any host.
- Pages: Home, Services, iVision StaySuite, Networking, Cybersecurity, Servers & cloud, Smart home, CCTV/access/IoT, Support plans, How we work, About, FAQ, Contact, Privacy, 404.
- SEO is built in: unique titles and descriptions, canonical URLs, Open Graph link previews, `LocalBusiness`/`Service`/`FAQPage`/`BreadcrumbList` structured data, `sitemap.xml` and `robots.txt`.
- Contact form: it opens WhatsApp or email with the message pre-filled, so nothing is stored on the server. There are also click-to-chat WhatsApp buttons on every page.
- Security headers for Apache/cPanel (`.htaccess`) and Netlify/Cloudflare Pages (`_headers`).
- **Live:** https://www.i-visionsmart.com (also https://i-visionsmart.com). It is hosted on **Cloudflare Workers static assets**, connected to this GitHub repo. Every push to `main` rebuilds and redeploys automatically: the build command is `python3 website/build.py` and the deploy command is `npx wrangler deploy`. `wrangler.jsonc` holds the config, including both custom domains.
- **Other hosts:** you can also upload the contents of `website/public/` (including `.htaccess`) to a cPanel host's `public_html`.
- **Analytics:** Google Analytics 4 with a consent banner. Nothing loads until a visitor accepts. To switch it on, set `GA_ID` in `website/build.py`. Tracked events: `whatsapp_click`, `phone_click`, `email_click`, `staysuite_demo_click`, `generate_lead` (enquiry form).
- **Google reviews:** set `REVIEW_URL` in `website/build.py` to the Business Profile review link. This creates the short link i-visionsmart.com/review and shows "Review us on Google" buttons in the footer and on the contact page. Hidden while empty.
- **Edit:** change files in `website/src/pages/`, then run `python3 website/build.py`.

## Before printing or publishing

1. **Domain:** `i-visionsmart.com` is registered on Cloudflare and live. Consider also registering `ivisionsmart.com` (no hyphen) as a redirect, because people often leave the hyphen out.
2. **Business email.** Documents use `info@i-visionsmart.com`. Cloudflare Email Routing forwards it to the owner's Gmail, along with `sales@`, `support@` and `hamisu@`. Replies are sent from Gmail unless "Send mail as" or Google Workspace is set up.
3. **Business hours (confirmed):** Monday to Friday 8:00–17:00, Saturday by appointment. These appear on the website contact page, the WhatsApp Business setup and the social media kit.
4. **Support plan response targets** (profile p.22, website `/support-plans/`) are proposed defaults. Confirm them before offering them in contracts.
5. **Placeholders shown in orange**: bank details on the invoice, workmanship warranty period on the quotation, staff photos, case studies, and certifications or partnerships. Fill these with real information only.
6. **Photos.** Add real project photos with client permission. No stock photos are presented as IVISION work.
7. **Social links.** Add Facebook, Instagram and LinkedIn URLs to `website/src/layout.html` once the pages exist.

## Fonts and licences

Poppins and Inter are free under the SIL Open Font License (licence files are in `shared/fonts/`). The QR codes were generated with segno.
