# Editing CI workflow YAML in these repos (and the traps that cost four attempts)

These are rules, not anecdotes. Each came from a real breakage while installing an
automated negative control into a gate workflow.

## 1. Never slice a workflow file at a character — slice at the line start

Bug: to replace a step, I located the string `- name: X` and spliced up to the
next `- name:` occurrence. The leading whitespace of the FOLLOWING step lives
between those two indices, so it was deleted with the replaced text. That step
dropped to column 0, the file became invalid YAML, and **GitHub ran it with zero
jobs and failed instantly** — a signature that looks nothing like a step failure.

Signature to recognise: a run that completes in under ~25s, `conclusion=failure`,
**`gh api .../actions/runs/<id>/jobs` returns an empty array**, and no check runs.
That is an invalid workflow file, not a failing step. Fix: derive the file's real
step indentation, and insert/remove whole lines.

Repair by rebuilding from the **last known-good revision** and inserting one reviewed block, not by
more surgery on the already-broken file: each failed cut compounds the damage, and a merged invalid
gate file leaves EVERY run failing — including the runs you would use as evidence that it works.

## 2. Validate YAML locally before pushing, and assert structure too

```bash
uv run --quiet --with pyyaml python3 -c "
import yaml; d=yaml.safe_load(open('.github/workflows/X.yml'))
steps=[st for j in d['jobs'].values() for st in j.get('steps',[])]
assert any('My Step' in (st.get('name') or '') for st in steps)
print('ok', len(d['jobs']), 'jobs', len(steps), 'steps')"
```

PyYAML alone is not enough — invalid indent can still parse as a *different*
structure. Pair it with an invariant assert. In these repos every step line sits
at indent 6; assert it explicitly:

```python
bad=[(i,len(l)-len(l.lstrip())) for i,l in enumerate(open(f),1) if '- name:' in l and len(l)-len(l.lstrip())!=6]
```

**But parse-plus-indent is STILL not validity — see §7.** A file can parse, keep
every step at indent 6, and be rejected outright by GitHub.

**PyYAML resolves the bare key `on` to boolean `True`** (YAML 1.1 resolver), so any
script that walks a workflow's top-level keys must normalise it —
`norm = "on" if key is True else key` — or it reports a phantom *"unexpected
top-level key True"* on every valid file, and the trigger lookup must be
`doc.get(True, doc.get("on"))`. This is a false positive in the CHECK, not a defect
in the file, and it is precisely the kind of noise that gets a validator distrusted
and skipped — so fix the check before reporting anything it says.

## 7. Parseability is not validity: a deleted block leaves its children dangling, and YAML accepts it

Bug: to delete a `pull_request:` `paths:` filter I used a regex whose lookahead
stopped at the next indent-2 line. `concurrency:` sits at indent **0**, so the key
was swallowed while `group:` / `cancel-in-progress:` (indent 2) stayed behind,
now reading as children of the `on:` mapping. `yaml.safe_load` is perfectly happy —
it is just an extra key in a mapping — and the indent-6 invariant passes because no
step moved. GitHub rejects the file outright: **the workflow cannot run at all**, so
the required status check it backs is never reported and every PR on the repo
becomes unmergeable. That is the exact "required check that never runs" trap the
edit was made to eliminate, one file over.

Signatures: GitHub's own annotation **"This run likely failed because of a workflow
file issue"**, a run that completes in seconds with **zero jobs**, and a PR whose
`statusCheckRollup` is empty while `mergeStateStatus` is `BLOCKED`/`UNKNOWN`.

Rule: **validate structure, not parseability.** `manager/scripts/validate-workflow.py`
checks top-level keys against the real workflow key set, that **every key under
`on:` is an actual trigger**, that `concurrency` is top-level and has a `group`, that
every job has `runs-on` (or `uses`) and `steps`, that every step has exactly one of
`run`/`uses`, that `uses:` is `@`-pinned, plus the indent-6 invariant:

```bash
uv run --quiet --with pyyaml python3 scripts/validate-workflow.py <changed .yml files...>
```

It also carries a SEPARATE, non-fatal tier: `|| true` on a `run` step and
job-level `continue-on-error: true` print as policy warnings (fatal only under
`--strict-policy`). Keep those two tiers apart. They started as hard failures and
immediately flagged two advisory test lanes that are deliberately non-blocking —
noise, which is how a validator gets ignored and then misses the structural
breakage it exists for. Structural = GitHub refuses the file; policy = an opinion
about how to author it.

Run it over EVERY workflow in the repo after any workflow edit — one bad file is
enough to blind a repo, and the damage is invisible in a diff that looks like a
deletion you intended. When you delete a block, delete a LINE RANGE you have
printed and read, never a regex whose lookahead you have not traced against the
file's real indents; and after any block deletion, grep that no indent-2 line lost
its indent-0 parent.

