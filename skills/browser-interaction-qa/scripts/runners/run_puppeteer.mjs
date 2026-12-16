#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import {createConnection} from "node:net";
import {execSync, spawn, spawnSync} from "node:child_process";
import {setTimeout as sleep} from "node:timers/promises";
import {fileURLToPath} from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const RESULTS = path.join(ROOT, "bench", "results");
const TRACES = path.join(ROOT, "bench", "traces");
// Chrome path is overridable so the skill is not macOS-only.
const CHROME = process.env.QA_CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
// One port for every lane by default; QA_PORT lets a second benchmark run avoid
// fighting this one for the app server.
const APP_PORT = Number(process.env.QA_PORT || 8811);
const insertedChars = [];
const TEXT_SAMPLE = (() => {
  const file = path.join(ROOT, "scripts", "app", "bench_text.txt");
  return fs.existsSync(file) ? fs.readFileSync(file, "utf8") : "The quick brown fox jumps over the lazy dog.";
})();

function parseArgs(argv) {
  const args = {profile: "careful", mode: "compose", target: "txt-area", seed: 42, headful: false, out: null, textFile: null};
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--headful") args.headful = true;
    else if (arg === "--profile") args.profile = argv[++i];
    else if (arg === "--mode") args.mode = argv[++i];
    else if (arg === "--target") args.target = argv[++i];
    else if (arg === "--seed") args.seed = Number(argv[++i]);
    else if (arg === "--text-file") args.textFile = argv[++i];
    else if (arg === "--out") args.out = path.resolve(argv[++i]);
    else throw new Error(`unknown argument: ${arg}`);
  }
  return args;
}

function loadText(args) {
  return args.textFile ? fs.readFileSync(args.textFile, "utf8") : TEXT_SAMPLE;
}

function keyFor(value) {
  if (value == null) throw new Error("keyboard step has no key or character");
  return {" ": "Space", "\n": "Enter", "\r": "Enter", "\b": "Backspace", "\t": "Tab"}[value] ?? value;
}

function keyParts(value) {
  const key = keyFor(value);
  const shifted = {"~": "`", "!": "1", "@": "2", "#": "3", "$": "4", "%": "5",
    "^": "6", "&": "7", "*": "8", "(": "9", ")": "0", "_": "-", "+": "=",
    "{": "[", "}": "]", "|": "\\", ":": ";", '"': "'", "<": ",", ">": ".", "?": "/"};
  if (key === "Space" || key === "Enter" || key === "Backspace" || key === "Delete" ||
      key === "Tab" || key.startsWith("Arrow") || ["Home", "End", "PageUp", "PageDown"].includes(key)) {
    return [key];
  }
  if (key.length === 1 && key.toUpperCase() === key && key.toLowerCase() !== key) {
    // Puppeteer's layout has the shifted character under the *shifted* name:
    // Shift + "t" sends the lowercase text and loses the capital.
    return ["Shift", key];
  }
  if (shifted[key]) return ["Shift", key];
  return [key];
}

function plannedFields(stats) {
  return {
    planned_wpm: stats.planned_wpm ?? 0,
    text_sha1: stats.text_sha1,
    effective_wpm: stats.effective_wpm,
    planned_duration_ms: stats.planned_duration_ms ?? 0,
    iki_mean_ms: stats.iki_mean_ms ?? 0,
    iki_sd_ms: stats.iki_sd_ms ?? 0,
    chars: stats.chars ?? 0,
    backspaces: stats.backspaces ?? 0,
    errors_injected: stats.errors_injected ?? 0,
    corrections: stats.corrections ?? 0,
    kspc: stats.kspc ?? 0,
    pauses: stats.pauses ?? {},
  };
}

function getPlan(args, text) {
  const python = path.join(ROOT, ".venv", "bin", "python");
  const source = `
import json, sys
sys.path.insert(0, ${JSON.stringify(path.join(ROOT, "scripts"))})
from human_model import build_typing_plan
text = sys.stdin.read()
plan = build_typing_plan(text, profile=sys.argv[1], mode=sys.argv[2], seed=int(sys.argv[3]), inject_errors=True, typing_target=sys.argv[4])
print(json.dumps({"steps": [s.__dict__ for s in plan.steps], "target_text": plan.target_text, "expected_text": plan.expected_text, "stats": plan.stats()}))
`;
  const result = spawnSync(python, ["-c", source, args.profile, args.mode, String(args.seed), args.target], {
    cwd: ROOT,
    input: text,
    encoding: "utf8",
    maxBuffer: 20 * 1024 * 1024,
  });
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error(`human_model failed: ${result.stderr || result.stdout}`);
  return JSON.parse(result.stdout);
}

