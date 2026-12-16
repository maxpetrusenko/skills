// Tantra Studio static-site render + contrast probe.
// Usage: node scripts/render-probe.mjs <url> [selector1] [selector2] ...
//   e.g. node scripts/render-probe.mjs http://127.0.0.1:8010/sessions/tantra-online-course.html \
//          '.show-card h3' '.show-card p' '.guide .mark' '.price-card.featured .btn.primary'
// Reports per-selector computed foreground/background color + the viewport overflow source,
// saves a full-page screenshot to /tmp/ts-render-<port>.png, and exits 1 on console/page errors.
//
// WHY this exists: .show-card, .price-card, etc. sit inside a `.section.alt`, so their h3/p
// INHERIT the section's light-on-dark text (white / muted-dark) and go low-contrast against
// the card's cream background. site.css gates do NOT catch this. Load with domcontentloaded
// (autoplay <video> pages hang on networkidle), screenshot, and read computed styles.
import { chromium } from '@playwright/test';

const url = process.argv[2];
const selectors = process.argv.slice(3);
if (!url) { console.error('usage: node render-probe.mjs <url> [selector] ...'); process.exit(2); }

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 2000 } });
const errors = [];
page.on('pageerror', e => errors.push('PAGEERROR: ' + e.message));
page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });

await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
await page.waitForTimeout(400); // let fonts/css settle (smooth-scroll/animations need a beat)

const out = { url, consoleErrors: errors };

// per-selector computed color (foreground on its visual background)
for (const sel of selectors) {
  out[sel] = await page.evaluate((s) => {
    const el = document.querySelector(s);
    if (!el) return null;
    const cs = getComputedStyle(el);
    let bg; let n = el;
    while (n && n !== document.body) { // nearest non-transparent background
      const b = getComputedStyle(n).backgroundColor;
      if (b && b !== 'rgba(0, 0, 0, 0)') { bg = b; break; }
      n = n.parentElement;
    }
    return { color: cs.color, background: bg || null };
  }, sel);
}

// mobile viewport overflow: is it a header/shared-nav quirk or MY content?
out.mobile = await (async () => {
  const m = await browser.newPage({ viewport: { width: 390, height: 844 } });
  await m.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await m.waitForTimeout(400);
  const withHeader = await m.evaluate(() => document.documentElement.scrollWidth);
  await m.evaluate(() => { const h = document.querySelector('header'); if (h) h.style.display = 'none'; });
  const withoutHeader = await m.evaluate(() => document.documentElement.scrollWidth);
  await m.close();
  return { scrollWidthWithHeader: withHeader, headerRemoved: withoutHeader };
})();
// Page content (body minus header) should be the viewport width; only the shared header quirk may add width.

// full-page screenshot
const shotPath = '/tmp/ts-render-' + (new URL(url).port || 'null') + '.png';
await page.screenshot({ path: shotPath, fullPage: true });
out.screenshot = shotPath;

console.log(JSON.stringify(out, null, 2));
await browser.close();

if (errors.length) process.exit(1);
