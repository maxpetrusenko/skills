# Flaky suites, and gates that don't gate

Hard-won on 2026-09-16. Two lessons, both about the same failure shape: a green
signal that doesn't mean what it looks like.

## A "flaky" browser test found a real authorization hole

Symptom: a suite passed ~50% of the time. The failing test asserted that access is
REFUSED without a valid credential. It read as cross-test state leakage.

It was not. Two real product bugs were hiding behind it:

1. **A process-global identity memo outliving its token.** `src/auth-me.js` cached
   "who is this token?" in a Map keyed by the token STRING with a flat 60s TTL. The
   cache entry had no cap at the token's own `exp`, so **an expired access token kept
granting access for up to 60s after expiry** — no refresh needed. The gate log showed
   `identity {cache:"hit", expired:true}` immediately followed by
   `resolve {hasAccess:true, hasRefreshCookie:false}`. Fix: cap the entry at
   `min(now + 60s, token exp)`.
2. **A credential handoff that silently never happened.** `storeAuthToken` dispatched a
   fire-and-forget `POST /api/auth/session` BEFORE `setAuthCookie`, and that route
   authenticates from the access cookie — so the request raced the cookie write, came back
   `401`, and **the server never received the refresh credential at all**. Fix: stamp the
   cookie first. Symptom to look for in a trace: `POST /api/auth/session ck[none] -> 401`.

### Method that found it

- Ran the failing test ALONE. Passed → not a deterministic product bug... which was wrong.
  It only *passed alone* because alone it wasn't racing anything. Absence of a repro is not
  absence of a bug.
- Read the failure's **network trace** instead of the test's fixtures: the failing run had
  **no 302 at all** and a `200` on the gated route. That's an admitted request — a test-state
  theory can't explain it. *Always check whether the refused thing was actually refused.*
- Reproduce under LOAD. The leak only showed on a loaded box (load ~12): 3 of 5 runs red
  under load vs 0 of 5 idle. `for i in $(seq 7); do node -e 'const t=Date.now();
  while(Date.now()-t<1800000) Math.sqrt(Math.random())' & done` reproduces it.
- Non-vacuity: remove the provider's refusal and confirm BOTH security tests go red.
- Prove the fix: 10 consecutive green runs under load. One green run proves nothing.

### Harness isolation rules that fall out of this

- **Mint a unique credential per mint** (a `jti`), never deterministic tokens. Deterministic
  JWT payloads with second-resolution `exp` are byte-identical within a second, so any
  string-keyed cache answers for the "other" token.
- Enumerate **process-global caches** in the app before blaming the test fixtures.
- Serial suites sharing one booted server + stub + store leak through the APP, not the browser.
- **Kill the burners and stray servers when you're done.** Leftover `while(...)` CPU workers
  hold load ~14 and starve the next run; a stray `start-server*.mjs` holding the webServer port
  makes every later run die before it starts.

## A push gate that treats empty output as success

`... | grep -q failed || push` is not a gate. When the suite dies BEFORE printing a summary
(port already in use, server never booted), the output is empty, `grep` finds no "failed",
and the push proceeds — having verified nothing. It happened twice in one session.

Rules:

- Assert a **positive** signal: `grep -qE "[0-9]+ passed" && ! grep -q "failed"`, or check the
  exit code of the test command itself.
- Treat **empty output as failure**, not success.
- Never put the push in the same shell command as the tests unless it is genuinely
  conditional on their exit code. `cmd1; cmd2` is not gating; `cmd1 && cmd2` is.
- Separate the verification call from the push call when the stakes include auth, money, or
  anything user-visible: run gates, LOOK at the result, then push.

## Pushing to main on this repo

- A push to `main` deploys via `build-push-image.yml` (GitHub runner → GHCR → host pre-pull →
  Coolify pull). `fast-coolify-deploy.yml`'s deploy job is **manual-dispatch only by design**;
  seeing it "skipped" on a push is correct.
- The Contabo builder is overcommitted: expect 1–3 failed attempts before a successful build.
  **A red build there is not evidence of broken code** — rerun before diagnosing.
- A `Live Golden-Path Handoff Gate` failure that says *"the deploy job concluded 'failure' —
  the live contract cannot be graded"* means the DEPLOY failed, not production. It is the gate
  correctly refusing to certify a build that never shipped.

## Identifying WHICH test failed — never grep the run output for failure WORDS

`pnpm test` here also runs a Python checker whose SUBJECT is booking failures, and it prints
`✅ Got 1 failure as expected` when it is GREEN. So grepping a run's output for `failure`,
`expected` or `not ok` matches a passing test's subject text and sends you hunting a failure that
does not exist — it did, twice in one session. Get "did this run fail" from the runner's own
summary (`ℹ tests` / `ℹ pass` / `ℹ fail`), then get "which test" from a failing run's own marker
(the `✖` line), never from a word match in the transcript.

- **An intermittent `fail 1` is a question, not a nuisance.** Re-running until it goes green is how
  a real defect ships. Capture each run's full output to a file (`pnpm test > /tmp/run-$i.log`) so
  the one bad run out of five is still inspectable, and read the NUMBER: a lower `tests` total means
  a test FILE failed to load (a different bug from a failed assertion, and usually environmental),
  while an unchanged total with `fail 1` is an assertion.
- **Attribute a flake to load before attributing it to code.** This box carries sibling agents'
  builds and suites. Green 4/4 while quiet and red under contention is load, not product — but say
  what you observed and say plainly what you could NOT identify. "It passed on re-run" is not a
  diagnosis, and a gate that refused to push on a real `fail 1` was correct to refuse.
