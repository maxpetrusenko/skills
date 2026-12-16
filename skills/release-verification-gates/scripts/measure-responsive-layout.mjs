// Measure a responsive requirement as RENDERED geometry, never as CSS source.
//
//   node measure-responsive-layout.mjs <url> <container-selector> <item-selector> <width:cols,...>
//
//   node measure-responsive-layout.mjs http://127.0.0.1:8788/team .team-grid 'a.team-card' \
//     1600:3,1280:3,1041:3,1040:3,900:3,861:3,860:1,640:1,390:1
//
// A width PASSES when the computed column count equals the expectation, no row carries more items
// than expected (and the row count matches ceil(items/cols)), and documentElement.scrollWidth does
// not exceed innerWidth + 1 (a sideways-scrolling page). Exits non-zero if any width fails.
//
// Point it at the LOCAL runtime (wrangler pages dev, a static server) or the LIVE url after deploy;
// a page whose items are server-rendered must be measured through the runtime that renders them.
//
// Note the import fallback: most repos install @playwright/test only, and `import from "playwright"`
// then fails outright even though a browser is present.
let chromium;
try {
  ({ chromium } = await import("playwright"));
} catch {
  ({ chromium } = await import("@playwright/test"));
}

const [url, containerSel, itemSel, spec] = process.argv.slice(2);
if (!url || !containerSel || !itemSel || !spec) {
  console.error("usage: node measure-responsive-layout.mjs <url> <container-selector> <item-selector> <width:cols,...> [--json <path>]");
  process.exit(2);
}
const jsonOut = process.argv.includes("--json") ? process.argv[process.argv.indexOf("--json") + 1] : null;
const widths = spec.split(",").map((pair) => {
  const [width, expected] = pair.split(":").map(Number);
  if (!width || !expected) { console.error(`bad width spec: ${pair}`); process.exit(2); }
  return { width, expected };
});

const browser = await chromium.launch();
const page = await browser.newPage();
const results = [];

for (const { width, expected } of widths) {
  await page.setViewportSize({ width, height: 1200 });
  await page.goto(url, { waitUntil: "load" });
  const m = await page.evaluate(
    ([cs, is]) => {
      const grid = document.querySelector(cs);
      if (!grid) return { error: `no element matches ${cs}` };
      const cols = getComputedStyle(grid).gridTemplateColumns.split(/\s+/).filter(Boolean).length;
      const items = [...grid.querySelectorAll(is)];
      const rows = new Map();
      for (const el of items) {
        const top = Math.round(el.getBoundingClientRect().top);
        rows.set(top, (rows.get(top) || 0) + 1);
      }
      return {
        cols,
        items: items.length,
        perRow: [...rows.entries()].sort((a, b) => a[0] - b[0]).map(([, n]) => n),
        scrollWidth: document.documentElement.scrollWidth,
        innerWidth: window.innerWidth,
        first: items[0]
          ? { text: items[0].textContent.replace(/\s+/g, " ").trim().slice(0, 80), image: !!items[0].querySelector("img") }
          : null,
      };
    },
    [containerSel, itemSel],
  );

  const record = { width, expected, ...m };
  if (!m.error) {
    const overflow = m.scrollWidth > m.innerWidth + 1;
    const rowsOk = m.perRow.length === Math.ceil(m.items / expected) && m.perRow.every((n) => n <= expected);
    record.overflow = overflow;
    record.ok = m.cols === expected && rowsOk && !overflow;
  } else {
    record.ok = false;
  }
  results.push(record);

  if (m.error) {
    console.log(`FAIL  ${width}px — ${m.error}`);
    continue;
  }
  console.log(
    `${record.ok ? "PASS" : "FAIL"}  ${String(width).padStart(4)}px -> ${m.cols} column(s), want ${expected}` +
      ` | ${m.items} items, rows=[${m.perRow.join(",")}]` +
      (record.overflow ? ` | HORIZONTAL OVERFLOW ${m.scrollWidth} > ${m.innerWidth}` : ""),
  );
}

const first = results.find((r) => !r.error);
if (first?.first) console.log(`\nfirst item: ${JSON.stringify(first.first)}`);
if (jsonOut) {
  const { writeFileSync } = await import("node:fs");
  writeFileSync(jsonOut, `${JSON.stringify({ url, containerSel, itemSel, results }, null, 2)}\n`);
  console.log(`report: ${jsonOut}`);
}

await browser.close();
const failed = results.filter((r) => !r.ok).length;
console.log(failed ? `\nLAYOUT FAILED at ${failed} width(s)` : `\nLAYOUT OK at ${results.length} width(s)`);
process.exit(failed ? 1 : 0);
