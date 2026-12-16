---
name: review-handoff-and-runtime-proof
description: "Use when handing off review work or proving a path."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [verification, review, local-review, dev-server, cors, evidence, handoff]
    related_skills: [website-build-and-edit, clean-checkout-ci-gate-debugging, tantrastudio-whatsapp-agent, correctness-audit]
---

# Review hand-off and runtime proof

## Trigger

Use when the user asks to review work ("show me a URL", "what will they see", "is it live"), when a change
has **no preview deploy**, and whenever you are about to claim a runtime path works: a page that mints a
URL, a video that plays, a prompt that gets assembled, a message that sends. Also use when the honest
answer is a locally-running environment rather than a live link.

Adjacent skills own their own territory and stay authoritative: the site contract and gate checklist live
in `website-build-and-edit`, gate/CI forensics in `clean-checkout-ci-gate-debugging`, the TantraStudio
reply loop in `tantrastudio-whatsapp-agent`. This skill owns the bring-up and the evidence standard.

## The rule that governs everything

**Prove the ARTIFACT, not the source.** The file you edited is not what ships. A prompt is assembled at
runtime from several documents, a player mints its URL on a click, a page is served by whatever the deploy
step actually published. Assert on the bytes the pipeline produces:

- **A prompt:** run the builder out of the INSTALLED script and print the assembled string, not the source
  document. A character slice on a persona once cut every course fact while the file on disk stayed
  perfect, and a harness that read that same file was structurally blind to it — so "the file is correct"
  is not evidence, and neither is a green harness that reads source.
- **A URL:** mint it, then fetch it and check status, content type and a real byte range.
- **A page:** fetch what the server serves, not the file you wrote.

Corollary: **one source of truth per assembled artifact.** Two code paths that each hand-assemble the same
context will diverge, and the rarely-taken path is the one nobody maintains. Its hardcoded facts will be
the stale ones — make every path load the same inputs, and keep internal rates out of anything a customer
can read.

## The adjacent case: "is this built?" about a mock or prototype

A presearch/design mock is a single self-contained HTML file — no server, no URL, its own tab switcher
and fixture data. Do not run the Step 1-5 bring-up for it, and do not answer from its source: the question
covers TWO surfaces and answering only one is the miss.

1. **The artifact.** Open the file directly and read the rendered DOM:
   `browser-use --session <name> open "file:///<abs path>"`, then `browser-use --session <name> eval
   "<expression>"`. Keep each `eval` a SINGLE expression chained with `.map(...).join(...)`, and if one
   returns an empty result, re-open the file and retry before concluding anything about the page. Then say
   WHICH tab/screen carries the thing he could not find: these mocks open on a tab that legitimately has no
   chrome, and that alone is why it reads as unbuilt. Enumerate every tab AND every fixture record the mock
   defines and report the count you checked — the default selection is the hand-written branch and looks
   right while the derived ones are empty.
2. **The real product**, separately, from `origin/main`: `git show origin/main:<path>`,
   `git cat-file -e origin/main:<path>`, `git ls-tree -r --name-only origin/main`. Never the working tree.
   If the mock ships its own order-of-work list, cite the step and its started / not-started flag.

When the mock has BOTH a builder and hand-written frames, rebuild the frames through the builder: a
hand-written frame can display a state the builder cannot produce, so the demo contradicts the code and
that contradiction is what he reacts to first.

## Step 1 — is there a preview deploy at all?

Do not promise a preview URL. Read the deploy workflow from `origin/main`, never from the working tree, and
check both its triggers and the guard on the deploy step:

```bash
git show origin/main:.github/workflows/<deploy>.yml | sed -n '/^on:/,/^concurrency:/p'
git show origin/main:.github/workflows/<deploy>.yml | grep -nB4 'pages deploy\|deploy site'
gh run list --workflow=<deploy>.yml --limit 6 --json event,headBranch,status,conclusion
```

A step guarded `if: github.event_name != 'pull_request'` means PRs deliberately publish nothing — the
workflow still appears in the run list, so its presence is not evidence of a preview. A stale local copy of
that file is how you conclude the opposite of both facts.

## Step 2 — bring the branch up locally

Run the branch's OWN tree from a worktree cut off `origin/main`, and serve the pages and the API from ONE
origin. Do not use two ports: see the CORS pitfall. `scripts/local-review-proxy.py` serves a Pages-style
static directory and proxies `/api/*` to the branch's app:

