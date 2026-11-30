// Reports content that runs into the footer zone or off the page in print documents.
// Usage: node tools/check-overflow.mjs profile/company-profile.html [more.html ...]
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import path from 'node:path';
const { chromium } = createRequire(import.meta.url)('playwright');

const browser = await chromium.launch();
for (const f of process.argv.slice(2)) {
  const page = await browser.newPage();
  await page.goto(pathToFileURL(path.resolve(f)).href, { waitUntil: 'networkidle' });
  await page.emulateMedia({ media: 'print' });
  await page.evaluate(() => document.fonts.ready);
  const issues = await page.evaluate(() => {
    const mm = 96 / 25.4;
    const out = [];
    document.querySelectorAll('section.page').forEach((p, i) => {
      const pr = p.getBoundingClientRect();
      const limit = pr.bottom - (p.classList.contains('flush') ? 0 : 19 * mm); // keep clear of footer
      let worst = 0;
      p.querySelectorAll('*').forEach((el) => {
        if (el.closest('.run-foot') || el.closest('.run-head') || el.classList.contains('bg-eye') || el.closest('.cover-band')) return;
        const r = el.getBoundingClientRect();
        if (r.height === 0) return;
        if (getComputedStyle(el).position === 'absolute' && p.classList.contains('flush')) return;
        worst = Math.max(worst, r.bottom - limit);
      });
      if (worst > 1) out.push(`page ${i + 1} (${p.dataset.sec || ''}): overflows by ${(worst / mm).toFixed(1)} mm`);
    });
    return out;
  });
  console.log(f + ': ' + (issues.length ? '\n  ' + issues.join('\n  ') : 'OK'));
  await page.close();
}
await browser.close();
