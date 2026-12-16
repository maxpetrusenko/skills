---
name: structured-data-ci-gate
description: "Use when gating structured data (JSON-LD) in site CI."
version: 1.2.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [seo, json-ld, schema-org, ci, gsc, web-properties]
    related_skills: [public-web-property-ops, seo-geo-discovery-audit, website-build-and-edit, maxpetrusenko-site, tantrastudio-project]
---

# Structured-data CI gate

## Trigger

Use when adding, changing, debugging, or promoting a structured-data (JSON-LD) check in a
website's CI, or when a Google Search Console structured-data error (Unparsable / Enhancement /
rich-result) is reported for any Max-owned property.

## Canonical artifacts (do not re-derive these)

- Validator: `~/Desktop/Projects/manager/scripts/sd-check.py`, stdlib-only. **1.5.1** (1.1.0 = comment-stripping before extraction + the rule-11 identity/reference host split; 1.2.0 = `foreign-brand`; 1.3.0 = `self-serving-rating`; 1.4.0 = `no-markup`, position-aware required props, a config contract that REQUIRES `mode`/`report_only`/`strict`, `--validate-policy` exit 2 on FAIL, rule 14 segment matching; 1.4.1 = band calibration against the fetched vendor docs, the positional `publisher` regime emptied, and a shape digest that no longer hashes the required-props table so a band edit cannot masquerade as a markup regression; 1.5.0 = per-entity rating identity, a zero-artifact surface exits 2, a configured-but-missing baseline exits 2, `noscript`/`template` blocks are not extracted). 35 rule codes; 227 fixtures (49 error-band, 170 warn-band, 8 info-band — `python3 tests/fixtures/sd/run.py` from the canonical repo, which needs the vendored `scripts/schema-org-types.txt` in place, rule 39). 1.5.1 adds `coverage_optional`, a printed, direction-scoped route-level exemption for coverage-manifest routes the build structurally cannot emit, pinned by three negative-control fixtures.
- Policy: `manager/scripts/sd-policy.toml` (TOML, not YAML) + pinned `schema-org-types.txt`.
- Per-repo invocation: `<repo>/.github/scripts/sd-gate.toml` — the single strictness knob.
- Plan + full audit trail: `manager/docs/plans/structured-data-ci-gate-phase-0-2026-09-12.md`.
- Brain page: `manager/brain/shared/ops/structured-data-ci-gate.md`.
- Site handbook: `manager/brain/shared/ops/website-development-handbook.md` — holds the full **"does this gate lie?"** checklist (10 measured failure modes, each with the assertion that blocks it). Read it before wiring a gate into a new site.
- Workflow-file validator: `manager/scripts/validate-workflow.py` — structural validation for
  `.github/workflows/*` (rule 27).
- Re-vendor and re-pin on every version bump: a consumer still on 1.1.0 ignored the `foreign_brands` key its own config carried, because unknown `[gate]` keys are ignored silently.

Copy the validator into a consumer repo only from the manager canonical, record one hash per file
in `.sha256` pins, and never edit a vendored copy in place.

## Non-negotiable rules

1. **Policy is data.** Every Google-policy fact lives in `sd-policy.toml` with `source_url` and
   `last_verified`; reacting to an announcement is a data edit, never a Python edit. A weekly job
   fails when any `last_verified` exceeds 90 days or any `source_url` stops returning 2xx.
2. **Policy keys must be real schema.org types.** Google's docs name features, not types.
   `EstimatedSalary`, `PracticeProblem`, `LearningVideo`, `VehicleListing` are NOT schema.org types
   (404 and absent from the canonical vocabulary). Real markup: `Quiz` (+`hasPart`/`Question`),
   `VideoObject` + learning props, `Vehicle`/`Car`, `MonetaryAmountDistribution`. Validate every key
   against a pinned vocab snapshot in CI or a dead key passes silently forever.
3. **Strip HTML comments before extracting JSON-LD.** A commented-out block is not markup. An audit
   that regexes raw HTML reads templates as live markup — that produced a false "live fake-review
   markup" headline. The validator's extraction is the instrument; ad-hoc greps are not.
4. **Host-bind identity props only.** `url`, non-fragment `@id`, `item`, `mainEntityOfPage` must sit
   on the declared canonical host set. `sameAs` is exempt (pointing off-host is its job).
   `image`/`logo` may live on a host listed in `[hosts] reference_allowlist`. Without this split a
   site can never leave report-only (measured: 865 → 141 → 0 findings on one site, 60 → 0 on the
   other).
   An off-host value that is a genuine defect never gets allowlisted: a typo'd publisher host must
   keep firing until the page is fixed. Adding a host to silence a real bug converts the gate into
   decoration, and the allowlist is the one config change nobody re-reads.
5. **Exit contract:** 0 = no error-band findings, 1 = error band, 2 = validator/config failure,
   `--strict` promotes warns, `--report-only` never exits 1. Never wrap a gate step in `|| true`
   and never special-case exit 2 in a workflow. **A missing strictness key exits 2, never a
   default** — deleting the `report_only` line flipped a gate to strict (exit 1, 189 error
   findings). A missing policy file, a missing baseline or surface, an unresolvable rule name and
   a zero measured count are all exit 2 as well.
6. **Bands are per mode.** An `E` rule that only exists in live mode fails the live job, which is
   itself non-blocking for a deploy. Policy findings are always warn/info, never errors.
7. **A check that verifies nothing must never be green.** Assert a non-zero measured count as a
   precondition of success (`routes_checked > 0`, findings evaluated > 0, surface file count in the
   committed expected range) and exit 2 when it is zero. Every one of these measured instances
   exited **0**: a route with zero extracted JSON-LD (61 findings with its 7 blocks, 0 without — the
   extractor returns before any finding and coverage only tracks that a route was *walked*); parity
   over two surfaces whose routes are all excluded (`sampled 0 of 0`); a missing policy file skipping
   the step; `--allow-missing` with no token; a zero-finding report; an unprovisioned credential
   printing `skipped: no credential`; a rule name typo'd in a shim's `rules = [...]` pin, which
   disables every rule fail-open (the shim was also a coverage regression: a broken `404.html` went
   from exit 1 to exit 0). No `|| true` and no `continue-on-error: true` on a blocking job; a
   a parity/coverage check that compares zero routes must fail. Fix the silent pass at EVERY layer it
      exists and re-test by invoking the tool DIRECTLY: a guard added to the workflow shell left the
      validator itself still exiting 0 with `routes_checked=0` when called by hand, because a shell fix
      is not a tool fix.
8. **Report-only first, promote at integration.** Run a wiring lane entirely in `--report-only`,
   triage into real-bug / rule-misfire / allowlist, burn down, then promote per class in
   `sd-gate.toml` (a hashed file, so strictness changes are visible in a diff). A burn-down is
   finished when every remaining error-band finding is a real defect, not when the count reaches
   zero — check it as rule × band × route, and confirm each surviving rule is legitimate rather
   than merely quiet. Classification table and promotion checklist:
   `references/first-run-triage.md`.

   Promotion mechanics, each learned by doing it on three live sites: flip `report_only` only when the
   error band is **measured zero** — enforcement with a residual error blocks a deploy, so one site
   deliberately stayed report-only at a single finding until the key that closed it shipped; write the
   measured count into the config comment beside the flip, so the justification travels with the knob;
   and add the config, policy, vocabulary and pin files to every workflow's `paths` filters, because
   otherwise a change to the strictness knob never triggers the gate and the promotion stays untested
   until something unrelated happens to run it. Files pinned by a hash make the knob change visible in
   the diff; a knob with no hash is the one nobody re-reads.