```bash
cp -r site /tmp/reviewsite          # scratch copy, then rewrite absolute API hosts to /api/... THERE
cp scripts/local-review-proxy.py /tmp/    # from this skill
python3 /tmp/local-review-proxy.py /tmp/reviewsite http://127.0.0.1:3311 8080
```

Never edit the branch's committed files for a review; a review must not leave a diff that reads as a
product change.

## Step 3 — scrub the environment

A repo's `.env.local` is usually a shared multi-project file. Passing it wholesale is how a review instance
reaches production state or another project's bucket. Extract only what the code path needs, override the
ambiguous names, blank the remote-state and database variables, point storage at scratch, and `chmod 600`
the result. Worked example: `references/app-bringup-env-hygiene.md`.

Also read the EFFECTIVE env when the thing under review runs on a schedule: a crontab line's inline flags
can be overridden by a file the script sources afterwards, so a job that reads as dry-run in `crontab -l`
can be live.

## Step 4 — prove it, then split the evidence

Walk the real path, in this order, and keep the outputs:

1. the page returns 200 and the element you care about exists — read the DOM, not a screenshot
2. the API answers 200 with the payload the page needs
3. the asset behind it is genuinely reachable (byte range → 206, correct content type, plausible size and
   duration; `file` on the downloaded bytes)
4. the negative cases still refuse — not-entitled returns its 401 and never touches the backing store, and
   a forged entitlement flag in the request body is inert
5. run the repo's own test suite and its own gate; quote the numbers

Then split the report into **what you proved** and **what you could not**, with the discriminator that tells
a harness limit from a product defect. A browser that reaches only allowlisted hosts is the common case:
fetch a control host from inside it (`https://example.com`) — if the control fails too, the block is the
harness, so say that plainly instead of reporting a failure of the branch, and name the one action that
closes the gap ("open it in your own browser and press play").

## Step 5 — the hand-off

Give absolute paths and exact URLs, not descriptions of them. Name the servers you started and how to stop
them. State explicitly what was NOT merged or deployed, and that merging is a separate instruction you are
waiting on. When a component hardcodes a production host, say that it must ship together with the app, and
what the degraded path is if it ships alone.

## Pitfalls

- **A cross-origin fetch to a non-allowlisted origin returns 200 and the browser still blocks it.** The app
  echoes `Access-Control-Allow-Origin` only for allowlisted origins, so the mint succeeds server-side while
  the page's `catch` fires and the UI shows its generic failure text — which looks exactly like a bug in
  the branch. Confirm with `curl -H 'Origin: http://127.0.0.1:8080'` and look for the missing header, then
  serve same-origin through the proxy.
- **`python3 -m http.server` is not a review server.** It has no extensionless fallback, so a Pages-style
  `/sessions/thing` 404s and a 404 body contains none of the elements you are reviewing. The bundled proxy
  resolves `<path>.html` and a directory's `index.html`.
- **A wrong bucket or wrong store from an inherited env var is not a product bug.** If a minted URL points
  at an object that 404s, find out which env var chose the bucket before suspecting the code: read the
  component's own registry (a `bucketEnv`-style field is the canonical source) and override the inherited
  value, which a shared `.env.local` routinely fills with another project's name.
- **A programmatic click does not prove a player works.** `element.click()` grants no user activation, so a
  media `play()` promise rejects and the widget resets to idle — read as "playback is broken". Drive a
  trusted input event (the browser CLI's click-by-index path), and confirm the media element really issued
  the request (a `performance.getEntriesByType('resource')` entry with `initiatorType` set) before blaming
  the branch.
- **Never reproduce a text-level bug by retyping it.** Writing the "broken" line into a test command with
  shell escapes silently repairs the bug under test: a `d.get("ok")` inside a double-quoted `python3 -c
  "..."` is stripped to `d.get(ok)` by bash, and re-typed as `\\"` it becomes valid python that passes.
  Extract the literal bytes from the file (repr of the line, or have the harness `eval` the line it just
  read) and A/B on those. Scanning for the class has the same trap: walk each occurrence only to the first
  UNESCAPED quote and `compile()` it, because "up to the last quote on the line" compiles by accident.
- **Baseline the gate on `origin/main` before you change anything.** Run the repo's checker before and after
  and compare finding counts; `delta 0` is the claim you may make. When that baseline is already red on
  `main`, the gate is not protecting anything — report its pre-existing findings as a separate item rather
  than as your blocker, and do not merge on the strength of a gate that has never passed.
