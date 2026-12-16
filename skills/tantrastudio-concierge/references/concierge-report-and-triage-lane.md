# Concierge "report a problem" lane + the autonomous triage lane

Read when touching the widget header, `/api/public/chat/report`, the Notion ticket
pipeline, or `scripts/tantra-issue-agent.mjs`.

## The visitor path

`?` button (`.chat-help`) sits in `.chat-header` immediately before `.chat-close`
(`site/assets/chat.js`) and opens the report form. **Max's direction is a MODAL overlay
dialog appended to `document.body`, not a form inline in the chat's action row** — the POST
payload below is the frozen contract, the presentation is not, and a future session must not
"restore" the inline variant as a regression. It posts to
`https://app.tantrastudio.app/api/public/chat/report` (the widget is served from
the static site and the API lives on the app host — the call is cross-origin and reuses the
existing `chatCorsOrigin()` allowlist in `server.js`).

Frozen request/response shape and the safety ordering (origin → honeypot → limiter →
validate → idempotency → deliver) are in `docs/plans/chat-issue-report-phase-0-2026-09-13.md`.
Everything is best-effort per channel: a failed Resend send or Notion write still returns
`200 {ok:true}` with the failure in `warnings[]`, and one structured audit line is logged.

## Notion: which token, and why

The tickets database is **`Tantra Studio Tickets`, id
`113272b5-6797-82da-9fcb-810da4a014c2`** — it already existed; do not create a second one.

**Only the token stored as `NOTION_TOKEN_API_MCP` can WRITE to it.** `NOTION_TOKEN`,
`NOTION_API_KEY` and `HERMES_NOTION_API_KEY` all return 200 on a GET of the database and
`403 restricted_resource` on any page create or database PATCH — so a read-only probe
looks healthy while every write silently fails. Config reads `NOTION_TOKEN_API_MCP`
first for exactly this reason. The same token is a repo secret (for the triage workflow)
and a Coolify app env var.

Ticket shape: `Name = "[site chat] <first 80 chars>"`, `Type=Task`, `Status='Not started'`,
`Priority=Medium`, `Source='visitor_report'`, `Agent verdict='unstarted'`,
`Evidence=<pageUrl>`, plus one trailing `code` block (language `json`) whose `plain_text`
must round-trip through `JSON.parse` — the triage lane reads ONLY that block.

## The triage lane

`scripts/tantra-issue-agent.mjs` (CLI: `--dry-run` default, `--once`, `--fixture <file>`).
Scheduled by `.github/workflows/concierge-report-triage.yml` on `[self-hosted, mini]`.

- Verdicts: `unstarted` → `confirmed_shipped` | `fix_ready_pr` | `cannot_reproduce` |
  `needs_review`.
- **A deterministic script must not pretend to reason.** It classifies from a reviewable
  rule table, then shells out to `TANTRA_ISSUE_AGENT_CMD` for the failing test and the fix.
  With that variable empty it FAILS CLOSED: classify + raise an issue, change nothing.
- The fix may only touch `site/`, `tests/`, `docs/`. `src/**`, `server.js`, `app/**`,
  `.github/**`, `drizzle/**`, `functions/**` and any auth/payment/secret path force
  `needs_review`. `TANTRA_ISSUE_AUTOSHIP=0` is the default and means branch + PR, never
  main. Autoship only ever applies to `site/` + `tests/` paths.
- The report text reaches the agent process on **stdin**, never as a shell argument — a
  visitor report is untrusted data and must not be able to smuggle a command.
- Kill switch: `~/.hermes/tantra-issue-agent.disabled`. Daily cap: `TANTRA_ISSUE_MAX_PER_DAY`.

**Live blocker to check first:** unattended fixes need an AUTHENTICATED agent CLI on the
mini. As of 2026-09-13 both `claude` and `codex` there are unauthenticated (revoked OAuth /
reused refresh token), and `ANTHROPIC_API_KEY` from Doppler answers "Credit balance is too
low". So the lane ships fail-closed until Max re-auths one of them or points the variable
at a funded provider. Verify the CLI with a one-line prompt before believing a fix landed.