async function appReady() {
  try {
    const response = await fetch(`http://127.0.0.1:${APP_PORT}/`);
    return response.ok;
  } catch {
    return false;
  }
}

function portOccupied() {
  return new Promise((resolve) => {
    const probe = createConnection({host: "127.0.0.1", port: APP_PORT});
    probe.once("connect", () => { probe.destroy(); resolve(true); });
    probe.once("error", () => resolve(false));
    setTimeout(() => { probe.destroy(); resolve(false); }, 1000);
  });
}

function reapWedgedListener() {
  // A process can hold the port and never answer (its stdout pipe filled and it
  // blocked). Reuse http://127.0.0.1:8811 only when it responds.
  try {
    const pids = execSync(`lsof -ti tcp:${APP_PORT} -sTCP:LISTEN`, {encoding: "utf8"})
      .split("\n").map((line) => line.trim()).filter(Boolean)
      .filter((pid) => pid !== String(process.pid) && pid !== String(process.ppid));
    for (const pid of pids) {
      try { process.kill(Number(pid), "SIGTERM"); } catch {}
    }
    if (pids.length) console.log(`reaped wedged listener on :${APP_PORT} (pid ${pids.join(", ")})`);
  } catch {}
}

async function startAppServer() {
  if (await appReady()) return null;
  if (await portOccupied()) reapWedgedListener();
  const child = spawn(path.join(ROOT, ".venv", "bin", "python"), ["scripts/app/serve.py", "--port", String(APP_PORT)], {
    cwd: ROOT,
    stdio: ["ignore", "ignore", "ignore"],
  });
  const deadline = Date.now() + 15000;
  while (Date.now() < deadline) {
    if (await appReady()) return child;
    if (child.exitCode !== null) throw new Error(`app server exited with ${child.exitCode}`);
    await sleep(150);
  }
  child.kill();
  throw new Error(`app server did not come up on port ${APP_PORT}`);
}

function releaseDue(page, held) {
  const due = held.filter((entry) => entry.remaining_ms <= 0);
  due.sort((a, b) => (b.order ?? 0) - (a.order ?? 0));
  return Promise.all(due.map(async (entry) => {
    await page.keyboard.up(entry.key);
    held.splice(held.indexOf(entry), 1);
  }));
}

async function advanceDelay(page, held, delayMs) {
  let remaining = Math.max(0, Number(delayMs) || 0);
  await releaseDue(page, held);
  while (remaining > 0 && held.length) {
    const earliest = Math.min(...held.map((entry) => entry.remaining_ms));
    if (earliest <= remaining) {
      await sleep(earliest);
      remaining -= earliest;
      for (const entry of held) entry.remaining_ms -= earliest;
      await releaseDue(page, held);
    } else {
      await sleep(remaining);
      for (const entry of held) entry.remaining_ms -= remaining;
      remaining = 0;
      await releaseDue(page, held);
    }
  }
  if (remaining > 0) await sleep(remaining);
}

async function drainKeys(page, held) {
  while (held.length) await advanceDelay(page, held, Math.min(...held.map((entry) => entry.remaining_ms)));
}

async function pressStep(page, step, held) {
  if (step.kind === "pause") return;
  const value = step.kind === "char" ? step.char : step.key;
  // Non-US-layout characters have no key entry and make keyboard.down() throw.
  // sendCharacter still types them, but with no key events — recorded, not faked.
  if (step.kind === "char" && typeof value === "string" && value.codePointAt(0) > 126) {
    await page.keyboard.sendCharacter(value);
    insertedChars.push(value);
    return;
  }
  const keys = keyParts(value);
  const holdMs = Math.max(0, Number(step.hold_ms) || 0);
  for (const key of keys) {
    await page.keyboard.down(key);
  }
  if (holdMs <= 0) {
    for (const key of keys.toReversed()) await page.keyboard.up(key);
  } else {
    for (const [index, key] of keys.entries()) {
      held.push({key, remaining_ms: holdMs, order: held.length + index});
    }
  }
}

async function executePlan(page, plan) {
  const held = [];
  for (const step of plan.steps) {
    await advanceDelay(page, held, step.delay_ms);
    await pressStep(page, step, held);
  }
  await drainKeys(page, held);
}