9. **Never fabricate reviews, ratings, or counts.** Self-serving review markup is ineligible for
   review snippets; review/rating nodes on geo-analyzer are asserted at zero for that reason. The
   placeholder scan has to cover structurally-fake identifiers, not just template words: a
   zero-filled id inside a `sameAs` list (`/users/0000000/…`) is filler, and a word-only token list
   passes it as a real profile.

10. **Allowlists are a decision log, not config.** Every entry records what it exempts, the measured
    count it suppresses, the reason and a date, and it gets re-read at each release. A genuine defect
    never gets allowlisted (a typo'd `publisher.url` kept firing until the page was fixed). Measured:
    an entry justified as "Max's own second surface" was suppressing **139** `url-host` findings for a
    hostname that 301-redirects into a different brand's property.
11. **A baseline is an oracle.** Captured from a buggy tree it blesses the bug. Measured: a value-only
    fix had an **identical** `shape_digest` pre- and post-fix, and the baseline was captured 21
    minutes before the fix commits from a partially-fixed working tree. Capture after the fixes, from
    a clean tree, on the gate's own surface, then spot-check ~5 records by hand per release. **The REMOVAL direction is the mirror case and takes three steps, not one.** `--update-baseline` refreshes records that still render but never drops dead ones, so after deleting routes you must ALSO delete the baseline records for routes that no longer render AND trim the expected-route coverage manifest. Ship the first without the others and the deploy you are trying to publish stays blocked on a mix of findings — measured on one site, 129 error-band findings (117 changed `shape-digest` + 12 `coverage` on routes that no longer exist) — and once you delete the records but not the manifest the manifest error simply flips direction to `coverage-manifest route has no baseline entry`. Re-run to `error=0` after all three, and clear any config reference to a route that is gone (a `markup_optional` entry naming a deleted route is a claim the next reader believes).
    Re-capturing after an INTENTIONAL markup change by another lane is the common case, and that
    acceptance is only safe in one direction: diff the baseline before/after and confirm nothing was
    LOST — the `@type` set identical, required-property bookkeeping unchanged, and route coverage
    N → N. A coverage count that falls by exactly the routes you removed is correct; one that falls
    further means a route stopped rendering and the re-capture is hiding it. Two tool mechanics to
    plan around: `--update-baseline` has a single mode and accepts the CURRENT band wholesale (one
    re-capture recorded ~780 warn-band findings as known in a single commit), so it will absorb noise
    — prefer a per-route re-capture wherever the tool offers one; and a `shape-digest` error after
    someone else's content change means the baseline is STALE, not that the markup is broken, so
    establish the direction before blessing or reverting it.
12. **Artifact fidelity extends to the hostname.** Assert hostname → expected canonical, brand and
    origin (`scripts/sd-host-integrity.py` + `host-integrity.toml`). A repo file with no live
    counterpart is a finding, not a dormant asset — a repo page declaring its own canonical while the
    hostname 301'd into another brand's property was found only by a live host check. **Retiring a
    surface is a multi-tree operation, not a single commit.** A branch cut before the retirement still
    carries the deleted directory, its dead links and the retired host string in its CI config, so
    merging that branch re-ships everything the retirement removed; sweep open PRs, any local mirror
    or second checkout, and any allowlist entry naming the host in the same pass. An allowlist entry
    for a retired host has no subject left — remove it rather than let it silently excuse a future
    re-add. Prove the retirement on the live surface as well as in the tree: fetch the money routes and
    count occurrences of the retired host and of the removed brand.
13. **A band must be one a human would act on.** A rule firing **1,260** warnings on one site (852 on
    the other) is not read by anyone. Move it to `info` or delete it, and never let a mode silently
    downgrade a declared E rule (the `coverage` safety net ran as W under `report_only=true`).

14. **A gate that RUNS is not a gate that GATES — prove both, and prove the block with a negative
    control.** Three levels, three different proofs, none interchangeable: the RULE (a fixture whose
    pre-change validator fires nothing and whose post-change validator fires), the INVOCATION (the
    workflow step must pass `--config` in dir mode; a step that only invokes live mode reports
    `routes_checked=0` and exits 0 forever), and CI (a deliberate error-band violation on a
    throwaway branch with `report_only = false` must turn the gate step RED **and** leave the deploy
    step skipped, create no new deployment, and leave the live artifact byte-identical). A green run
    proves a step executed; only the third level proves anything is protected. Recipe, commands and
    evidence set: `references/proving-the-gate.md`. Make the control **standing**, not a one-off
    experiment: a workflow step that feeds a deliberately broken fixture to the validator and asserts
    **exit 1 plus the specific expected finding line**. A control that only asserts a non-zero exit
    passes whenever the step is misconfigured, because a missing file or an unread surface is also
    exit 2 — the same code the gate uses for "I broke". Keep the control in a VERSIONED path as
    well: a harness left in a gitignored artefacts directory rots unobserved — one kept reporting
    failures against a contract change nobody re-ran it for, so its red described nothing anyone
    could act on. Version it beside the code it exercises, or nothing will ever run it again.
15. **Check whether the gate CAN block before trusting any wiring.** The gate step must be in the
    SAME job as the deploy, before it, with no `continue-on-error` and no `if:` that can skip it; a
    separate gate workflow cannot block a deploy unless a deploy job declares `needs:` on it. Two
    structural limits to check and report plainly: a **direct-upload** host project (no Git
    integration) can be deployed by anyone holding the token with `wrangler pages deploy`, straight
    past CI — inventory every project and mark the ones CI cannot gate; and a **Git-connected** host
    builds on push itself, so a GitHub workflow runs alongside the deploy and can never block it —
    **but that host is still gateable, by putting the validator in the BUILD command** rather than in a
    workflow: a wrapper that runs the build, then the validator, and propagates its exit code makes a
    violation fail the build, so nothing publishes. Prove it with a throwaway PR (many hosts build only
    the production branch, so a bare branch push produces no build at all) and read the host's own
    signals — deploy state `error` plus the failed build log — not just the workflow's checks.
    Branch protection is often unavailable (a private repo without a paid plan answers 403, an
    unprotected branch 404), so the deploy-blocking gate is the only real protection — say that
    instead of implying a PR check protects `main`.
16. **A config's relative paths resolve against the CONFIG FILE's directory.** Move a config into
    `.github/scripts/` and every repo-root-relative `surface`/`policy`/`baseline`/`coverage_manifest`
    path breaks with `cannot read policy` (exit 2). Write sibling-relative paths (`../../`) and prove
    the config parses from the workflow's own working directory. Related trap: a step guarded on the
    validator existing (`hashFiles(...) != ''`) never runs, so the config is never exercised and the
    breakage only surfaces on the first real run.
17. **Model node position and references, or the error band fills with fiction.** A graph walk with
    no concept of a reference demands `name`/`url` on an `@id`-only pointer; one per-type
    required-property table judges a `Place` inside `areaServed`, an `Offer` inside an
    `OfferCatalog`, a `Service` inside `itemOffered` and an `Organization` inside `publisher` as if
    each were a top-level entity. Make required props position-aware and treat `@id`-only nodes as
    references — measured, these two defects were 99 of one site's 268 error-band findings. Also: a
    date rule must accept a scheduled FUTURE date as valid (`Event.startDate` tomorrow is not an
    error), and a placeholder matcher must match whole segments — a substring test turns any SKU or
    price containing a long digit run into a hard error — and it must match the tokens
    CASE-SENSITIVELY. An `IGNORECASE` placeholder scan collides with ordinary vocabulary the moment
    the surface is translated: the Spanish word "todo" ("all/everything") inside a translated FAQ
    answer matched the placeholder `TODO` and raised a hard error-band finding, and unlike a warn-band
    misfire that one cannot be absorbed. Match ALL-CAPS tokens case-sensitively (that is how a
    placeholder is written) and keep `IGNORECASE` for mixed-case tokens like `lorem` and
    `example.com`. Adding a language is what makes this class of false positive recur, so re-read the
    token list against each target language's vocabulary before adding a locale. Fix matcher classes
    like this in the CANONICAL validator and its consumers together (rule 21) — a matcher fix applied
    only to the vendored copy is overwritten by the next vendoring pass, and it will have blocked a
    deploy in the meantime.
18. **Every "absence" rule needs a VISIBLE exemption.** A rule that fires when markup is missing will
    hit legal and private pages that legitimately carry none (privacy, terms, gated onboarding).
    Ship an explicit optional-route list in the config and PRINT the skip in the report — an
    exemption nobody can see is indistinguishable from a silent pass. Scope the exemption to the direction
    it justifies: a route the coverage manifest lists that no build can emit a file for (a dynamic
    function route) earns one; the same key widened to a catch-all must NOT excuse a baseline route that
    vanished from the walk, because "no record is possible" cannot justify a route that stopped being
    built. Prove the scoping with a fixture that sets the catch-all and still expects the error.
19. **Calibrate bands from the cited document, never from memory.** Before moving a property between
    error and warn, fetch the vendor's current doc, quote the sentence, and add it to the policy
    file with `source_url` and `last_verified`; then sweep every other property the same table marks
    required. Measured: a positional `publisher` regime that required `logo` raised one site's error
    band from 51 to 72 findings, and only the doc decides whether that is a defect or an over-strict
    band. Same for type eligibility — a rating node is eligible on a `Product`/`Course` the site
    makes, allowed on an `Organization` only for reviews of OTHER organizations, and unsupported on
    `Person`/`Service`; enforce it with a self-owned-entity list that is inert when unset. A type that is legitimately
    removable for business reasons — a course route taken out of the index — must say so **in the
    page**, because a future reader will read the removed markup as a bug and restore it.
20. **A consistency rule needs an entity IDENTITY, and must compare across every block on the route.**
    Keying "one rating per entity" on the parent walk path, or comparing a declared count against a
    page-wide total, cannot separate a violation from the licensed case. Measured: three blocks on one
    page carrying three different `reviewCount` values (17 / 6 / 26) for a single `ratingValue`
    produced **zero** findings under the old rules, and a page with two *different* entities and the
    same counts produced **byte-identical** findings to the single-entity violation — the check had no
    way to tell them apart. Resolve identity in a documented order (`@id` IRI → `url` IRI → type+name,
    with `itemReviewed` winning) and compare within that identity across the whole route. Prove it with
    a PAIR of fixtures: divergent counts for ONE entity (must fire), and the same counts for TWO
    entities (must not) — a control that differs in anything else proves nothing about discrimination.
21. **A defect in a shared script exists in every copy of it — fix the canonical, mirror, re-pin.**
    The gate helper in question was vendored into several repos; fixing only the copy where it surfaced
    would have been overwritten by the next vendoring pass, and the canonical source carried the same
    bug throughout (it turned a correct "noindex + remove it from the sitemap" change into a red gate by
    announcing a condition it never tested). Patch the canonical file in the same pass, mirror that diff
    rather than inventing a second shape, re-pin every consumer, and when your minimal fixture trips
    unrelated checks prove the RULE's delta — the finding count moving red → green → red with the
    specific message appearing and disappearing — instead of the absolute exit code.
22. **A live check's failure is a claim about the NETWORK, so reproduce it before believing it is a site
    defect.** A crawl reporting `sitemap.xml HTTP 403` as an indexing-blocking error was reporting its
    own vantage point: the identical request — same method, same user-agent, same headers, the same
    client code path — returned 200 with valid XML from a residential address, and the file was
    declared in `robots.txt` with `Allow:`. Make the same request from a second vantage point before
    treating a live failure as content. Then classify: "we were blocked" is not "the artifact is
    missing" — report the block as an observation carrying its evidence (status, ray id) and state
    plainly that the content was **NOT verified**, which is the honest outcome and not a silent pass.
    A refusal to distinguish the two makes a live job fail on every run, and a red signal nobody can
    act on is worse than no signal.
23. **Re-vendoring a shared script into a consumer is a VERSION JUMP, not a neutral copy.** A
    consumer's copy can be ahead of or divergent from the canonical one — it may carry a site-specific
    exclusion the canonical lacks — so overwriting it can import new strictness that turns that
    consumer's gate red, and where the step's exit 1 blocks a deploy, merging that stops publishing.
    Measured: the canonical copy reported 2 errors on the same surface where the consumer's copy
    reported 0. Before overwriting, `git diff` the two copies and run the consumer's EXACT CI
    invocation against both; treat every hunk beyond the change you intended as a finding to resolve in
    the canonical file, and leave that consumer untouched until it is fixed.
    **When the gate consumes BUILD OUTPUT, a bare worktree cannot parity-test it at all** — the
    surface glob resolves to zero files and both the old and the new validator exit 2 with the same
    message. Identical exit codes there are a NON-RESULT, never "no regression": say that plainly and
    let CI on the re-vendor PR be the verification, rather than quoting a parity you did not measure.
    The re-vendor commit carries three files, not one: the validator, the data files the new version
    requires (a missing `sd-required.toml` silently falls back to the in-code tables, so the consumer
    keeps grading against a different source of truth), and the `.sha256` pin re-pinned in the SAME
    commit — a stale pin makes the next CI run fail on its own integrity check.
24. **A service account can verify a property ITSELF, so "add it as a user in the Search Console
    UI" is usually the wrong answer — and a GSC verdict is only evidence with its measurement
    date.** The Search Console API genuinely has no user-management endpoint, which makes the
    membership step *look* UI-only; it is not. Google's **Site Verification API** issues a DNS
    TXT token (`siteVerification/v1/token`, type `INET_DOMAIN`, method `DNS_TXT`), the DNS
    provider publishes it (a Cloudflare API call when the zone token is available), and
    `webResource.insert` makes Google grant **ownership** to that service account. Then
    `sites.add` with `sc-domain:<domain>` bridges the API-verified `dns://<domain>` resource to
    the property the Console UI lists — and a successful `sites.add` is itself evidence the
    verification took, because it only succeeds for an identity that already owns the domain.
    Measured end to end on three properties with no UI interaction: verify → `sites.add` →
    `sites.list` returning all three → a real URL inspection. Two consequences to carry: the
    account ends up an **owner** (a leaked key can act on the property, so scope the token to
    `webmasters.readonly` for inspection and rotate the key), and this creates *domain*
    properties even if the human's Console also has a URL-prefix one — separate entries with
    separate data, which is fine for inspection and worth saying out loud.

    The second half is the trap that follows immediately: **the URL Inspection API reports the
    state of Google's LAST crawl**, so a `FAIL` can describe markup that was already fixed and
    simply not recrawled yet. Measured: a homepage `FAIL` for an invalid review-snippet parent
    came from a crawl **92.1 h old**, three days before the offending self-serving rating markup
    was removed, while the live page served zero rating markup — acting on it would have meant
    "fixing" working code. Carry `lastCrawlTime`, `crawlAgeHours`, `coverageState`,
    `pageFetchState`, `robotsTxtState` and `indexingState` in every result, print the crawl date
    beside the verdict, and print an explicit **STALE VERDICT** line when a `FAIL` is older than
    the last deploy. A verdict with no timestamp is not a finding; it is a coin flip about
    whether the code you are about to change was ever broken.
    Coverage-state bucketing, the third-party-canonical triage, and which gate belongs in which
    repo: `references/gsc-automation.md`.
25. **A scheduled job whose credential nobody can provision is a silent pass in a loud costume — and a
    consistency check must be DIRECTION-AWARE.** The weekly drift job refused to run without
    `SD_DRIFT_TOKEN`, a fine-grained PAT mintable only in the web UI, so it announced a skip every week
    and protected nothing. Prefer what an API can provision: a read-only **deploy key per consumer
    repo** (`gh api repos/<owner>/<repo>/keys -f title=... -f key="$(cat k.pub)" -F read_only=true`),
    its private half stored as a repo secret, consumed by `actions/checkout` via `ssh-key:` — scoped to
    one repo each, nothing broad to rotate; then assert every half up front so a missing credential
    still fails loudly instead of reporting green over zero comparisons. Then the reconciliation itself:
    treating ANY difference in a strictness knob as drift goes permanently red on exactly the repos that
    followed the documented promotion path (measured: mp, ts and geo all enforce while canonical still
    reports → 3 false drifts, a job nobody can ever get green). Only a **looser** setting silences a
    finding, so report `report_only`/`strict` turning ON and fail on turning OFF. And when the compared
    value's default lives in the tool rather than the config (bands: a site may state the shipped band
    explicitly, or raise it), compare EFFECTIVE values against defaults read **from the tool itself**
    (`--list-rules`), never a hand-copied table — that table is one more thing that can drift. Pin both
    directions with fixtures: `band LOWER than default → fail`, `band == default, stated → pass`.
