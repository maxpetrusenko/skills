# Test standard — unit + e2e for every lane change

> Moved verbatim out of SKILL.md in the 2026-09-10 size split (SKILL.md was 109,289 chars). Content is unchanged.

## Test standard — unit + e2e for every lane change (Max, 2026-08-16)

- **ENV-POLLUTION PITFALL (proven 2026-08-17)**: `tests/concierge.test.mjs` FAILS if the shell env has `.env.local` sourced — store.js then connects to PRODUCTION Supabase state (the temp-DATA_FILE store loads remote rows: 'initial messages: 4', duplicate upserts) and config picks up the REAL DEEPSEEK_API_KEY (so the fake-key test gets a real LLM reply instead of `provider_unavailable`). Always run tests with a clean env: `env -i PATH="$PATH" HOME="$HOME" node tests/concierge.test.mjs`. A 'failing' concierge test with env loaded is an environment artifact, not a code regression — re-run clean before blaming code.
- Every change to wa-cli-loop.sh / lane decision logic needs BOTH unit tests
  and e2e verification. Max is explicit: "for every line of code we add we
  need unit tests and e2e."
- Pure decision logic lives in `wa_pipeline.py` (canonical:
  `~/Desktop/Projects/manager/scripts/wa_pipeline.py`, deployed to mini
  `~/.hermes/scripts/wa_pipeline.py`). The loop delegates via
  `sys.path.insert(0, os.path.expanduser('~/.hermes/scripts')); from
  wa_pipeline import ...` — call sites incl. collector classify_audio,
  detect_language, policy_gate_both, scripted_match. NEVER add new decision
  logic as embedded heredocs — extend the module, then import it, so tests
  test the real code path.
- Unit tests: `tantraStudio/tests/test_wa_pipeline.py` (76 checks; run
  `python3 tests/test_wa_pipeline.py`).
- Lane tests: `test-audio-lane.sh` at `~/.hermes/evals/tantra-whatsapp/`
  (mini) + review copy `tantraStudio/docs/evals/test-audio-lane.sh` —
  imports wa_pipeline for logic checks + real whisper transcription against
  EN/RU fixtures. Run after ANY loop/audio change.
- Golden evals (`docs/evals/golden.json` + `run_evals.py`) call the BARE
  LLM and do NOT exercise the real pipeline (gates/scripts/translation/
  audio) — a passing golden eval does NOT prove prod works. **The real-
  pipeline harness now exists**: `docs/evals/run_pipeline_evals.py` runs
  each golden case through the actual decision path (`wa_pipeline.py`:
  detect_language → gate_inbound → scripted_match → LLM draft). Deterministic
  gates check offline (no API key); LLM lanes run with `--live`
  (EVAL_RUNS=2, pass-if-any); deterministic replies skip the
  anti-assistant-boilerplate hard-fail (that gate is for LLM drift, and
  curated scripted copy legitimately uses warm phrases). Deployed to the
  mini at `~/.hermes/evals/tantra-whatsapp/`.
- 2026-08-17/18 WA lane hardening batch (full-message guards incl.
  finish_reason + no max_tokens, gateway-free Telegram Bot API escalation,
  gate_inbound phone/name silence, FIND/TEACH intent lanes, POLICY_REPLIES
  active-thread exemption, archive-after-rating, hybrid `hermes -z` agent
  route, UTC-vs-local log correlation, LID-only phone resolution, GSC
  JSON-LD trailing-comma fix): `tantrastudio-whatsapp-agent` → `references/wa-lane-hardening-2026-08-17.md`.
- Patch-tool escaping pitfall: editing escape-heavy lines (Python strings
  with `\n` inside bash heredocs) via the patch tool can DOUBLE the
  backslashes silently. After any such patch, verify with
  `python3 -c "print(repr(line))"` + `ast.literal_eval` on the string
  literal; prefer a python rewrite of the whole line for escape-heavy
  blocks.

## Browser suite (Playwright) — the document-root rule

The CI browser config boots the **Next app** (`webServer: node tests/e2e/start-server.mjs`).
A spec that walks static marketing routes (`/blog/*`, `/team`, `/404`, `/sessions/*`)
through that server tests the APP's pages, not the shipped `site/*.html` — `.nav .nav-drop`
matches 0 elements and hundreds of assertions fail for a reason unrelated to the product.
This is what froze deploys: the red suite sat in front of the deploy step in the old
single-job workflow, so `Deploy to Coolify` never ran.

- Serve the site inside the spec and navigate to the absolute static origin:
  `tests/browser/helpers/static-site-server.ts` -> `serveSiteStatic(SITE_DIR)` in
  `beforeAll`, `staticOrigin() + route` in `page.goto`. The helper binds an ephemeral
  port, so specs do not collide.
- Pin the viewport when the assertion depends on it:
  `test.use({ viewport: { width: 390, height: 844 }, isMobile: true })`. The CI config is
  desktop 1280x720, so mobile-accordion assertions silently ran at desktop width where
  the hamburger is hidden.
- Never click an element the product hides on purpose. `.zarya-page .chat-toggle{display:none}`
  is deliberate; guard on `isVisible()` / `count()` and assert the hidden state instead of
  clicking a 0x0 element, which burns the FULL test timeout per case (18 zarya pages).
- Never filter a localized page's nav by an English label ("Practice") — take the first
  dropdown, `:scope > a`.
- Iterate on one spec/route, not the suite:
  `pnpm exec playwright test tests/browser/nav-behavior.spec.ts --project=chromium -g "@ /$"`.
  A single spec file runs in ~1-2 min locally; the full `pnpm test:browser` is ~9 min in CI
  (was ~22 before the static-serving fix) and is the only honest full-suite verdict.
