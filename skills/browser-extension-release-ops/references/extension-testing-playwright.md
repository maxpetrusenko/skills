# Testing a Chrome extension with Playwright

How to unit-test extension logic and drive the real popup in a browser, so a release claim rests on
executed tests instead of a read of the source.

## Layout that works

- `tests/api/*.spec.ts` — cheap specs: import a pure module, and read `manifest.json` / `popup.html` as
  text to assert shipped wiring (store URL, ids present, retired domain absent, semver version).
- `tests/e2e/*.spec.ts` — the browser specs that load the unpacked extension.
- One env gate (`shouldRunExtensionTests()` reading `RUN_EXTENSION_TESTS`) so the headed specs stay out of
  a default run. The gate is only useful if CI sets the flag in its own step.

## Unit-testing a plain `.js` ESM module from a TS spec

The extension ships browser ESM, so Node loads a `.js` module as CommonJS and the import dies with
`SyntaxError: Unexpected token 'export'`. Copy it to an `.mjs` first — keyed on `mtimeMs` so a stale copy
can never be tested — then import by file URL:

```ts
const source = path.join(EXTENSION_DIR, 'popup/modules/rating-prompt.js');
const cached = path.join(os.tmpdir(), `nx-rating-prompt-${fs.statSync(source).mtimeMs}.mjs`);
if (!fs.existsSync(cached)) fs.copyFileSync(source, cached);
const mod = await import(pathToFileURL(cached).href);
```

Test the rules, not the DOM: threshold boundaries, an empty/failed/unparsable run, string counts coming
back from storage, and the once-per-install flag. Assert the URLs the module exports
(`new URL(STORE_REVIEWS_URL).pathname` ending in the real extension id) rather than hardcoding a host in
more than one place.

## Loading the unpacked extension

```ts
const context = await chromium.launchPersistentContext(PROFILE_DIR, {
  headless: false,
  args: [
    `--disable-extensions-except=${EXTENSION_PATH}`,
    `--load-extension=${EXTENSION_PATH}`,
  ],
});
const serviceWorker =
  context.serviceWorkers()[0] ?? (await context.waitForEvent('serviceworker'));
const extensionId = serviceWorker.url().split('/')[2];
const popup = await context.newPage();
await popup.goto(`chrome-extension://${extensionId}/popup.html`, { waitUntil: 'domcontentloaded' });
```

Fresh profile per spec (`fs.rmSync(PROFILE_DIR, { recursive: true, force: true })` then `mkdirSync`) so a
once-per-install flag starts unset, and a distinct profile dir per browser spec.

## Driving state from the service worker

Message the popup from the service worker rather than clicking through the whole flow. An extension
context never receives its own `sendMessage`, but another context (the popup) does:

```ts
await serviceWorker.evaluate(
  (count) =>
    (globalThis as unknown as { chrome: any }).chrome.runtime.sendMessage({
      action: 'processComplete',
      data: { totalUnfollows: count },
    }),
  totalUnfollows,
);
```

Then assert on the DOM (`toBeHidden()` / `toBeVisible()`), and read persisted flags with
`popup.evaluate(() => (window as unknown as { chrome: any }).chrome.storage.local.get(key))`. `chrome` is
untyped in a TS spec — cast through `globalThis` / `window` inside the evaluate callback instead of
declaring a global.

## Determinism in CI

- `--workers=1` for the browser specs. Two parallel persistent contexts race each other's service worker
  and `serviceWorker.evaluate` fails with `Could not establish connection. Receiving end does not exist` —
  the failing spec looks like the new one and the cause is the other one.
- `headless: false` needs a display: a local macOS session has one, Linux CI does not. Install `xvfb` on
  the runner host once and run the step as `xvfb-run -a env RUN_EXTENSION_TESTS=1 npx playwright test ...`.
- A job that installs only the harness deps must set `PLAYWRIGHT_SKIP_WEBSERVER=1`, or the harness tries to
  boot the site's dev server and the step dies with `sh: 1: next: not found`.
- Stub EVERY API base the extension can try (see the route-pattern rule in SKILL.md).

## What each layer is allowed to claim

In-suite specs read the repo; a shipping claim must be made against the EXTRACTED artifact (unzip to a temp
dir, then count retired-domain occurrences and read the manifest). Green unit tests plus a green popup e2e
prove the wiring and the rules — neither proves what the ZIP contains.