26. **A required status check needs its workflow to run on EVERY PR, so lift the path filter first.**
    Setting protection on a path-filtered workflow blocks merges forever on every PR it skips, because
    the required check never appears and the PR stays pending. Order: remove the `pull_request` `paths:`
    filter (measured: 10 patterns), merge that with green checks, and only then set protection
    (`required_status_checks.contexts` = the JOB name) — with `enforce_admins: false` so the owner is
    never locked out of his own repo. Availability follows visibility: a **public** repo gets protection
    on Free, while private ones answer `403 — Upgrade to GitHub Pro or make this repository public`
    (a personal private repo needs Pro, an org repo needs Team). Where it is unavailable, say plainly
    that the deploy-path gate is the real protection and branch protection only guards main's history.
27. **Validate a workflow file's STRUCTURE, not its parseability — and re-validate EVERY workflow in
    the repo after any edit.** `yaml.safe_load` plus an indent invariant is not enough: deleting a
    block with a regex whose lookahead is anchored on the wrong indent removes an indent-0 parent key
    (`concurrency:`) while leaving its indent-2 children (`group:`, `cancel-in-progress:`) dangling
    under the next mapping — here `on:`. That PARSES (the orphans are just extra keys in a mapping)
    and no step moves, so both of the obvious gates pass. GitHub instead rejects the whole file, no
    run starts, and **any required status check that file provides is never reported, so every PR on
    the repo is unmergeable** — the repo is blinded by one file, which is why this is a sweep and not
    a single-file test:
    `uv run --quiet --with pyyaml python3 scripts/validate-workflow.py .github/workflows/*.yml`.
    It asserts top-level keys, that **every key under `on:` is a real trigger**, `concurrency` is
    top-level with a `group`, that each job has `runs-on` (or `uses`) and `steps`, that each step has
    exactly one of `run`/`uses`, that `uses:` is `@`-pinned, and the indent invariant. Delete a block
    by a LINE RANGE you have printed and read, never by a regex you have not traced against the file's
    real indents. CI signature when this has happened: GitHub's own annotation **"This run likely
    failed because of a workflow file issue"** plus a run finishing in seconds with zero jobs.