- Re-run once before calling a spec broken: a timing failure can flip to green on the next
  run (mobile-nav zarya went 16/18 -> 18/18 with no change).
- The suite has its own workflow (`.github/workflows/browser-tests.yml`) triggered on
  `tests/browser/**`, `tests/e2e/**`, `site/**`, `playwright*.ts`, `package.json`. It must
  never sit in front of the deploy step again.
- **Triggering is not running.** That workflow ran only `pnpm test:browser`
  (`playwright test tests/browser --project=chromium`), so a spec added under `tests/e2e/**`
  triggered it and then executed nothing — and `fast-coolify-deploy.yml` filters on app paths
  (`server.js`, `src/**`, `app/**`, `data/**`, package/lock/Dockerfile), so a spec-only change
  got no verdict anywhere. Adding a spec under `tests/e2e/` means adding the step that runs it.

## Which gate runs which suite — and did your spec actually run?

Three non-overlapping suites, each with its own trigger:

| Command | Runs | Fired by |
|---|---|---|
| `pnpm test` | `node --test` over `tests/*.test.{js,mjs}`, minus `! -name '*e2e*.test.js'` | the deploy lane's offline gate; note the exclude pattern skips only `*e2e*.test.js`, so a `tests/*-e2e.test.mjs` lands in the unit gate automatically |
| `pnpm test:e2e` | `pnpm build && pnpm test:e2e:api && playwright test tests/e2e --project=chromium` | `fast-coolify-deploy.yml`, app paths only |
| `pnpm test:browser` | `pnpm build && playwright test tests/browser --project=chromium` (via `playwright.config.ts`, not the static config) | `browser-tests.yml` + the deploy lane's report-only browser job |

Before claiming a new test is "in CI", map script to workflow and to path filter:

```bash
grep -rn "playwright test\|test:e2e\|test:browser" .github/workflows/   # who runs what
grep -n -A12 "^on:" .github/workflows/<that-workflow>.yml              # will MY path trigger it
```

Then read the run's PER-STEP verdicts (`gh run view <id> --json jobs`) and confirm your step
name carries a real conclusion — a green run can mean your spec was never invoked.

Spec-work notes:
- **Locators break on the UI, not on the assertion — two rules stop most of it.** (a) `components/dashboard/*.module.css` class names are hashed at build time, so `.assetMeta` matches nothing and the test reads as a permanent 0; use `[class*=assetMeta]`. (b) Pass `exact: true` on `getByRole(..., { name })`: the dashboard keeps adding buttons whose labels are substrings of existing ones (`Services` vs `Practices and services`, `Save` vs `Save draft`), so a non-exact locator that passed yesterday starts throwing a strict-mode violation the moment the neighbouring panel gains a similar label. Practitioner editor/queue specifics: `tantrastudio-bookings` → `references/practitioner-onboarding-and-review.md`.
- A run that dies with `Executable doesn't exist at .../ms-playwright/chromium_headless_shell-<rev>/...` is a missing browser revision, not a broken suite — `pnpm exec playwright install chromium` from the repo root, then re-run (the repo pins an older revision than other projects on this machine).
- Run pnpm/playwright from a clean lane worktree by symlinking deps instead of installing:
  `ln -s /Users/maxpetrusenko/Desktop/Projects/tantraStudio/node_modules <worktree>/node_modules`.
  Untracked worktree artifacts (that symlink, `test-results/`) must never be staged.
- The public chat widget hardcodes the app host in `site/assets/chat.js`, so a browser-level
  widget spec cannot repoint it: intercept that URL with `page.route`, forward the
  byte-identical POST body to the local app, and fulfil with the app's real response — never
  synthesise a reply. `tests/e2e/start-server.mjs` runs `pnpm build` itself when
  `.next/BUILD_ID` is missing and the config's `webServer.timeout` is 120s, so in CI put a
  build before a spec-only step or the build races the timeout.
- **A FIXED PORT IN A SHARED TREE HANDS YOU A LEFTOVER SERVER.** `playwright.config.ts` reads `PLAYWRIGHT_PORT` (default 3311) and sets `reuseExistingServer: false`, so ONE stale `node tests/e2e/start-server.mjs` — left by another lane, or by your own earlier run that timed out — makes the entire spec file die with `http://127.0.0.1:3311/api/status is already used`. That reads like a broken suite and is not one. Give each run a port nobody else holds: `PLAYWRIGHT_PORT=3441 npx playwright test tests/e2e/<spec> --project=chromium`, and before killing the holder confirm the cmdline really is a test server (`ps -p <pid> -o command`), because the same port family also serves local previews pointed at the DIRTY tree.
- Verify a gate both ways when you add or change one: run it against the pre-fix input (must
  fail) as well as the fixed input (must pass), e.g. restore the broken file with
  `git show origin/main:<path> > <path>`, run the gate, restore your version from a copy.

## Auth / login routes: the local smoke that needs no real account

Auth routes are testable end-to-end without a browser session or production contact, but only if you
respect four things that make the naive recipe silently meaningless: a production boot needs
`pnpm build` first, a FIXED PORT will hand you a stale leftover server from a previous audit run
(another worktree's code answering your requests), the invite token exists only inside `inviteUrl`,
and `/api/me` returns `401` even with a valid machine admin token so it cannot be your token check.
Full recipe, exact env block, expected statuses and the GoTrue inspection command:
`references/auth-and-login-operations.md`.
