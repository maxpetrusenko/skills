import { chromium, type BrowserContext, type Page } from 'playwright';
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';

const WORKFLOW = process.env.WORKFLOW_NAME ?? 'browser-runner-test';
const TARGET_URL = process.env.TARGET_URL ?? 'https://example.com';
const PROFILE_ROOT = process.env.BROWSER_RUNNER_PROFILE_ROOT ?? path.join(os.homedir(), '.hermes', 'browser-profiles');
const ARTIFACT_ROOT = process.env.BROWSER_RUNNER_ARTIFACT_ROOT ?? path.join(os.homedir(), '.hermes', 'browser-artifacts');
const TELEGRAM_BOT_TOKEN = process.env.TELEGRAM_BOT_TOKEN;
const TELEGRAM_CHAT_ID = process.env.TELEGRAM_CHAT_ID;

const profileDir = path.join(PROFILE_ROOT, WORKFLOW);
const runDir = path.join(ARTIFACT_ROOT, WORKFLOW);

type FailureKind =
  | 'challenge_detected'
  | 'rate_limited'
  | 'auth_failed'
  | 'navigation_failed'
  | 'unexpected_error';

const actionLog: string[] = [];

function stamp() {
  return new Date().toISOString().replace(/[:.]/g, '-');
}

function logStep(step: string) {
  const line = `[${new Date().toISOString()}] ${step}`;
  actionLog.push(line);
  console.log(line);
}

async function ensureDirs() {
  await fs.mkdir(profileDir, { recursive: true });
  await fs.mkdir(runDir, { recursive: true });
}

async function writeJson(filePath: string, data: unknown) {
  await fs.writeFile(filePath, JSON.stringify(data, null, 2));
}

async function sendTelegram(message: string) {
  if (!TELEGRAM_BOT_TOKEN || !TELEGRAM_CHAT_ID) {
    console.warn('Telegram env vars missing; skipping alert');
    return;
  }

  const res = await fetch(`https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({
      chat_id: TELEGRAM_CHAT_ID,
      text: message,
      disable_web_page_preview: true,
    }),
  });

  if (!res.ok) {
    const text = await res.text();
    console.warn(`Telegram send failed: ${res.status} ${text}`);
  }
}

async function captureArtifacts(page: Page, failureKind: FailureKind, reason: string) {
  const ts = stamp();
  const screenshotPath = path.join(runDir, `${ts}-${failureKind}.png`);
  const htmlPath = path.join(runDir, `${ts}-${failureKind}.html`);
  const metaPath = path.join(runDir, `${ts}-${failureKind}.json`);

  await page.screenshot({ path: screenshotPath, fullPage: true });
  await fs.writeFile(htmlPath, await page.content());

  const metadata = {
    workflow: WORKFLOW,
    failureKind,
    reason,
    url: page.url(),
    title: await page.title().catch(() => ''),
    timestamp: new Date().toISOString(),
    actions: actionLog,
  };
  await writeJson(metaPath, metadata);

  const text = [
    '[browser-runner] hard stop',
    `workflow: ${WORKFLOW}`,
    `reason: ${failureKind}`,
    `detail: ${reason}`,
    `url: ${metadata.url}`,
    `title: ${metadata.title}`,
    `screenshot: ${screenshotPath}`,
    `html: ${htmlPath}`,
    `meta: ${metaPath}`,
    'next step: manual takeover needed',
  ].join('\n');

  await sendTelegram(text);
  return { screenshotPath, htmlPath, metaPath };
}

function detectHardStopSignals(text: string, url: string): { kind: FailureKind; reason: string } | null {
  const hay = `${url}\n${text}`.toLowerCase();

  const challengePatterns = [
    'captcha',
    'verify you are human',
    'are you human',
    'challenge',
    'unusual activity',
    'suspicious activity',
    'checkpoint',
    'verify your identity',
  ];

  if (challengePatterns.some((p) => hay.includes(p))) {
    return { kind: 'challenge_detected', reason: 'challenge/captcha/interstitial detected' };
  }

  const rateLimitPatterns = ['too many requests', 'rate limit', 'try again later', '429'];
  if (rateLimitPatterns.some((p) => hay.includes(p))) {
    return { kind: 'rate_limited', reason: 'rate-limit pattern detected' };
  }

  const authPatterns = ['log in', 'sign in', 'session expired'];
  if (authPatterns.some((p) => hay.includes(p)) && /login|signin|auth/.test(url.toLowerCase())) {
    return { kind: 'auth_failed', reason: 'landed on auth flow unexpectedly' };
  }

  return null;
}

async function attachDiagnostics(context: BrowserContext, page: Page) {
  page.on('console', (msg) => {
    const line = `[console:${msg.type()}] ${msg.text()}`;
    actionLog.push(line);
  });

  page.on('pageerror', (err) => {
    actionLog.push(`[pageerror] ${String(err)}`);
  });

  context.on('response', (response) => {
    const status = response.status();
    if (status >= 400) {
      actionLog.push(`[http:${status}] ${response.url()}`);
    }
  });
}

async function main() {
  await ensureDirs();
  logStep(`launch persistent context for ${WORKFLOW}`);

  const context = await chromium.launchPersistentContext(profileDir, {
    headless: false,
    viewport: { width: 1440, height: 960 },
  });

  const page = context.pages()[0] ?? await context.newPage();
  await attachDiagnostics(context, page);

  try {
    logStep(`goto ${TARGET_URL}`);
    await page.goto(TARGET_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForLoadState('networkidle', { timeout: 10000 }).catch(() => undefined);

    const text = await page.locator('body').innerText().catch(() => '');
    const hardStop = detectHardStopSignals(text, page.url());
    if (hardStop) {
      await captureArtifacts(page, hardStop.kind, hardStop.reason);
      throw new Error(`${hardStop.kind}: ${hardStop.reason}`);
    }

    const okPath = path.join(runDir, `${stamp()}-ok.json`);
    await writeJson(okPath, {
      workflow: WORKFLOW,
      url: page.url(),
      title: await page.title(),
      timestamp: new Date().toISOString(),
      actions: actionLog,
    });
    logStep(`success; wrote ${okPath}`);
  } catch (error) {
    logStep(`error: ${String(error)}`);
    const maybeCaptured = await captureArtifacts(page, 'unexpected_error', String(error)).catch(() => null);
    if (maybeCaptured) {
      console.error('artifacts:', maybeCaptured);
    }
    process.exitCode = 1;
  } finally {
    await context.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