28. **A checker that fails on deliberate, legitimate patterns stops being run — separate what makes an
    artifact UNUSABLE from opinions about how to author it.** The same validator initially failed any
    `|| true` / `continue-on-error: true` as if structurally invalid, flagging two advisory test lanes
    that are deliberately non-blocking; that is noise, and noise is how a checker gets ignored and then
    misses the structural breakage it exists for. Structural problems always fail; opinions print as
    non-fatal warnings unless an explicit `--strict-policy` flag is passed. Run a new check over the
    untouched estate before trusting it: if a legitimate pattern trips it, the check is wrong, not the
    estate. The same discipline governs rules added to the gate itself — a rule whose first sweep
    produces a hit on correct markup is a rule nobody will keep.
29. **Distinguish "the job failed" from "the job never ran" before debugging the artifact — and
    treat an unexplained conclusion as a question, not evidence.** A job that finishes in seconds
    with `runner_id: 0`, **zero steps** and no retrievable log was rejected at startup: nothing about
    the site or the config is implicated, and the reason exists only in the check-run annotation
    (`gh api repos/<owner>/<repo>/check-runs/<id>/annotations`) — never in the log or the diff.
    Measured cause: private-repo Actions minutes exhausted, which GitHub reports as *"The job was not
    started because recent account payments have failed or your spending limit needs to be
    increased"* and which refuses every private-repo job at once — gates, scheduled jobs and the
    deploy pipeline — while the **public** repo keeps running on free minutes. Three consequences:
    (a) when unrelated workflows in different repos start failing in the same minute, suspect the
    ACCOUNT before the YAML; (b) a green gate on a public repo is not evidence the same gate ran on a
    private one, so name the repo each claim came from; (c) confirm a runner was assigned before
    treating a run's conclusion as a fact about a site — a check whose outcome you cannot explain may
    be describing billing, not code. Diagnosis recipe: `references/ci-workflow-editing-pitfalls.md` §8.
    A `skipped` or `cancelled` conclusion is a NON-RESULT and never a pass. That is the standing trap
    of a concurrency group with `cancel-in-progress: true` on a busy repo: a burst of pushes cancels
    nearly every run, the gate's run list fills with `skipped`, and a REAL error-band failure stays
    invisible for hours — measured, a gate that was skipped or cancelled on almost every run reported
    its genuine finding only once the queue cleared. When a gate has never been observed to report a
    real verdict, call it unmonitored and go find out what it would have said, rather than counting it
    green. Corollary when a gate goes red right after your own change: settle who caused it before
    either accepting or dismissing blame — run the SAME gate invocation in a pristine worktree cut from
    the remote tip and diff the two outputs. Then confirm the comparison was real: a `git worktree add`
    that failed leaves the second `cd` falling through to the FIRST directory, so both runs are the same
    tree and the empty diff is meaningless. A one-line difference (an expected-route count moving by
    exactly what you added or removed) is the signature of a correct change against a pre-existing
    failure.