function round(value, digits = 2) {
  const factor = 10 ** digits;
  return Math.round((value + Number.EPSILON) * factor) / factor;
}

function levenshtein(a, b) {
  if (a === b) return 0;
  if (!a) return b.length;
  if (!b) return a.length;
  let previous = Array.from({length: b.length + 1}, (_, i) => i);
  for (let i = 1; i <= a.length; i += 1) {
    const current = [i];
    for (let j = 1; j <= b.length; j += 1) {
      current[j] = Math.min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    }
    previous = current;
  }
  return previous[b.length];
}

function ikiStats(times) {
  const sorted = [...times].sort((a, b) => a - b);
  if (sorted.length < 2) return {mean: 0, sd: 0, p95: 0, n: sorted.length};
  const ikis = sorted.slice(1).map((value, i) => value - sorted[i]).filter((value) => value >= 0);
  if (!ikis.length) return {mean: 0, sd: 0, p95: 0, n: 0};
  const mean = ikis.reduce((sum, value) => sum + value, 0) / ikis.length;
  const variance = ikis.reduce((sum, value) => sum + ((value - mean) ** 2), 0) / ikis.length;
  const ordered = [...ikis].sort((a, b) => a - b);
  const p95 = ordered[Math.min(ordered.length - 1, Math.round(0.95 * (ordered.length - 1)))];
  return {mean: round(mean), sd: round(Math.sqrt(variance)), p95: round(p95), n: ikis.length};
}

function summarize(events, expectedText, wallS, finalText, planned) {
  const counts = {};
  const keydowns = [];
  let trustedTrue = 0;
  let trustedFalse = 0;
  for (const event of events) {
    counts[event.type] = (counts[event.type] ?? 0) + 1;
    if (event.isTrusted === true) trustedTrue += 1;
    else if (event.isTrusted === false) trustedFalse += 1;
    if (event.type === "keydown") keydowns.push(Number(event.t) || 0);
  }
  const iki = ikiStats(keydowns);
  const measured = {
    wall_s: round(wallS, 3),
    achieved_wpm: wallS > 0 ? round(finalText.length / 5 / (wallS / 60)) : 0,
    iki_mean_ms: iki.mean,
    iki_sd_ms: iki.sd,
    iki_p95_ms: iki.p95,
    sched_vs_actual_ms: planned.planned_duration_ms && wallS ? round(wallS * 1000 - planned.planned_duration_ms, 1) : null,
    steps: (counts.keydown ?? 0) + (counts.input ?? 0),
    steps_per_s: wallS ? round(((counts.keydown ?? 0) + (counts.input ?? 0)) / wallS) : 0,
  };
  const page = {
    events: events.length,
    keydown: counts.keydown ?? 0,
    keyup: counts.keyup ?? 0,
    keypress: counts.keypress ?? 0,
    beforeinput: counts.beforeinput ?? 0,
    input: counts.input ?? 0,
    paste: counts.paste ?? 0,
    isTrusted_true: trustedTrue,
    isTrusted_false: trustedFalse,
    paste_events: counts.paste ?? 0,
    final_text: finalText,
    exact_match: finalText === expectedText,
    levenshtein: levenshtein(expectedText, finalText),
    value_len: finalText.length,
  };
  return {measured, page};
}

function resultPath(args, name) {
  const dir = args.out ?? RESULTS;
  fs.mkdirSync(dir, {recursive: true});
  return path.join(dir, name);
}

function writeResult(args, payload) {
  const name = `puppeteer__${args.profile}__${args.mode}.json`;
  const pathOnDisk = resultPath(args, name);
  fs.writeFileSync(pathOnDisk, JSON.stringify({runner: "puppeteer", profile: args.profile, mode: args.mode, ...payload}, null, 2));
  if (args.out) {
    fs.mkdirSync(RESULTS, {recursive: true});
    fs.writeFileSync(path.join(RESULTS, name), fs.readFileSync(pathOnDisk));
  }
  return pathOnDisk;
}

