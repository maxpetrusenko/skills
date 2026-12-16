#!/usr/bin/env node
// jev-benchmark-join.mjs — shadow-telemetry-injection skill support
//
// Joins a shadow-telemetry JSONL (e.g. jev-shadow.jsonl) to a run-receipts
// JSONL and a state JSON, on the (date, repo, issueNumber) tuple, and emits
// a rollup with the four quadrants the benchmark needs:
//
//   ALLOWED+CONTINUE  — policy said build, sidecar agreed
//   ALLOWED+BLOCK     — policy said build, sidecar disagreed (rare; sidecar as safety net)
//   GATED+CONTINUE    — policy said no-build, sidecar would have built (the most-cited metric)
//   GATED+BLOCK       — policy said no-build, sidecar agreed
//
// Plus: buildsAvoidedHypothetical (count of GATED+CONTINUE), mergedPRs, and
// jevLatency P50/P95/total.
//
// Usage:
//   node jev-benchmark-join.mjs [--log-dir DIR] [--out FILE]
//
// Default log dir: ~/.agent-fleet/oss-pr-daily
// Default out: stdout
//
// The "policy says no-build, sidecar would have built" quadrant is the
// headline number: those are the builds the policy correctly prevented,
// and the user can decide later whether the policy was right or the
// sidecar was.
//
// The script is intentionally trivial — read three files, key on the
// tuple, emit. Future work is to cross-reference with state.repoRuns[].prUrl
// and the receipts[].status to count "sidecar said continue but PR was
// never merged" vs "sidecar said continue and PR was merged".

import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { join, resolve } from "node:path";

const args = process.argv.slice(2);
const opts = { logDir: `${process.env.HOME}/.agent-fleet/oss-pr-daily`, out: null };
for (let i = 0; i < args.length; i += 1) {
  const a = args[i];
  if (a === "--log-dir") opts.logDir = args[++i];
  else if (a === "--out") opts.out = args[++i];
  else if (a === "-h" || a === "--help") {
    console.error(
      "Usage: node jev-benchmark-join.mjs [--log-dir DIR] [--out FILE]\n" +
        "Reads <shadow>.jsonl, run-receipts.jsonl, and state.json from DIR.\n" +
        "Joins on (date, repo, issueNumber) and prints a JSON rollup + joined rows.",
    );
    process.exit(0);
  }
}

const logDir = resolve(opts.logDir);
const today = new Date().toISOString().slice(0, 10);

function readJsonl(file) {
  if (!existsSync(file)) return [];
  const text = readFileSync(file, "utf8");
  return text
    .split("\n")
    .filter(Boolean)
    .map((line) => {
      try {
        return JSON.parse(line);
      } catch (_) {
        return null;
      }
    })
    .filter(Boolean);
}

function readJson(file) {
  if (!existsSync(file)) return null;
  try {
    return JSON.parse(readFileSync(file, "utf8"));
  } catch (_) {
    return null;
  }
}

const shadow = readJsonl(join(logDir, "jev-shadow.jsonl"));
const receipts = readJsonl(join(logDir, "run-receipts.jsonl"));
const state =
  readJson(join(logDir, "../hermes-access/oss-pr-daily-state.json")) ||
  readJson(`${process.env.HOME}/.config/hermes-access/oss-pr-daily-state.json`) ||
  { repoRuns: {} };

// index receipts by (date, repo, issueNumber)
const rkey = (r) =>
  `${r.date || today}|${r.repoKey || r.repo || "?"}|${r.issueNumber || "?"}`;
const recByKey = new Map();
for (const r of receipts) {
  const k = rkey(r);
  if (!recByKey.has(k)) recByKey.set(k, []);
  recByKey.get(k).push(r);
}

// build joined rows
const rows = [];
for (const s of shadow) {
  const date = (s.ts || today).slice(0, 10);
  const k = `${date}|${s.repo || "?"}|${s.issueNumber || "?"}`;
  const recs = recByKey.get(k) || [];
  // locate the actual PR URL from state.repoRuns (key may be "gstack" or "gstack#1")
  let prUrl = null;
  let merged = null;
  for (const [, entry] of Object.entries(state.repoRuns || {})) {
    if (
      entry &&
      entry.issueNumber === s.issueNumber &&
      entry.repoUrl === s.issueUrl
    ) {
      prUrl = entry.prUrl || null;
      merged = entry.merged || entry.mergeState || null;
      break;
    }
  }
  const outcome = recs.length > 0 ? recs[recs.length - 1] : null;
  const jevSaysBuild = s.jevValue === "CONTINUE" || s.jevValue === "DONE";
  const policySaysBuild = s.policyDecision === "ALLOWED";
  const quadrant = policySaysBuild
    ? jevSaysBuild
      ? "ALLOWED+CONTINUE"
      : "ALLOWED+BLOCK"
    : jevSaysBuild
      ? "GATED+CONTINUE"
      : "GATED+BLOCK";
  rows.push({
    date,
    repo: s.repo,
    issueNumber: s.issueNumber,
    issueUrl: s.issueUrl,
    policyDecision: s.policyDecision,
    policyBlockers: s.policyBlockers,
    jevValue: s.jevValue,
    jevDecisionId: s.jevDecisionId,
    jevLatencyMs: s.jevLatencyMs,
    jevError: s.jevError,
    receiptCount: recs.length,
    receiptStatus: outcome ? outcome.status : null,
    receiptRunId: outcome ? outcome.runId : null,
    prUrl,
    merged,
    jevSaysBuild,
    policySaysBuild,
    quadrant,
  });
}

// benchmark roll-ups
const roll = {
  total: rows.length,
  byQuadrant: {
    "ALLOWED+CONTINUE": 0,
    "ALLOWED+BLOCK": 0,
    "GATED+CONTINUE": 0,
    "GATED+BLOCK": 0,
  },
  buildsAvoidedHypothetical: 0,
  mergedPRs: 0,
  jevLatencyTotalMs: 0,
  jevLatencyP50: null,
  jevLatencyP95: null,
};
for (const r of rows) {
  roll.byQuadrant[r.quadrant] = (roll.byQuadrant[r.quadrant] || 0) + 1;
  if (r.policyDecision === "GATED" && r.jevSaysBuild) {
    roll.buildsAvoidedHypothetical += 1;
  }
  if (r.merged) roll.mergedPRs += 1;
  if (typeof r.jevLatencyMs === "number") roll.jevLatencyTotalMs += r.jevLatencyMs;
}
const latencies = rows
  .map((r) => r.jevLatencyMs)
  .filter((v) => typeof v === "number")
  .sort((a, b) => a - b);
if (latencies.length) {
  roll.jevLatencyP50 = latencies[Math.floor(latencies.length * 0.5)];
  roll.jevLatencyP95 = latencies[Math.floor(latencies.length * 0.95)];
}

const out = { rollup: roll, rows };
const text = JSON.stringify(out, null, 2);
if (opts.out) {
  writeFileSync(opts.out, text);
  console.error(`wrote ${opts.out}`);
} else {
  console.log(text);
}