A required check needs its workflow to run on every PR, so lifting a `pull_request`
path filter is correct — but it must be merged with a PR whose `statusCheckRollup`
**shows the check posting** (`gh pr view --json statusCheckRollup`). A "successful"
merge proves nothing here: `enforce_admins: false` lets the owner bypass the check,
so verify the check itself ran and passed on the fix PR.

## 3. A `run:` step inherits the job's working directory — override it or use absolute paths

mp's gate job sets `defaults.run.working-directory: nextjs`, and each root-oriented
step adds `working-directory: .`. A step without that override resolves
`.github/scripts/sd-check.py` to `nextjs/.github/scripts/sd-check.py`, and python
exits **2 with "can't open file"**.

**That exit 2 is indistinguishable from the validator's own exit 2 ("the gate
broke") and from a fixture the gate correctly rejected.** Always give the step the
same override its siblings use, and assert it exists before pushing. Relative
`--dir` / `--config` paths resolve against the **config's own directory**, not the
cwd — another way to read nothing and exit 2.

## 4. A negative control must assert the RIGHT non-zero

Exit 0 = passed. Exit 1 = findings. Exit 2 = the run broke (bad config, missing
file, empty surface). A control that merely asserts `!= 0` passes when the path is
misconfigured, which is exactly when you need it to fail. Assert exit **1** and
grep for the specific expected finding line (`[E] context-missing`).

Make the fixture self-contained: copy it to a scratch dir (`/tmp/x/index.html`)
and point `--dir` at that absolute path, so the control cannot depend on how a
repo path resolves from a workflow step.

## 5. Config edits: guard on the parsed key, never on the string's presence

Bug: I skipped inserting `coverage_optional` because `"coverage_optional" not in s`
was False — the name was already in the file **inside the comment explaining why
the key was needed**. The insertion silently did nothing while the same edit flipped
`report_only` to false. Result: enforcement switched on with the error still present.

Guard on the key: `re.search(r'(?m)^coverage_optional\s*=', s)`. Then assert with the
real parser (`tomllib` / `yaml`), not a grep:
`assert 'coverage_optional' in tomllib.load(open(cfg,'rb'))['gate']`.

## 6. Verify a workflow fix through the path that actually runs it

- A workflow-only change may not trigger on `pull_request` if the path filter
  omits the workflow file — so a green PR is not evidence. Include
  `.github/workflows/<this file>.yml` and the scripts the step runs in BOTH event
  filters.
- `gh workflow run <file>` needs the file to be valid **on the default branch**;
  it 422s with "Workflow does not have 'workflow_dispatch' trigger" while the file
  is broken there.
- Never merge on a run whose only signal is "completed". Check the JOB whose steps
  you changed, and read the step's executed output (filter out the `##[group]Run`
  echo of the script itself — `awk -F'\t' '$2=="<step name>"'`).

## 8. Reading a CI failure: did the job even run?

Three shapes, three different fixes, and only one of them is about the code:

| signal | what happened | where the reason lives |
| --- | --- | --- |
| run finishes in seconds, **zero jobs**, "This run likely failed because of a workflow file issue" | GitHub rejected the FILE — no run started | the file; see §7 |
| job finishes in seconds with `runner_id: 0`, **zero steps**, `log not found` | the job was rejected at STARTUP — no runner was ever assigned | the check-run annotation |
| steps present, logs retrievable | a real test or gate failure | the step output |

```bash
# was a runner ever assigned?
gh api repos/<o>/<r>/actions/jobs/<job_id> \
  -q '"runner=\(.runner_name) steps=\(.steps | length) \(.started_at) -> \(.completed_at)"'
# why it was refused — the ONE place GitHub writes it; the log is absent by definition
gh api repos/<o>/<r>/check-runs/<id>/annotations -q '.[] | "[\(.annotation_level)] \(.message)"'
```

The check-run id is on the job (`check_run_url`); the annotations endpoint is also reachable
from the commit (`/commits/<sha>/check-runs`). Measured cause of the zero-step shape:
**private-repo Actions minutes**. When the account's minutes or spending limit run out, every
private-repo job is refused at once — gates, scheduled jobs and the deploy pipeline — while
**public** repos keep running on free minutes. An account-wide event therefore looks like a dozen
unrelated CI bugs. When workflows in *different* repos start failing within the same minute, check
the account before the YAML, and never report a private repo's gate as working on the strength of a
public repo's green run.

**A browser-test job failing on one route out of hundreds is telling you about that route.**
Playwright's `locator.click: Test timeout` whose retry reason is *"waiting for element to be
visible, enabled and stable"* with **no interception** means the element never settles: a
page-LAYOUT defect, not flakiness and not a missing element. Measured: unwrappable long tokens
(table cells, prose) widened the document so a `position: fixed` launcher's box kept changing frame
to frame; the fix was CSS (wrap the long tokens), never a loosened assertion. The cheapest probe is
a diff of the failing route's markup and styles against a passing sibling — the one page carrying
`<table>` in a 121-page site was the one route failing — before touching the test.

