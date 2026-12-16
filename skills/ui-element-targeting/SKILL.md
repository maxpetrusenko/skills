---
name: ui-element-targeting
description: "Use when a UI change or layout complaint arrives as a paste, screenshot or a rect, not a path."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [frontend, ui, tailwind, code-search, refactor]
    related_skills: [codebase-inspection, verify-code-changes]
---

# Targeting a UI element the user described by pasting it

Use when the user asks for a UI change ("remove this", "hide that", "make this narrower", "this tooltip is off / clipped / floating away from its field") and the only description is a PASTE: the block's visible text, a DOM class string, a screenshot path, or a geometry complaint about something they are looking at in the running app. Neither half names a file. The job is to turn the paste into one element in one file, prove it is the element they mean, change the smallest thing, then MEASURE the result rather than eyeballing it.

## Procedure

1. **Search three places, not one.**
   - Committed truth: `git grep -l "<distinctive phrase from the paste>" origin/main`
   - Working tree, untracked files included: `timeout 120 rg -l -g '!node_modules' -g '!.git' "<phrase>" .`
   - History: `git log --all --oneline -S "<phrase>"` (finds strings that only ever existed in a snapshot commit)
   A phrase matching no branch is NOT absent: when the user runs the app from a dirty checkout, the thing they see can exist only as an UNTRACKED file. Read it; never answer "not found".
2. **Bound every recursive search.** A bare `grep -r` over a real app tree does not finish — it walks `node_modules`, extra checkouts and scratch dirs. Always pass a `timeout` and `-g '!node_modules'`. `git grep` needs SEPARATED flags: `git grep -l -i <pat> <rev>`; a clustered `-lin` exits with "did you mean `--lin`" and no results.
3. **Identify the element by class fingerprint.** `rg` the most distinctive token from the paste — a `shadow-[…]` value or a one-off utility beats `border` or `p-4` — and list every candidate line. A shadow value is usually unique per container and is the fastest route from a paste to a `file:line`. **Pass `-F`/`--fixed-strings` for any Tailwind arbitrary value**: the brackets, parens, `+` and `%` in `md:grid-cols-[180px_minmax(0,1fr)]` or `w-[min(92vw,640px)]` are regex syntax, so a bare `rg`/`grep` either matches nothing or matches something else and reads as "the class is not in the code". The same flag is what makes a class-string assertion in a shell probe trustworthy.
4. **Disambiguate on the OVERRIDE token, not the shared ones.** Wrapper components merge a base class list with the authored tail, so base tokens repeat on every instance and prove nothing (authored `className="p-0 text-on-surface"` plus base `rounded-… p-5 shadow-…` renders both `p-5` and `p-0`). The token that DIFFERS between candidates is the discriminator:

   | Paste tail | Verdict |
   |---|---|
   | `bg-panel p-0 text-cream` | the wrapper component (`Card`/`Surface`), authored `p-0` beating base `p-5` |
   | `bg-panel p-4 lg:p-6 text-cream` | a hand-written `<div>` — typically a preview/embed container |
   When two containers differ only by padding, `p-0` versus `p-4 lg:p-6` is the entire question. Take one, and say which and why.
5. **Count MOUNT POINTS before removing anything.** `rg -n "<ExportSymbol>" app/ components/ tests/` — a component that exists in the tree is not a rendered feature, and may have exactly one mount. Removal = the JSX block plus its now-unused import. Check every mount first: the same component is often reused on two surfaces and only one is the one they mean.
6. **Leave the component file when a test reads its SOURCE TEXT.** Contract tests that string-match a component's markup red the gate if the file is deleted, while unmounting it changes no assertion. Keep the file and its exports; delete only the render site. Same rule for the data the removed editor owned: a hidden field is still loaded, saved and asserted elsewhere — cut the JSX, never the plumbing (a `draft.<field>` in a save payload, a schema key, an API param).
7. **Read the paste as an enumeration.** Parts the user listed alongside the target usually go too ("… and related", a nested legacy/import block, a helper link). Remove what they named together and state which sub-blocks went with the outer container.
8. **Verify.** Typecheck (`npx tsc --noEmit`) with no new errors; re-`rg` the symbol to prove zero mounts remain; then say whether a rebuild is needed. A dev server on their machine (`lsof -nP -iTCP:3000 -sTCP:LISTEN`, `.next/dev/` present, `.next/BUILD_ID` absent) hot-reloads the DIRTY tree, so the change shows on refresh — and that means the tree you edited is the tree they are looking at, not a clean worktree.