function dumpEvents(args, stem, events) {
  const dir = args.out ?? TRACES;
  fs.mkdirSync(dir, {recursive: true});
  const target = path.join(dir, `${stem}.events.json`);
  fs.writeFileSync(target, JSON.stringify(events));
  return target;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const text = loadText(args);
  const plan = getPlan(args, text);
  const planned = plannedFields(plan.stats);
  const stem = `puppeteer__${args.profile}__${args.mode}`;
  const screenshot = resultPath(args, `${stem}.png`);
  const trace = args.out ? path.join(args.out, `${stem}.json`) : path.join(TRACES, `${stem}.json`);
  const notes = ["synthetic local benchmark session"];
  let puppeteer;
  try {
    ({default: puppeteer} = await import("puppeteer-core"));
  } catch (error) {
    notes.push(`puppeteer-core unavailable: ${error.message}`);
    writeResult(args, {target: args.target, seed: args.seed, status: "unsupported", planned, measured: {wall_s: 0, achieved_wpm: 0, iki_mean_ms: 0, iki_sd_ms: 0, iki_p95_ms: 0, sched_vs_actual_ms: null, steps: 0, steps_per_s: 0}, page: {events: 0, keydown: 0, keyup: 0, keypress: 0, beforeinput: 0, input: 0, paste: 0, isTrusted_true: 0, isTrusted_false: 0, paste_events: 0, final_text: "", exact_match: false, levenshtein: plan.expected_text.length, value_len: 0}, artifacts: {screenshot: String(screenshot), trace: String(trace), events_json: ""}, notes});
    return 0;
  }

  let browser;
  let page;
  let appServer;
  let tracing = false;
  try {
    appServer = await startAppServer();
    browser = await puppeteer.launch({executablePath: CHROME, headless: !args.headful});
    page = await browser.newPage();
    if (page.tracing?.start) {
      await page.tracing.start({path: trace, screenshots: true});
      tracing = true;
    }
    await page.goto(`http://127.0.0.1:${APP_PORT}/`, {waitUntil: "domcontentloaded"});
    await page.waitForFunction(() => window.__typeProbeOk === true);
    await page.evaluate(() => window.__reset());
    await page.evaluate((target) => window.__setTarget(target), args.target);
    const wallStart = performance.now();
    await executePlan(page, plan);
    const wallS = (performance.now() - wallStart) / 1000;
    const snapshot = await page.evaluate(() => window.__snapshot());
    const events = snapshot.events ?? [];
    const finalText = snapshot.values?.[args.target] ?? "";
    const summary = summarize(events, plan.expected_text, wallS, finalText, planned);
    await page.screenshot({path: screenshot, fullPage: false});
    const eventsPath = dumpEvents(args, stem, events);
    if (tracing) {
      await page.tracing.stop();
      tracing = false;
    }
    const status = summary.page.exact_match && summary.page.levenshtein === 0 ? "ok" : "failed";
    if (insertedChars.length) {
      notes.push(`${insertedChars.length} character(s) outside the US layout were typed with sendCharacter (no key events)`);
    }
    const finished = writeResult(args, {
      target: args.target,
      seed: args.seed,
      status,
      planned,
      measured: summary.measured,
      page: summary.page,
      artifacts: {screenshot: String(screenshot), trace: String(trace), events_json: String(eventsPath)},
      notes,
    });
    console.log(
      `runner=puppeteer status=${status} planned_ms=${Math.round(planned.planned_duration_ms)} ` +
      `measured_wall_ms=${Math.round(summary.measured.wall_s * 1000)} ` +
      `exact_match=${summary.page.exact_match} levenshtein=${summary.page.levenshtein} ` +
      `result=${finished}`
    );
    return status === "ok" ? 0 : 1;
  } catch (error) {
    notes.push(`${error.name}: ${error.message}`);
    writeResult(args, {
      target: args.target,
      seed: args.seed,
      status: "failed",
      planned,
      measured: {
        wall_s: 0, achieved_wpm: 0, iki_mean_ms: 0, iki_sd_ms: 0,
        iki_p95_ms: 0, sched_vs_actual_ms: null, steps: 0, steps_per_s: 0,
      },
      page: {
        events: 0, keydown: 0, keyup: 0, keypress: 0, beforeinput: 0,
        input: 0, paste: 0, isTrusted_true: 0, isTrusted_false: 0,
        paste_events: 0, final_text: "", exact_match: false,
        levenshtein: plan.expected_text.length, value_len: 0,
      },
      artifacts: {screenshot: String(screenshot), trace: String(trace), events_json: ""},
      notes,
    });
    return 1;
  } finally {
    if (tracing && page) {
      try { await page.tracing.stop(); } catch {}
    }
    if (browser) await browser.close();
    if (appServer && appServer.exitCode === null) appServer.kill();
  }
}

main().then((code) => process.exitCode = code).catch((error) => {
  console.error(error.stack || error);
  process.exitCode = 1;
});
