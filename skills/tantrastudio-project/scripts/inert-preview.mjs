#!/usr/bin/env node
/**
 * inert-preview.mjs — prove a marketing-site markup/CSS change is inert (or show the
exact delta) BEFORE pushing, which is the shape Max's "preview first" asks take.
 *
 * Serves two roots and probes the same route in each, then reports:
 *   - rendered `main` DOM hash + length (identity check)
 *   - every element's bounding box, document height/width
 *   - full-page screenshots for both variants PLUS a same-root CONTROL run
 *   - overall and band-wise pixel diffs (ImageMagick `magick compare -metric AE`)
 *
 * The CONTROL is the point: a page with a looping video hero or lazy media differs
 * between two loads of ITSELF, so a pre-vs-post diff without a noise floor proves
 * nothing. Verdict is "inert" only when DOM, boxes and doc dims match AND the band
 * diffs are no worse than the control's.
 *
 * Usage (run from a clean worktree with node_modules linked to the repo):
 *   ln -s /Users/maxpetrusenko/Desktop/Projects/tantraStudio/node_modules <worktree>/node_modules
 *   PRE_ROOT=/tmp/pre-site POST_ROOT="$PWD/site" ROUTE=/blog/what-is-tantra-massage \
 *     OUT_DIR=~/Desktop node <skill>/scripts/inert-preview.mjs
 *
 * Build PRE_ROOT from the same tree so only your change differs — and see the hardlink
 * trap below.
 */

import { chromium } from "@playwright/test";
import { createServer } from "node:http";
import { readFileSync, existsSync, statSync } from "node:fs";
import { join, extname, resolve, dirname } from "node:path";
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { homedir } from "node:os";

const PRE_ROOT = process.env.PRE_ROOT;
const POST_ROOT = process.env.POST_ROOT;
const ROUTE = process.env.ROUTE || "/";
const OUT_DIR = (process.env.OUT_DIR || join(homedir(), "Desktop")).replace(/^~/, homedir());
const PRE_PORT = Number(process.env.PRE_PORT || 3412);
const POST_PORT = Number(process.env.POST_PORT || 3413);
const BAND = Number(process.env.BAND_PX || 445);

if (!PRE_ROOT || !POST_ROOT) {
  console.error("Need PRE_ROOT and POST_ROOT (two separate site/ copies). See header.");
  process.exit(2);
}

const MIME = {
  ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript",
  ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
  ".svg": "image/svg+xml", ".ico": "image/x-icon", ".woff2": "font/woff2",
};

function serve(root, port) {
  const server = createServer((req, res) => {
    const urlPath = decodeURIComponent((req.url || "/").split("?")[0]);
    if (urlPath.includes("..")) { res.writeHead(403); return res.end(); }
    let file = join(root, urlPath);
    if (!extname(file) && existsSync(`${file}.html`)) file = `${file}.html`;
    if (existsSync(file) && statSync(file).isDirectory()) file = join(file, "index.html");
    if (!file.startsWith(resolve(root)) || !existsSync(file) || !statSync(file).isFile()) {
      res.writeHead(404); return res.end();
    }
    res.writeHead(200, { "content-type": MIME[extname(file)] || "application/octet-stream", "cache-control": "no-store" });
    res.end(readFileSync(file));
  });
  return new Promise((ok) => server.listen(port, "127.0.0.1", () => ok(server)));
}

const browser = await chromium.launch();

async function probe(origin, shotPath) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const res = await page.goto(`${origin}${ROUTE}`, { waitUntil: "domcontentloaded" });
  await page.waitForTimeout(600);
  // Scroll the whole page so every loading="lazy" image actually decodes, then wait
  // for the pending ones — otherwise a variant can screenshot an undecoded image and
  // the pixel diff lies about the markup change.
  await page.evaluate(async () => {
    const step = Math.round(window.innerHeight * 0.8);
    for (let y = 0; y < document.documentElement.scrollHeight; y += step) {
      window.scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 120));
    }
    window.scrollTo(0, 0);
    await Promise.all(Array.from(document.images).filter((i) => !i.complete).map((i) => new Promise((r) => {
      i.addEventListener("load", r, { once: true }); i.addEventListener("error", r, { once: true });
    })));
  });
  await page.addStyleTag({ content: "*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}" });
  await page.waitForLoadState("networkidle").catch(() => {});
  await page.waitForTimeout(700);

  const facts = await page.evaluate(() => {
    const norm = (el) => (el ? el.outerHTML.replace(/\s+/g, " ").trim() : "");
    const mainDom = norm(document.querySelector("main"));
    let hash = 0;
    for (let i = 0; i < mainDom.length; i++) hash = (hash * 31 + mainDom.charCodeAt(i)) | 0;
    const boxes = Array.from(document.querySelectorAll("body *")).map((el) => {
      const r = el.getBoundingClientRect();
      return `${el.tagName.toLowerCase()}.${(el.className || "").toString().trim().split(/\s+/)[0]}|${Math.round(r.x)},${Math.round(r.y)},${Math.round(r.width)},${Math.round(r.height)}`;
    });
    let boxHash = 0;
    const boxStr = boxes.join(";");
    for (let i = 0; i < boxStr.length; i++) boxHash = (boxHash * 31 + boxStr.charCodeAt(i)) | 0;
    return {
      main_dom: { hash, len: mainDom.length },
      box_count: boxes.length,
      box_hash: boxHash,
      doc: { h: Math.round(document.documentElement.scrollHeight), w: Math.round(document.documentElement.scrollWidth) },
      text_len: document.body.innerText.length,
    };
  });

  const shot = await page.screenshot({ path: shotPath, fullPage: true });
  facts.screenshot = shotPath;
  facts.screenshot_sha256 = createHash("sha256").update(shot).digest("hex");
  facts.status = res.status();
  await page.close();
  return facts;
}