## One control, two surfaces: remove it from both, and extract the primitive

Max's standing rule: when a field or a label exists on more than one surface, the change is not done until
every surface agrees — and markup authored more than once becomes a component, never a third copy.

- **"Remove this field" means every surface that EDITS that value.** A practitioner-facing tab and the
  studio-side detail pane usually mirror the same record. Find the siblings before editing: grep the
  visible label, the field key, AND the shared copy key across the app
  (`rg -n 'help\("<copy.key>"\)|<label text>' app components`). Removing it from the one surface in the
  screenshot and leaving the mirrored editor behind reads as a bug on the owner's next pass.
- **On the sibling surface, the bigger risk is the save payload — see step 6.** The mirrored form
  usually submits the WHOLE draft, so the field must stay in its draft state and payload: it writes
  back the value it was seeded with (a no-op) instead of blanking something the user already set. Cut
  the JSX and the copy, not the plumbing.
- **Delete the orphaned copy key in the same commit.** A help/description string only one surface
  rendered is dead weight the moment that surface stops rendering it, and leaving it contradicts "one
  home for the copy". Confirm nothing else references the key first, then remove it.
- **Repeated label+tip (or row/section) markup gets EXTRACTED, not patched twice.** Write it once as a
  shared primitive under `components/ui/` (label + tip + row/section layout in one module) and route
  every surface through it in the same change. A second surface gaining a capability for free — a select
  that had no tip because its component lacked the `info` prop — is the proof the extraction was right.
  Max's rule verbatim: reuse over one-off, "so if it's not, make it components".
- **Pin the reuse in tests so it cannot creep back.** Assert the surface imports the shared primitive,
  and `assert.doesNotMatch` on each surface for the tooltip render (`InfoTooltip`) and for the label's
  type-style string. Without those, the next agent re-authors the markup locally and every future fix
  has to be made N times.
- **Two surfaces also means two renders to prove.** A stub-auth render of each route (the user-facing
  page and the studio pane) reading the shared row's markup count, the section titles and the tip count
  is enough — report both numbers, not the one you happened to have open.

## When the paste is a screenshot path

The user pastes a path like `…/Desktop/Screenshot 2026-09-17 at 5.42.17 PM.png` and one line of complaint. Three things bite before you can even see it:

- **A hand-typed screenshot path can be wrong even when the file exists.** macOS builds screenshot names with a NARROW NO-BREAK SPACE (U+202F) before `AM`/`PM`, so a normal space in a path you typed gives `No such file or directory` (and the vision tool reports `media file not found`). Glob it instead of retyping: `cd ~/Desktop && f=$(ls -1 Screenshot*5.42* | head -1) && cp "$f" /tmp/ui-issue.png`, then load `/tmp/ui-issue.png`. The Desktop is also TCC-protected for some tools — copying into `/tmp` sidesteps both.
- **Read the WHOLE frame, including what is NOT the app.** A browser screenshot carries the window width, an open DevTools pane (which is usually what made the window narrow enough to break), the tab strip, and which of several duplicate triggers opened the panel. Those details are the difference between "the dialog is ugly" and "this dialog clips at that width".
- **The clipped text IS the finding.** A leading fragment (`ITE QUEUE` for `Invite queue`, `dd practitioner` for `Add practitioner`) tells you the element is off-screen on the LEFT: read it as a geometry problem and go find the positioning class, not the copy.

## Measuring layout instead of eyeballing it

A screenshot proves a layout is wrong; it never proves it is fixed, and it cannot give you the number. For a geometry complaint, pin the viewport and read the rects in a real browser: launch Chromium headless (`--headless=new --remote-debugging-port=9334 --window-size=900,700 --user-data-dir=/tmp/chrome-measure`), connect over CDP (`Emulation.setDeviceMetricsOverride` for the width, `Runtime.evaluate` with `returnByValue` for the clicks and the measurements), and quote the reading — `{position:"fixed", left:436, right:1076, width:640, centred:true, inside:true}`. Measure the BEFORE state the same way by setting `el.className` back to the old classes, measuring, and restoring: an anchored popover measured `left:1385, unclipped` at a 1512px window and is the same code that clipped on the owner's narrower one, which is what makes the root cause a claim instead of a story. Match a trigger button case-insensitively (`/invite/i`) — at narrow widths headers collapse buttons to icons and an exact-text match finds nothing.