**A missing binary on a self-hosted runner is a provisioning gap, not a defect in the page.** Measured:
a browser-test job failing with `spawnSync ffmpeg ENOENT` was the runner having no `ffmpeg`, not flaky
coverage and not broken markup. The tell is an error naming a TOOL rather than asserting something about
the page. Confirm the runner's installed versions over the same SSH path CI uses, fix the dependency
there (`ffmpeg -version` before and after), and re-run — then write the dependency down in the runner's
provisioning notes so the next occurrence of this shape is one command instead of an investigation.

## 9. A merge is not a deployment — your own next merge cancels your deploy run

`concurrency: cancel-in-progress: true` on the publish workflow means the fix you just merged is
**not** deployed by the run that merge triggered: that run is `cancelled` and the deploy rides the
run for the newest SHA, which carries every change merged before it. Read runs per branch and match
the SHA before drawing any conclusion:

```bash
gh api "repos/<o>/<r>/actions/workflows/publish-site.yml/runs?branch=main&per_page=4" \
  -q '.workflow_runs[] | "\(.created_at) \(.status) \(.conclusion) \(.head_sha[0:8])"'
# cancelled run for YOUR sha + pending run for the newer sha = nothing is lost. Wait for the newer one.
```

Never re-trigger a cancelled deploy with an empty commit — it is not lost work, and the extra push
cancels the run that was carrying it.

**Check states belong to a SHA, not to a PR.** On a bounded runner (a single self-hosted builder
taking every job for the repo) checks sit `queued` for tens of minutes; `queued` is neither a failure
nor a pass, and an earlier commit's green is not the head's green:

```bash
gh api repos/<o>/<r>/commits/<head_sha>/check-runs \
  -q '.check_runs[] | "\(.name): \(.status)/\(.conclusion)"'
```

Merge rule: the check that grades YOUR change must have passed on the exact head SHA you are merging;
the rest may still be running — say which, in the same sentence. Then verify at the edge, because the
tree being green says nothing about what is served:

```bash
# wait for the deploy on the shipping sha, then probe what it serves
# (canonical self-reference · sitemap's advertised form · retired urls = 0 · locale urls = 0)
```

Make the wait do the work: a background job that polls the run for the shipping SHA, exits early
with a plain "still pending" when the queue is starved, and then prints PASS/FAIL per probe with the
measured value. A `sleep`-and-narrate loop proves nothing and dies with the session; an assertion
per url is evidence, and its exit code is readable later.

## 10. Reading the failing STEP, and converging on a "generated files are in sync" check

A job's conclusion is not a diagnosis. Both facts below live one level deeper, and both are cheap:

```bash
# which STEP failed in that job (a job conclusion of failure never names it)
gh api repos/<o>/<r>/actions/runs/<run_id>/jobs \
  -q '.jobs[] | .name as $j | .steps[] | select(.conclusion=="failure") | "\($j) :: \(.name)"'
# that step's own output — through a client that follows the redirect to the blob URL
gh api repos/<o>/<r>/actions/jobs/<job_id>/logs > /tmp/job.log
```

A step named **"check X is in sync (gen-Y)"** is the whole diagnosis: it names the artifact that is
stale and the generator that owns it, so the next move is to read `Y` rather than to edit `X`.

The step's `logs` endpoint answers **302** to a signed blob URL. A hand-rolled `urllib` fetch must
handle that redirect itself — stdlib redirect handling drops the `Authorization` header, which reads
as an unexplained failure, and re-sending the token to the redirect target is the token-leak trap.
Let `gh api` follow it.

Merging a PR whose checks are still running returns **HTTP 405 "Pull Request is not mergeable"** —
that is state `unknown`, not a code error, and neither a failure nor a pass. Do not read it as a red
check, and do not retry it in a loop; read the check runs for the head SHA (§9) instead.

### Converging on a generated artifact

When a step fails because generated output no longer matches, the fix is in the generator's INPUT.
Order of operations, cheapest first:

```bash
# 1. what does the generator own, and where does it read the value from?
grep -nE "<the string you changed>|def locale_url|def remap" <generator>.py
# 2. change the input (the registry/catalog the generator reads), then ask IN MEMORY:
<generator>.py --check          # generated vs committed — no files written
# 3. only if a file must move, generate that locale/route alone and diff the HEAD region
<generator>.py --locale <loc>   # then: diff the committed head against the generated head
```

Two traps this order avoids. A full regeneration can revert content the generator is stale about
(localized catalogs a later PR introduced) — so never "regenerate everything" to clear a mismatch.
And an input fix can move the mismatch rather than remove it: a registry value changed to its
trailing-slash form moved the diff from the `hreflang` hrefs into the JSON-LD `url`, because the
generator builds that url through a separate self-URL `remap`. Re-run `--check` after every input
change and converge on the smallest change where generated == committed.