## Widget changes break two suites — plan for it

`tests/public-chat-slice1.test.mjs` hard-codes `(chatSource.match(/<svg\b/g)||[]).length` and
its fake DOM has no `insertBefore`. Any new affordance in the widget must update that count
AND the shim, or six tests throw. The shim now models `insertBefore`, so the widget's real
insertion path is exercised there.

## Relative-import depth is a real, silent failure class

`tsc --noEmit` does NOT catch a relative import that points at a file that does not exist,
and unit tests that import `src/` directly stay green while the Next server cannot boot.
Measured: a route one directory deeper than its sibling kept the sibling's `../` depth and
killed the entire Playwright webServer with `Module not found`.

`tests/route-imports-resolve.test.mjs` now walks `app/`, `lib/` and `components/` and
asserts every relative import resolves on disk. Keep it green; it is the only gate that
catches this before boot.

## A queued deploy is not a failed one — one runner, one job

The mini's self-hosted runner executes ONE job at a time, so a long sibling job holds it and
a later push's deploy sits `queued` with `steps=0` and `runner_name=none` for ten minutes or
more. That is a queue, not an outage: confirm with
`gh api repos/<owner>/<repo>/actions/runners --jq '.runners[] | "\(.status) \(.busy)"'` plus
the per-job `status`, then wait. The longest pole is usually a browser suite that is itself
labelled "report only, never gates the deploy" — so expect a push to land its deploy a while
AFTER its own gates reported green, and never start diagnosing a broken deploy while the
runner is still busy.

## Bumping an asset version (do this in the SAME commit as the asset edit)

The repo ships the bump and its gate, so this is one command plus a check:

```bash
python3 site-tools/bump-asset-versions.py chat.js=4 chat.css=4   # rewrites every page + the lockfile
python3 site-tools/bump-asset-versions.py --check                 # must print ASSET-VERSIONS OK
python3 site-tools/bump-asset-versions.py --show                  # what token each asset currently carries
```

`--check` runs inside `publish-site.yml`'s deploy job (same job, before the deploy step) and in
`site-tools/publish.sh`, so a content change with an unchanged token cannot reach production.
It is negative-tested: appending one comment line to an asset makes it exit 1. An asset listed
as `no ?v= at all` has no cache key that can ever change — give it one the first time you edit
it. Keep `site-tools/courses-copy.json` and `site-tools/courses-templates/*.tmpl` in step, since
they carry the same URLs as literal text and a `gen-courses` run would revert the bump.

## Verification recipe

```bash
# marketing site — curl the URL THE PAGES ACTUALLY REFERENCE, never the bare asset path.
# A bare-path curl only proves the edge holds the new bytes; a visitor's browser is keyed on
# the full URL including ?v=, so it can be serving the old file while that curl looks perfect.
curl -s https://tantrastudio.app/sessions | grep -o 'assets/chat.js?v=[0-9A-Za-z]*'
curl -s 'https://tantrastudio.app/assets/chat.js?v=<the token from above>' | grep -c chat-help           # 1
curl -s 'https://tantrastudio.app/assets/chat.js?v=<the token from above>' | grep -c 'Talk to a human'   # 0
# app endpoint, from an allowed origin (a real report DOES create a ticket + send mail)
curl -s -X POST https://app.tantrastudio.app/api/public/chat/report \
  -H 'origin: https://tantrastudio.app' -H 'content-type: application/json' \
  -d '{"message":"<3-2000 chars>","reportId":"rpt_probe","surface":"concierge","website":""}'
# email delivery proof is the RECEIVING api, not the send 200
curl -s 'https://api.resend.com/emails/receiving?limit=3' -H "Authorization: Bearer $RESEND_API_KEY"
```

A `403 origin_not_allowed`, `400 invalid_report` and a 6th `429 rate_limited` in the same
run mean the guards are working; a probe ticket titled as verification should be archived
after it proves the path.