30. **A translated surface turns the gate's own assumptions into defects — and a duplicate finding
    usually has a SOURCE-side root cause.** Two halves, both measured on a locale rollout:
    (a) **The vocabulary of another language IS the gate's token list.**  Beyond the case rule in 17,
    re-read the placeholder list against each target language before adding a locale — short common
    words collide with English placeholder tokens. When an error-band finding names a token that is a
    legitimate word in the page's own language, the matcher is the bug, not the copy; silencing it by
    editing the translation puts a wrong word on a live page.
    (b) **A duplicate/identity finding on a translated page usually describes a near-duplicate in the
    source language.**  Two English strings differing by an article ("What is a tantra massage?" /
    "What is tantra massage?") legitimately translate to ONE target-language sentence, so the catalog
    collapses them and the route ends up with two `Question` nodes sharing a name while carrying two
    different `acceptedAnswer` texts. Fix the duplicate in the SOURCE and it is fixed once for every
    locale; patching the translated catalog leaves the collision in the schema and invites the next
    language to hit it again. Then re-capture that route's baselines in ALL locales, because its
    `shape_digest` legitimately moved and a baseline captured before the fix describes the bug. While
    there, check whether the markup has a visible counterpart at all (`grep -c '<details' <page>` —
    zero means a `FAQPage` describing content no reader can see), and whether the config's own route
    patterns are locale-shaped: a suffix-shaped pattern (`team/zarya/ru.html`) treats `/ru/<slug>` as
    the default locale, which is the same defect duplicated in a generator and a checker.

31. **When the coverage manifest IS the sitemap, advertising a route is a GATE-CONFIG change — price it
    before shipping it.** `coverage_manifest = site/sitemap.xml` with `mode = dir` means every URL you
    add becomes a route the gate must read (`routes_expected` tracks the manifest). Measured: adding
    fourteen runtime-rendered session pages to a sitemap turned a clean gate into `error=14,
    routes_expected=197`. **Read the finding CODE before choosing the remedy — the two look alike and
    take opposite fixes.** These fourteen land as `[E] coverage — coverage-manifest route has no
    baseline entry`: no build can emit a file for them, so no baseline record for them can exist
    either, and that is the one case `coverage_optional` (1.5.1) is documented for — verified,
    `error=0` with the skip printed per route. A route the build CAN emit whose markup is merely
    absent lands as `no-markup`, and that one is never exempted: fix the page, re-capture its
    baseline. Never reach for the key that matches the symptom.
    Three remedies, and only two are honest. `coverage_optional` for the case above (printed,
    direction-scoped, fixture-pinned). `markup_optional` only for a route that legitimately carries no
    markup — privacy, terms, gated onboarding — never for a public money page whose JSON-LD is absent.
    `--skip-sitemap-files` is not forbidden, it is CONDITIONAL, and the condition is the whole point:
    it disables only the sitemap-URL↔file correspondence check (per-page metadata grading is
    untouched), so it is honest exactly where the live job fetches EVERY sitemap URL — which grades
    that correspondence better than a file glob can, and is how the redirecting entries were found.
    Write that reason in the workflow beside the flag; with no live crawler in the repo it is a hole.
    The live `/team` heads carried no JSON-LD at all either — a real gap, and separate work: the
    exemption buys the ADVERTISING, not the markup. Track that gap where it stays visible (the site
    note below, or the live grader's finding list), never leave it implied by the exemption.
    If you do hold the advertising back as the safe order of operations, make the hold VISIBLE: the gate
    must keep reporting those routes as findings (measured `not-in-sitemap=14`) and the PR body must say
    the advertising lands with the markup, so nobody reads a narrowed PR as a completed one.
    Two mechanical consequences: a sitemap PR and a gate PR cannot be reviewed independently, and because
    the sitemap is GENERATED you must regenerate it on the rebased branch after the other PR lands rather
    than resolving the conflict by hand.

32. **A gate must DEREFERENCE the URLs it is told to trust, and it must be provable that it looked at
    anything at all.** Two measured failure modes of the same family — the gate passing while examining
    the wrong thing, and the gate passing while examining nothing:
    (a) **A canonical or an hreflang alternate is an instruction to index a DIFFERENT url, and neither
    was ever fetched.** Measured twice in one day on tantrastudio.app: `site/blog/index.html`
    canonicalised to `/blog`, which Cloudflare Pages **308s** to `/blog/`, and Google already reported
    its own chosen canonical as `/blog/` — the page and the search engine disagreed about the page's
    own address; and the same page plus four locale blog indexes declared `hreflang en` and
    `x-default` as `/blog`, ten hrefs across five files. Every gate was green through both, because a
    gate checks a page's OWN status and takes the urls it names on faith. `web-seo-check.py` now
    carries check 14 (live mode only — dereferencing needs the network): every same-host canonical and
    hreflang target that is not a self-reference is probed and reports `canonical-target-redirect` /
    `hreflang-target-redirect` (3xx), `*-target-missing` (404/410) or `*-target-unverified` as INFO so
    an unreachable target is never silently clean. Prove it with a local fixture server that 301s one
    target, 404s another and serves a clean page whose targets are all 200. When you fix a half of this
    class, sweep the whole cluster in one pass: rewriting the canonical and leaving the hreflang on the
    same page pointing at the old form leaves the page asserting two different self-urls, with every
    gate green.
    (b) **An exclusion matched against the ABSOLUTE path excludes the scan root itself.** Where the
    surface a gate scans is a build output like `nextjs/.vercel/output/static`, matching exclusions
    against `Path.parts` means `.vercel` and `output` match every file inside it: measured, CI reported
    `0 errors, 0 warnings, 0 infos` with **no scan line at all** while the same directory graded by the
    fixed checker produced **117 files, 118 errors**. Match exclusions against the path RELATIVE to the
    scan root. The detector is cheap and must be routine: **a green with no scanned count is not
    green** — print and read the count every run, and treat `0` as a failure of the check, not a clean
    site. Its mirror image is a step whose subject does not exist: a step scanning `--dir atelier` on a
    repo with no `atelier/` (and no such repo) failed EVERY run with `dir-missing`, so the required
    check could never pass. One gate could not fail; the other could not pass; both were reported as
    whatever their last colour happened to be.

33. **Grade the artifact that SERVES the url, not the file that resembles it — and give a runtime
    surface its own live grader.** A repo can hold a file surface that looks correct and is never
    served: `site/team/*.html` carried perfect canonicals while those same urls were rendered at
    runtime by a Pages Function over an app roster, and the LIVE pages declared no canonical at all.
    Every dir-mode gate was green through it — a dir scan grades the dead file, so it is structurally
    blind rather than lenient, and no amount of tightened rules will see it. Before trusting a dir-mode
    green on a route, fetch the url once and look at what answered: framework runtime markers, a
    proxy's headers, content the checked-in file does not contain. One fetch per TEMPLATE is enough.
    Where the surface cannot be read from disk, wire a live grader beside the gate — ask the live
    roster what it links to, then fail on an advertised url that is not 200, declares no canonical, or
    has drifted out of the map — and give it a THIRD exit code (3 = could not read the surface) so a
    network failure is never reported as clean (rule 7). It belongs in the live job, which already
    runs on a schedule and after each deploy, and its script and its data map belong in the workflow's
    `paths` filters so a change to either fires it (rule 8).

34. **A merge is not a deployment, and landing two PRs back-to-back cancels the FIRST one's deploy run.**
    The workflow that publishes the site carries `concurrency: {group: …, cancel-in-progress: true}`, so
    the moment the second PR merged, the first merge's deploy run went `cancelled` and a fresh run
    started on the second merge's SHA — which contains BOTH changes. Do not read that as a lost
    deployment and do not re-trigger anything: find the run for the NEWEST `main` SHA, let it finish,
    then verify the fix on the LIVE edge (fetch the money routes; assert the canonical, the sitemap's
    advertised form, and the retired urls at zero). A deploy run's `cancelled` conclusion is a
    NON-RESULT (rule 29), so the honest sentence is "merged; the deploy carrying it is run `<sha>`,
    still pending" — never "the fix is live" inferred from a merge.
    Two consequences, both cheap to honour and expensive to skip:
    (a) **On a bounded runner (one self-hosted builder) checks sit `queued` for a long time, which is
    neither a failure nor a pass.** The evidence for merging is the check that GRADES YOUR CHANGE
    having passed on the EXACT head SHA — read check states PER SHA, not per PR, because a green from
    an earlier commit is not a green for the head. When you merge with checks still running, name them
    as still running in the same sentence as the merge.
    (b) **Re-apply held work as small patches onto a fresh clone of the new `main`; do not rebase or
    cherry-pick a commit whose base predates a merged fix.** A held commit made before the other PR
    landed carries the PRE-fix content of every shared or generated file it touched, so the rebase
    silently reverts that fix (or produces a conflict in a generated file that cannot arbitrate it).
    Cut from the new tip, re-apply the same few edits by hand, re-run every gate there, and re-derive
    the counts you quote — `routes_expected`, sitemap url counts and a sitemap diff size all move with
    the base, and a stale count in a PR body propagates as a fact.
    Commands and the verification recipe: `references/ci-workflow-editing-pitfalls.md` §9.

35. **A GENERATED file is not an edit surface — the generator's INPUT is, and an in-sync check runs without
    writing anything.** Where a repo carries a step that fails when generated output is stale (`gen-*.py
    --check`, a locale/page generator, a sitemap generator), hand-editing the generated file IS the defect
    that step exists to catch. Measured: two hand-edited `hreflang` hrefs per locale page turned the default
    branch's publish step red, because those lines are derived from a registry data file one directory away.
    Procedure, in order: (a) read the FAILING STEP's name to learn which generator owns the file, then grep
    that generator for the string you want to change to locate its input; (b) change the input, never the
    output; (c) re-run the generator's `--check` — it compares generated against committed in memory, so it
    answers "are the committed files acceptable?" WITHOUT writing anything, which is how you converge when
    other content in those files must not move; (d) re-run `--check` after EVERY input change, because a
    config fix can SHIFT the mismatch into another field instead of removing it — setting the registry value
    to its trailing-slash form moved the diff out of the hreflang hrefs and into the JSON-LD `url`, which
    the generator builds through a separate self-URL remap. Converge on the smallest input change where
    generated == committed.
    Do NOT "regenerate everything" to clear a mismatch. A generator can be stale relative to content other
    lanes added by hand — measured: a full regeneration rewrote localized navigation back to English across
    14 pages, because the locale catalogs had no keys for nav items a later PR introduced — so a wholesale
    write diffs far beyond your subject and silently reverts unrelated work. Fix the input, verify with
    `--check`, and write only the files whose head your change legitimately moves.
    Such a check usually compares a SUBSET (head/SEO fields) rather than the whole file: a green `--check`
    does not mean the file is byte-identical to the generator's output, and an unrelated diff in that file
    is not evidence the check is broken.

36. **When your own change reds the default branch, fix FORWARD, and read the failing STEP — its name names
    the owner.** A stale green is the trap that causes this: read the check runs for the exact head SHA
    (`commits/<sha>/check-runs`), then the failing JOB's steps, because a job conclusion of `failure` never
    says which step failed — and the step's name is the pointer to the authority you violated (a step named
    "check X is in sync (gen-Y)" names both the artifact and the generator). Then split the merged change in
    two: revert exactly the part the authority owns, and KEEP everything it does not — measured, the sitemap
    form, the canonical, the config, the tooling and the runtime checks all legitimately stayed, while only
    the generator-owned hrefs went back. Re-run locally every gate that step runs before pushing, and state
    the residual as a `path:line` pointer to the code that must change next rather than leaving it implied by
    a green tick. Do not attempt the authority's own surgery while the default branch is red and that same
    generator is also stale in other dimensions — one red becomes five; land the minimal fix-forward on a
    green base, then do the deeper fix deliberately. The mechanics are in
    `references/ci-workflow-editing-pitfalls.md` §10.