**The fix for a wide anchored panel is a dialog, and the fix needs a pin.** A panel wider than roughly a third of the window cannot survive being anchored to a trigger that sits anywhere else on the page: convert it to `fixed inset-x-0 top-[5vh] mx-auto max-h-[86vh] overflow-y-auto w-[min(92vw,<px>)]` with a `fixed inset-0` backdrop, outside-click AND Escape close (register and remove the `keydown` listener), and `role="dialog"`/`aria-modal="true"`. Then stop the class from drifting back with a `node:test` that reads the component source and asserts `doesNotMatch(/absolute right-0 top-1[0-9]/)` plus the dialog classes and the Escape handler — the same source-text assertion style this library already uses for contract tests.

**Do not let a login stop the measurement.** An app that ships browser-test identities already carries
everything needed: start its auth stub (`STUB_SUPABASE_PORT=3420 STUB_SUPABASE_ANON_KEY=<stub-anon-key>
node tests/e2e/start-supabase-stub.mjs`), seed a scratch store with the fixture accounts
(`seedTestAccounts(seedData())` from `tests/e2e/seed-test-accounts.mjs`), boot the app in DEV mode
against the stub (`NODE_ENV=development SUPABASE_URL=http://127.0.0.1:3420`, no production build), mint a
session token from the stub's control endpoint (`GET /__control/token?email=<fixture>`), and set it as
the app's session cookie on that origin before opening the gated route — the dashboard then renders as
that identity. Two traps in the harness: a per-project dev-server lock refuses a second `next dev`
while the lane's preview server is up (kill it first), and cookie scoping means you must navigate to the
origin before setting the cookie. Ask the owner to log in only once this path is closed.

**A `fixed` element inside a real app shell is not positioned against the viewport.** Shells commonly
carry `backdrop-filter`/`transform` on an ancestor, and that ancestor becomes the CONTAINING BLOCK for
every `position: fixed` descendant, so viewport coordinates written into `left`/`top` land somewhere
else entirely (measured: inline `top: 515px` drew at viewport y=292 with the containing block's origin
at y=-223 — a tip ~300px off its icon while every number in the source looked right). **ESCAPE THE SUBTREE FIRST — ORIGIN ARITHMETIC ALONE STILL CLIPS.** The same ancestor that becomes the
containing block also still owns its `overflow`, so a Card with `overflow-hidden` cuts the panel off at
its own top edge no matter how right the coordinates are: an overlay that is measured correctly and
then cut off is not a rounding problem, it is a clipping-context problem, and chasing numbers will not
end it. Render the panel through `createPortal(panel, document.body)` (React) at a generous z-index
(`z-[9999]`; the shell has its own scale) and no ancestor can clip or stack over it. Do that BEFORE
measuring, not after: outside the shell the containing block is the viewport, so the placement code
that subtracts an origin still works and simply reads origin 0,0.

Diagnose the geometry when you cannot escape (or to prove what you escaped): park the element at
`left:0;top:0`, read its `getBoundingClientRect()` to learn where the containing block actually
starts, compute the placement in viewport coordinates as usual, then write `left - origin.left` and
`top - origin.top`; the clamp and the gap use that same origin. A one-shot
placement also goes stale the moment the page moves under it: a `window` scroll listener misses an
animated `scrollIntoView` (the scroll settles AFTER the panel renders), so re-place while the trigger's
rect changes — a `requestAnimationFrame` loop that exits on close — rather than trusting one event.

**Scope every measurement to the element you actually triggered, and confirm the panel you are reading
belongs to that trigger.** Instances of the same component each keep their own open state, so an
unscoped `document.querySelector('[role=tooltip]')` returns the FIRST one in document order and a loop
measures that same stale panel every iteration — identical rects across a dozen triggers is the tell
(`b.parentElement.querySelector(…)` is the scoped form). **Escaping the panel to `document.body` flips
that scoping**: the scoped lookup returns null because the panel is no longer under the trigger, and a
probe that still uses it reports "never opened" for a panel that is open and correctly placed — switch
the probe to the document-level lookup, which is unambiguous again while only one tip can be open at a
time. Read a row's label from a node, not from
`cell.textContent`, which swallows the panel's own copy, and compare rects BEFORE and AFTER the change:
a number that looks plausible is not evidence of the right anchor.