function hasMagick() {
  try { execFileSync("magick", ["-version"], { stdio: "ignore" }); return true; } catch { return false; }
}

function ae(a, b) {
  try {
    return execFileSync("magick", ["compare", "-metric", "AE", a, b, "null:"], { stdio: ["ignore", "pipe", "pipe"] }).toString().trim();
  } catch (e) {
    // `compare` exits non-zero when images differ — the metric is on stderr.
    return (e.stderr || "").toString().trim();
  }
}

function bandDiffs(a, b, height) {
  const rows = [];
  for (let y = 0; y < height; y += BAND) {
    const h = Math.min(BAND, height - y);
    const ap = `/tmp/ip-band-a.png`;
    const bp = `/tmp/ip-band-b.png`;
    execFileSync("magick", [a, "-crop", `1280x${h}+0+${y}`, "+repage", ap]);
    execFileSync("magick", [b, "-crop", `1280x${h}+0+${y}`, "+repage", bp]);
    rows.push({ y, ae: ae(ap, bp) });
  }
  return rows;
}

const preServer = await serve(PRE_ROOT, PRE_PORT);
const postServer = await serve(POST_ROOT, POST_PORT);

const dir = OUT_DIR;
const preShot = join(dir, "inert-preview-pre.png");
const ctrlShot = join(dir, "inert-preview-pre-control.png");
const postShot = join(dir, "inert-preview-post.png");

const pre = await probe(`http://127.0.0.1:${PRE_PORT}`, preShot);
const control = await probe(`http://127.0.0.1:${PRE_PORT}`, ctrlShot); // SAME root on purpose
const post = await probe(`http://127.0.0.1:${POST_PORT}`, postShot);

const domSame = pre.main_dom.hash === post.main_dom.hash && pre.main_dom.len === post.main_dom.len;
const boxesSame = pre.box_hash === post.box_hash && pre.box_count === post.box_count;
const docSame = pre.doc.h === post.doc.h && pre.doc.w === post.doc.w;

console.log("variants:", JSON.stringify({ pre: PRE_ROOT, post: POST_ROOT, route: ROUTE }));
console.log("pre :", JSON.stringify(pre));
console.log("ctrl:", JSON.stringify(control));
console.log("post:", JSON.stringify(post));
console.log("--- structural verdict ---");
console.log("rendered main DOM identical:", domSame);
console.log("every element box identical:", boxesSame);
console.log("doc height/width identical:", docSame);

let inert = domSame && boxesSame && docSame;
if (hasMagick()) {
  console.log("--- pixel diff (AE = differing pixels) ---");
  const overall = ae(preShot, postShot);
  const controlOverall = ae(preShot, ctrlShot);
  console.log(`overall pre-vs-post: ${overall}`);
  console.log(`overall CONTROL (same root twice): ${controlOverall}   <- the noise floor`);
  console.log("band-wise (pre-vs-post | control):");
  const perPost = bandDiffs(preShot, postShot, pre.doc.h);
  const perCtrl = bandDiffs(preShot, ctrlShot, pre.doc.h);
  for (let i = 0; i < perPost.length; i++) {
    console.log(`  y=${perPost[i].y}: ${perPost[i].ae} | ${perCtrl[i].ae}`);
  }
  const num = (s) => Number(String(s).replace(/[()]/g, "").trim().split(/\s+/)[0]) || 0;
  const worstBands = perPost.filter((r, i) => num(r.ae) > Math.max(num(perCtrl[i].ae) * 1.5, 200));
  if (worstBands.length) {
    console.log("bands differing beyond the noise floor:", JSON.stringify(worstBands));
    inert = false;
  }
}

console.log("--- verdict ---");
console.log(inert
  ? "INERT: the change does not alter the rendered page (safe to preview/ship as a no-op)."
  : "CHANGED: see the bands above — this change alters rendering; report the delta, do not claim 'no visual change'.");
console.log("screenshots:", [preShot, ctrlShot, postShot].join(" "), "(control is same-root twice)");

await browser.close();
preServer.close();
postServer.close();
process.exit(inert ? 0 : 1);