37. **Comment-stripping (rule 3) is correct AND it makes a dead scaffold invisible by construction —
    the deletion of it is separate work, never a claim the gate can make.** A commented-out fake rating
    block is not markup, so a green from a comment-aware validator says nothing about whether the
    placeholder is still sitting in the shipped file waiting to be uncommented. Measured: the fix for
    the live case left `aggregateRating 4.9/14` plus a `"Replace with the actual review text."`
    scaffold in two shipped pages and in an untracked vendored copy; every gate stayed green. So when a
    falsifiable placeholder is found, treat "remove it from every shipped copy" (tracked pages, vendored
    duplicates, commented blocks) as its own task with its own evidence — a zero count of the string in
    the built artifact — and do not read a comment-aware green as covering it. If the scaffold's absence
    should be enforced, make it a PRINTED warn band of its own: never widen the extractor back to raw
    HTML, which trades this blind spot for the false-live-markup headline rule 3 exists to prevent.
    The same property applies to the check as a CLASS: a rule that fires in one repo is an incident fix,
    and the class is only satisfied when the same pass ships the rollout — an inventory of every
    property (wired? / mode / can it actually block? / current count carrying validator version + SHA)
    plus a one-page procedure for wiring a new site — so the next property does not need this to be
    rediscovered. Grade the inventory, not the repo you happened to open.

