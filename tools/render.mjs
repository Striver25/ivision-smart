// Renders every HTML source in this repo to print-ready PDF / PNG in dist/.
// Usage:  node tools/render.mjs            (all)
//         node tools/render.mjs profile    (only jobs whose output path contains "profile")
// Requires Playwright with Chromium (npm i -D playwright && npx playwright install chromium).
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
import path from 'node:path';
import fs from 'node:fs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dist = path.join(root, 'dist');
const filter = process.argv[2];

// type: pdf  -> uses the document's own @page size
// type: png  -> screenshots each element matching `sel`, named by its data-name attribute
const jobs = [
  { src: 'brand/brand-guidelines.html',          out: 'brand/IVISION-Brand-Guidelines.pdf', type: 'pdf' },
  { src: 'brand/logo-exports.html',              out: 'brand/png',                          type: 'png', sel: '[data-name]', scale: 1 },
  { src: 'profile/company-profile.html',         out: 'profile/IVISION-Company-Profile.pdf', type: 'pdf' },
  { src: 'stationery/letterhead.html',           out: 'stationery/IVISION-Letterhead-A4.pdf', type: 'pdf' },
  { src: 'stationery/invoice.html',              out: 'stationery/IVISION-Invoice-A4.pdf', type: 'pdf' },
  { src: 'stationery/letterhead-staysuite.html', out: 'stationery/IVISION-StaySuite-Letterhead-A4.pdf', type: 'pdf' },
  { src: 'stationery/quotation-staysuite.html', out: 'stationery/IVISION-StaySuite-Quotation-A4.pdf', type: 'pdf' },
  { src: 'stationery/receipt.html',              out: 'stationery/IVISION-Receipt-A5.pdf', type: 'pdf' },
  { src: 'stationery/quotation.html',            out: 'stationery/IVISION-Quotation-A4.pdf', type: 'pdf' },
  { src: 'stationery/business-cards.html',       out: 'stationery/IVISION-Business-Cards-print.pdf', type: 'pdf' },
  { src: 'stationery/business-cards-staysuite.html', out: 'stationery/IVISION-StaySuite-Business-Cards-print.pdf', type: 'pdf' },
  { src: 'stationery/id-cards.html',             out: 'stationery/IVISION-ID-Cards-CR80-print.pdf', type: 'pdf' },
  { src: 'stationery/compliment-slip.html',      out: 'stationery/IVISION-Compliment-Slip-DL.pdf', type: 'pdf' },
  { src: 'marketing/marketing-strategy.html',    out: 'marketing/IVISION-Digital-Marketing-Strategy.pdf', type: 'pdf' },
  { src: 'marketing/content-calendar.html',      out: 'marketing/IVISION-Content-Calendar-90-days.pdf', type: 'pdf' },
  { src: 'marketing/seo-google-setup.html',      out: 'marketing/IVISION-SEO-and-Google-Setup.pdf', type: 'pdf' },
  { src: 'marketing/social-media-setup-kit.html', out: 'marketing/IVISION-Social-Media-Setup-Kit.pdf', type: 'pdf' },
  { src: 'marketing/social/facebook-page.html', out: 'marketing/social/facebook-page', type: 'png', sel: '[data-name]', scale: 1 },
  { src: 'marketing/social/instagram-profile.html', out: 'marketing/social/instagram-profile', type: 'png', sel: '[data-name]', scale: 1 },
  { src: 'marketing/social/linkedin-page.html', out: 'marketing/social/linkedin-page', type: 'png', sel: '[data-name]', scale: 1 },
  { src: 'marketing/social/whatsapp-business.html', out: 'marketing/social/whatsapp-business', type: 'png', sel: '[data-name]', scale: 1 },
  { src: 'stationery/whatsapp-qr-poster.html', out: 'stationery/IVISION-WhatsApp-QR-Poster-A5.pdf', type: 'pdf' },
  { src: 'marketing/social/youtube-channel.html', out: 'marketing/social/youtube-channel', type: 'png', sel: '[data-name]', scale: 1 },
  { src: 'marketing/social/social-templates.html', out: 'marketing/social', type: 'png', sel: '[data-name]', scale: 1 },
];

const browser = await chromium.launch();
for (const job of jobs) {
  if (filter && !job.out.includes(filter) && !job.src.includes(filter)) continue;
  const src = path.join(root, job.src);
  if (!fs.existsSync(src)) { console.warn('skip (missing):', job.src); continue; }
  const page = await browser.newPage({ deviceScaleFactor: job.scale ?? 1, viewport: { width: 1400, height: 1000 } });
  await page.goto(pathToFileURL(src).href, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  if (job.type === 'pdf') {
    const out = path.join(dist, job.out);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    await page.emulateMedia({ media: 'print' });
    await page.pdf({ path: out, printBackground: true, preferCSSPageSize: true });
    console.log('pdf ', job.out);
  } else {
    const dir = path.join(dist, job.out);
    fs.mkdirSync(dir, { recursive: true });
    for (const el of await page.$$(job.sel)) {
      const name = await el.getAttribute('data-name');
      const omit = (await el.getAttribute('data-transparent')) !== null;
      await el.screenshot({ path: path.join(dir, name + '.png'), omitBackground: omit });
      console.log('png ', path.join(job.out, name + '.png'));
    }
  }
  await page.close();
}
await browser.close();