**When a session CLI is the instrument, respect its shape.** A `--session` browser CLI's `eval` does not
await a returned promise (it serializes to `{}`), so act in one call and measure in the NEXT call with a
shell `sleep` between; a hover-revealed panel ignores `.click()` and needs a dispatched
`PointerEvent('pointerover',{bubbles:true})`; `screenshot <path>` is how the PNG reaches disk for a
vision read. `requestAnimationFrame` is throttled in a hidden/headless tab, so validate a rAF-driven
reposition from the initial placement or a real scroll, never by waiting on a frame. Its `hover` takes
an ELEMENT INDEX from `state` (only `click` accepts `x y`), so a faithful hover is three calls — `state`
to find the trigger (its `aria-label` is how you spot a row of identical `(i)` buttons), `hover <index>`,
then a separate measure after a shell `sleep`.

**PROVE THE PANEL IS PAINTED, NOT JUST PLACED — AND TURN OFF `pointer-events-none` TO DO IT.** A panel
with no ancestors but the body, a rect inside the viewport, and hit-testing that returns the panel at its
top-left, top-right and centre is the only evidence that nothing clips or covers it. There is one trap:
tooltips are usually `pointer-events-none`, so `document.elementFromPoint` at any point over them returns
whatever is BENEATH and reports "covered" for a perfectly visible panel. Set `p.style.pointerEvents='auto'`,
hit-test the three points, and restore the inline value — including the top-edge points, because that is
where a card clip bites.

**Screenshot the FIXED state and read it with vision.** Rects prove the relationship (6px above the
trigger, left-aligned, inside the viewport); they cannot see cramped wrapping, clipped copy or overlap.
Save the PNG and load it with the vision tool, asking whether the panel is cut off, attached to the
field it describes, and whether anything is cramped or misaligned — that pass is what turns "the numbers
moved" into "the formatting is right", and it is worth quoting as its own clause.

## Pitfalls

- **Never commit or push someone else's untracked WIP to make a UI tweak visible.** Edit the working tree so the running app reflects it, report it as an uncommitted change with `file:line`, and let the lane that owns those files ship them. Staging unrelated dirty files drags their work into your change.
- **A red test in a shared tree is usually a sibling's in-flight state, not your edit.** Before owning a failure, check whether the failing assertion or its target exists at all on the remote main (`git show origin/main:<path> | grep -n <symbol>`). A page switched to a new component while the contract test still expects the old one fails regardless of your change — and that check answers "did I break it" without reverting anything in a tree other agents are working in.
- **Do not equate "not on the branch" with "does not exist", nor "the component exists" with "it renders".** Both mistakes produce confident, wrong answers: hiding a working feature, or claiming one is gone when it is mounted in the one place you did not grep.
- **When the paste could mean two adjacent containers, do not silently guess.** Pick the one the class tokens support, keep the change reversible (one JSX block), and name the alternative plus the token that distinguishes it, so a 30-second flip is possible. Guessing wrong on a visible surface costs more than one sentence of hedge. Do not block the task with a question when the change is one reversible block.
- **Removing a field/row reddens the source-text CONTRACT TESTS that pin it — grep the whole test tree for the field name before you run the suite, and invert those assertions.** A `node:test` that reads the component source and asserts the row's setter (`updateDraft("<field>")`) fails the moment the JSX goes, on a shard you did not look at. Change it to a `doesNotMatch` guard in the same commit, so the removed control cannot quietly come back, and keep the save payload round-tripping the stored value — cutting the plumbing too can blank real data on the next save. Those assertion bodies are full of regex escapes, which is where per-line patching fails: an escape-drift refusal or a fuzzy match reporting a no-op "already applied" while the stale line is still there. Re-read the file, then rewrite the whole test with `write_file` rather than fighting the matcher line by line — and after any refused edit, re-read before retrying so you are patching live text.

## Reporting shape

Lead with what was removed and the `file:line`; then what remains on that surface and which control now owns the behaviour; then the proof (typecheck result, zero-mount grep, whether a rebuild is needed); then one line naming the alternative interpretation and how to flip it. Keep it short — the user is comparing it against their screen.