38. **The requirement table is DATA with a one-way ratchet — the in-code table is only the fallback.**
    Rule 1 says Google-policy facts are data; the per-type/per-position requirement table (rule 17) had
    no such treatment, and that is the one-off trap in its purest form. Measured: a site whose local
    gate carried its own 16-type dict was missing `Offer` ENTIRELY — the very type Search Console was
    reporting a missing field on — while the shared checker carried 32, and the checker that owned the
    `Offer` row was not running in that repo at all. One shared file, consumed by the vendored checker
    by every site, turns "require this field on this `@type`" into a ONE-LINE data edit that lands
    everywhere at once instead of a dict edit per repo:
    `[[types]]` (name + required + recommended), `[[positions]]` ((parent, property) → child `@type` →
    required) and `info_types` (reported, never blocking).
    - **Bands mirror Google's own wording, so the two verdicts can be compared:** required → error band
      (Google "critical"), recommended → warn band (Google "non-critical"). A GSC notice naming a field
      the table marks recommended is therefore expected; a notice on a required one is a gate failure.
      A consumer's OWN hand-rolled check must not be stricter than this table: banding a recommended
      field as an error blocks a deploy over a suggestion and makes the same field legal in one repo and
      illegal in another — align the consumer's band to the table in the same pass you port the row.
    - **The loader is a ratchet: a table may ADD types or ADD required properties, never drop either.**
      A weakening table is refused, printed, and falls back to the in-code table — otherwise the easiest
      way to green a gate becomes deleting a row. Prefer "drops or loosens [<type>]; refusing it" as the
      refusal message, and pin it with a fixture so the guard cannot rot.
      **Widening by ADDITION is the bypass a drop-only ratchet cannot see.** A newly added POSITION whose
      child row carries `required = []` deletes nothing — it REPLACES a nested type's declared
      requirements with nothing, so `offers.price` / `offers.priceCurrency` stop firing and the checker
      still exits 0 with the policy file intact. Measured: `[[positions]] parent="*" property="offers"`
      plus a child `[[positions.children]] type="Offer" required=[]` zeroed the nested requirement through
      the one path the drop guard never walked. Walk ADDED rules in the same pass as removed ones, compare
      every (parent, property, type) against the in-code fallback, and refuse with the rule named
      (`weakens added positional rules ['*.offers:Offer']`). The same class covers a dropped RECOMMENDED
      property (the non-critical bucket — the `validFrom` shape), a scalar where a list belongs (iterated
      per character), duplicate entries (double-reported findings), and a malformed shape (an exit-1
      traceback that reads as "site broke" when it is "gate broke").
    - **Keep code and data in sync mechanically, not by discipline:** `tools/extract_sd_table.py` lifts
      the in-code literals with `ast` and asserts entry-for-entry equality against the file, so a code
      edit that is never regenerated is caught by the extractor and a data edit that weakens the table
      is caught by the loader.
    - **Prove all three behaviours before trusting a migration** (each one command, and every one of
      them is what makes the claim "the data governs" mean something): identical findings with and
      without the file (measured 1250 vs 1250 on a real surface — the extraction is faithful, so a later
      diff is attributable to the edit and not the migration); a TIGHTENED row produces new findings
      naming real routes (measured +24 findings, errors 115 → 145, from requiring `url` on `Offer`); and
      a WEAKENED row is refused with its message and the run returns to the baseline count. Adding a
      type no site publishes yields zero new findings, correctly — the metric is NODES found, not rows
      declared, so do not read that as the data being ignored.
    - A loader path override by env var (e.g. `SD_REQUIRED_TABLE`) is the test seam that makes those
      three proofs possible without editing the repo; keep it, and give a consumer its own copy only
      through the vendoring pass. Recipe: `references/required-table-as-data.md`.
    - **A negative test whose fixture silently no-ops is a FALSE GREEN, and it looks exactly like a
      hole in the guard.** Two weakening fixtures (drop a `[[types]]` row, drop a `[[positions]]`
      row) failed to apply their regex, the loader accepted an unchanged file, and the verdict read
      `ACCEPTED` — i.e. "the ratchet does not hold". Assert the fixture CHANGED before reading any
      verdict (`assert new != src`, or hash/line-count), cut blocks by a line RANGE you have printed,
      and re-run: both were then refused, and the positional guard named what it caught
      (`drops positional rules ['*.itemOffered']`). A guard is only proven by a fixture that is
      proven to differ. Apply the same discipline to the EDITS you make to a checker: drive multi-site
      edits from a script that ASSERTS each pattern's match count and aborts the write on 0, use `re.M`
      for `^`-anchored patterns (a `^import x` pattern without it matches at most once, at the very start
      of the string, and otherwise applies nothing), capture indentation (`(\s+)`) instead of
      hand-counting leading spaces (a 20-vs-22-space miscount matched nothing, twice), and after a
      replacement grep the artifact for the literal you meant to remove — a `count=1` default left two of
      three hardcoded values in place while the summary line claimed the fix had landed.
    - **A required row is INERT unless the walker descends into the property that holds it — so prove the
      new rule FIRES.** Adding `[[types]]`/`[[positions]]` rows for `Offer` while the traversal's
      nested-key list never enters `offers` applies the requirement to nothing and leaves the gate green;
      same silent-no-op shape as a `VideoObject`/`ListItem` row whose property is never entered. After
      adding a row, run the gate over a COPY with one required property stripped and assert it goes red
      naming the type AND its positional parent (`nested Offer missing required property 'price' (in
      Event)`), then re-run clean. A row you never watched fire is a row you never tested.
    - **Before adding a guard for a state, grep for the mechanism that already catches it — and treat a
      reviewer's finding as a CLAIM, not as a defect.** A proposed "zero nodes parsed must fail" floor
      was already enforced by the runner's own zero-count precondition (`gate could not run: check 'x'
      measured 0 items`), so the added duplicate could never fire while two mechanisms claimed credit for
      one behaviour. Verify a review's finding against the code before implementing it: a unanimous
      review is not evidence, and an unreachable guard leaves the next reader believing a hole was
      closed.

39. **A gate you cannot RUN is not a gate that passed — and the canonical repo is where to find out.**
    Every invocation of the canonical checker in its own repo exited 2 (`vocabulary snapshot not
    found`), so that repo's 227-fixture suite reported **every** case `exit=2` and had been unable to
    run at all; no rule was exercised there. Cause: `scripts/schema-org-types.txt` (933 types, pinned
    by the policy's `vocab_version`) was never tracked in the canonical repo while every vendored
    consumer copy carried it — so running with a CONSUMER's config worked and running with the
    canonical config did not, which is why it stayed invisible. Restoring the vendored file beside the
    policy made the suite pass (`all fixtures behaved as expected`, exit 0) with the data-driven table
    in the load path. Four habits, all cheap:
    - **Run the tool by hand, in the repo you are about to change, before trusting any green** — and
      read exit 2 as "I broke", never as a site verdict (rule 5). A suite whose every case says exit 2
      is a broken instrument, not a failing estate.
    - **An untracked required data file that exists in vendored copies is the asymmetry to hunt.** The
      fix is "vendor it into canonical and track it", not "generate it at run time".
    - **Fix the message that sent you in circles.** The die() text named
      `scripts/fetch-schema-org-types.py`, which does not exist anywhere in the repo, so the
      documented remedy was a dead end; it now names the real provenance. An error message naming a
      nonexistent script costs the next reader the same detour.
    - **Do not mutate the tree while a suite is running.** Moving that snapshot out for a message test
      mid-run produced two false failures whose stderr quoted the new text — a failure that arrives
      during your own concurrent edit is a suspect, not a finding. Re-run clean before believing it.

40. **Relocating a file changes WHICH GATES ENUMERATE it — a move out of an excluded path turns a
    quiet skip into a hard failure.** Repo checkers skip by path substring, so a file that lived
    inside an excluded directory is graded the moment it leaves it: measured, moving one handout out
    of `site/onboarding/` made the site validator's "chat script present" check fire on it and
    blocked the publish step, while the robots change that was the actual subject of the commit
    needed no move at all. Grep every checker in the repo for the path before relocating
    (`git grep -n '<dir>/' -- tests/ .github/ site-tools/`), decide deliberately whether the moved
    file SHOULD be graded, and when the goal is only a meta/robots edit prefer the change that
    leaves the path where the skip already applies.

- Month-only dates must be quoted strings (`api_end = "2026-08"`). Bare partial dates make the file
  unparseable, and a malformed config exits 2 (gate broke, not site broke).
- **Table order changes key ownership.** Inserting a `[hosts]` table above `report_only` moved that
  key out of `[gate]`, silently turning report-only into a failing gate (191 error findings, exit 1).
  Keep every extra table last, and say so in a comment.

## Artifact fidelity — measure, never assume

Before wiring, compare block counts and `@type` multisets across candidate surfaces for one route
per template, then gate the surface that matches the rendered page. A stale local build output gave
wrong numbers once ("reading static misses half the routes"); a clean rebuild of the same repo
showed static as a superset, zero fallback-only routes, and 69 duplicate route keys in `static/`
that would have produced 69 false findings per run. Pin the adapter version; a version change
invalidates a recorded parity result. A route that yields no JSON-LD where the baseline says it
should is an error, never a pass.

A count is evidence only together with the validator version and the SHA it came from — record both
beside any number you write into a plan, because plan numbers propagate as facts and a wrong count
changes how the next reader wires the gate. When a lane's measured count contradicts an earlier
orchestrator number, re-derive from a clean build at the named SHA before overriding: the lane ran
the instrument, while a hand-built estimate, a run against a stale build output, and a run on a
a feature branch all lose to it.

**Two lanes disagreeing about a LIVE fact outrank both of them until you fetch it yourself.** One lane
reported a roster route as 404, another as 200; the page itself answered 200, and the 404 was about the
API endpoint underneath it — an endpoint's 404 is never the page's 404, and a runtime route can serve
fine while the endpoint behind it does not. Reproduce a live claim against the plain surface before
acting on it in EITHER direction: the same discipline that stops you fixing a page that was never
broken stops you dismissing a real defect found by a lane that reasoned from the wrong instrument.

**Measure the LIVE artifact with a cache-buster and a PARSER, never a regex on a plain fetch — two
independent measurement errors both looked like "the deploy did not land".** Verifying a just-merged
fix on the live edge, a plain `curl` returned a cached copy (field absent) and a pattern expecting
`"validFrom":"` could never match the shipped form `"validFrom": "` (space after the colon), so the
regex reported MISSING on a page that carried the field. A cross-check minutes earlier had used a
looser pattern and found it — that disagreement is the tell that the INSTRUMENT is unstable, not the
site. Fetch with a cache-busting query (`?cb=$(date +%s%N)`), extract the JSON-LD blocks and parse
them as JSON (`json.loads`) before asserting a field, and when two measurements of the same fact
disagree, settle it with the parser rather than picking the one that fits the expectation.

**A local checkout is not the artifact — read from `origin/main` or a worktree cut from it.** A tree
that is dirty or behind is a *different program*, and reading one produced two false conclusions in
one session: a stale file showed rating markup that `origin/main` had already removed, which had a
branch opened to "fix" working code; and a long-lived checkout 209 files dirty and behind `main`
could not reproduce a CI failure at all, because it was not the code CI ran. Before trusting
anything you read, compare `git rev-parse --short HEAD` against `origin/main`, and audit the file CI
would see (`git show origin/main:<path>`, or a worktree cut at that SHA) rather than the copy on disk.

**A green gate proves the surface parsed, not that the string a human reads is there — grep the built
artifact.** The gate is a parser over extracted data, so it says nothing about a link, heading or
sentence you added in ordinary markup, and nothing about a string you removed. Close the loop cheaply:

```bash
npx tsc --noEmit && npm run lint && npm run test && npm run sd:contract && npm run build
npx @cloudflare/next-on-pages          # writes .vercel/output — the surface the gates read
npm run sd:check                       # read its own summary line, not just the exit code
find .vercel/output/static -path '*<route>*' -name '*.html'
grep -o 'https://<added-host>' .vercel/output/static/<route>.html | sort | uniq -c
grep -c -i '<removed-string>' .vercel/output/static/<route>.html    # must be 0
```

Count both directions whenever the change is a removal: the new strings present AND the retired
strings at zero. A change that only deletes something has no positive grep to show, so the zero
count IS the evidence. Confirm which artifact your framework emits before reporting a miss — an
app-router project prerenders the route to `.vercel/output/static/<route>.html` (`/links` →
`links.html`), while a `getStaticProps` project writes `.next/server/app/<route>.html`. Carry the
counts into the commit body: typecheck, test counts, contract counts, `sd-check error=0
routes_checked=N`, and the artifact grep. Numbers, not adjectives.

## Multi-lane delivery pattern that worked here

- One worktree per lane at `~/Desktop/Projects/.worktrees/<lane>` cut from `origin/main`. Never
  `/tmp` (macOS sleep reaps it and `git worktree list` then lies); run `git worktree prune` at
  integration. Cut it with an explicit branch: `git worktree add -b <lane-branch> <path> origin/main`.
  Checking out the remote ref with no `-b` gives a detached HEAD, `git branch --show-current` returns
  empty, and the platform treats the checkout as non-production. A bare `git worktree add <path> main`
  fails outright once any other worktree holds `main` (`fatal: 'main' is already used by worktree at
  …`), which is the normal state on a repo with several live lanes, so have the `-b` form ready first
  rather than discovering it mid-lane.
- **A fresh worktree has no `node_modules`, so `node --test` there fails with
  `ERR_MODULE_NOT_FOUND` — a missing-dependency artifact, not a defect in your change.** Compare
  the lockfile hashes first, then either symlink the main checkout's deps
  (`ln -s <main>/<app>/node_modules <worktree>/<app>/node_modules`) or install. Before attributing
  ANY local red to your change, run the same test at the pre-change commit: if it fails there too,
  the failure belongs to the environment, and reporting it as a regression is a false alarm the
  user then has to disprove.
- **Symlink the env file by the name the toolchain actually reads, and check the target exists.**
  `ls <main>/<app>/.env*` first: a repo that ships `.env.local` (and only an `.env.example`) has no
  `.env`, so the conventional symlink is dangling, and Next.js treats that as fatal rather than as
  missing config — the build dies with `ENOENT: no such file or directory, stat
  '<worktree>/<app>/.env'` while the correct env sits right there. Link `.env.local`. A wrapper that
  bundles the gates plus a token (`verify:predeploy` needing `CLOUDFLARE_API_TOKEN`, normally
  CI-only) has the same shape: run the individual steps, say which wrapper you substituted, and
  never read its token failure as a failing change.
- Lanes write code and fix site files; they never commit and never push. The orchestrator vendors
  the canonical files, stages on an isolated branch, pushes, and re-runs every lane proof in a
  clean tree.
- Handoff per lane: status, exact paths, raw command output, proof-artifact paths, blockers, HEAD
  plus the base SHA it was cut from, and a statement that proofs re-run from that SHA with no
  lane-local state.
- A green pushed branch is not a green CI run: check whether the gate's workflow actually triggers
  on that ref before claiming it is verified. Wiring that only triggers on push-to-`main` leaves a
  branch push proving nothing, so add a `pull_request` trigger (the gate then proves itself
  pre-merge) or merge and watch the run; never report the push itself as gate proof, and say
  plainly in the handoff which of the two it was.

## Site notes worth carrying

- tantrastudio.app: the marketing site is served by Cloudflare Pages, but **the `/team/*` surface is
  rendered at RUNTIME** by `functions/team/[[path]].js`, which proxies the app's render
  (`src/public-team.js` `pageShell`) and dresses it with the site's chrome. So `site/team/*.html` are
  DEAD FILES that contain perfect canonicals and are never served, and `--dir site` grades the dead
  file while the live page has no canonical at all — dir mode is structurally blind here, and the
  markup that exists in the repo (`Person` ×19, `ProfilePage` ×6) reaches zero live money routes. Grade
  this surface live (`site-tools/check-team-surface.py`). `gen-sitemap.py` reproduces
  `site/sitemap.xml` exactly — read the url count from `--check`, never from a note like this one, and
  treat an apparent drift as a stale clone before suspecting the generator. The roster's session pages
  are advertised only if `site-tools/team_sessions.py` feeds the generator.
- maxpetrusenko.com: canonical host is `www` (apex 301s); the homepage is dynamic and appears in no
  file surface, so homepage schema is only verifiable at source level. The repo is **PUBLIC**, so
  branch protection is free here (required check = the gate job name); TantraStudio (personal, private)
  and GEO-Analyzer (org, private) answer 403 until a paid plan, and their real protection is the
  deploy-path gate rather than a PR check.
- geo-analyzer: no adapter build; the gate reads a locally served production build.
- All three properties sit behind Cloudflare bot protection that answers **403 to automated clients from
  datacenter address ranges** while the same request from a residential address succeeds. So a
  `robots.txt` `Allow:` for AI crawlers is not evidence they can reach the site — verify reachability
  with an off-network request (or the host's own analytics) before claiming a property is crawlable, and
  expect a live crawl run from CI to be blocked for reasons that have nothing to do with the site.
