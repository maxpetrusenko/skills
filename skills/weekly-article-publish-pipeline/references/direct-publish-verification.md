# Direct publish verification — does posting to target X work?

Use when the question is "does the publish handoff work for target X", NOT "why did the article fail".
Answers it in ONE POST instead of a ~45-minute pipeline run (see the SKILL.md rule: don't re-run generation to test the handoff).

## 1. Resolve the target's publish URL + token
The controller reads an env FILE, not the process environment:

- `--env-file` default = `~/.agent-fleet/weekly-app-articles/env`
  (`DEFAULT_STATE_DIR = Path.home() / ".agent-fleet/weekly-app-articles"`, `DEFAULT_ENV_FILE = DEFAULT_STATE_DIR / "env"`).
- Keys: `BLOG_PUBLISH_URL_<TARGET_ID uppercased, '-' -> '_'>` and the matching `BLOG_PUBLISH_TOKEN_...`
  (e.g. `BLOG_PUBLISH_URL_GEO_ANALYZER`).
- `resolve_publish_config` enforces `urlparse(publish_url).hostname == urlparse(target["domain"]).hostname`,
  so a target posts to a receiver on its OWN domain.

These keys are NOT in the self-hosted runner's launchd plist, `env.sh`, or runner `.env` — read the dotenv file directly.

## 2. POST a known-valid payload
- Known-valid v4 payload: `manager/scripts/tests/fixtures/weekly-blog-publisher-v4.json` (the Python producer fixture).
- MUST set a browser-like `User-Agent`. The default `Python-urllib/x.y` is blocked by Cloudflare -> `403`, `error code: 1010`.
  The controller sets `HTTP_USER_AGENT`; mirror that (any non-`urllib` UA works).
- Headers: `Content-Type: application/json`, `Authorization: Bearer <token>`.

Probe (run where the dotenv lives, e.g. on max-mini; scp the fixture to `/tmp/v4fix.json` first):

```python
import json, pathlib, urllib.request, urllib.error

env = {}
for line in pathlib.Path.home().joinpath(".agent-fleet/weekly-app-articles/env").read_text().splitlines():
    line = line.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    k, v = line.split("=", 1)
    env[k] = v.strip().strip('"').strip("'")

url = env["BLOG_PUBLISH_URL_GEO_ANALYZER"]
tok = env["BLOG_PUBLISH_TOKEN_GEO_ANALYZER"]
payload = json.load(open("/tmp/v4fix.json"))

req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode(),
    method="POST",
    headers={
        "Content-Type": "application/json",
        "Authorization": "Bearer " + tok,
        "User-Agent": "Mozilla/5.0 (compatible; HermesWeekly/1.0)",
    },
)
try:
    with urllib.request.urlopen(req, timeout=90) as r:
        print("HTTP", r.status, r.read().decode()[:700])
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read().decode()[:700])
```

## 3. Read back and interpret
- Success body: `{"ok":true,"publicUrl":"https://<host>/blog/weekly/<slug>","alreadyPublished":false,"warnings":[]}`.
- Confirm the read-back, don't trust the 200 alone: `curl -s -o /dev/null -w '%{http_code}' <publicUrl>` -> 200, and the page `<title>` equals the article title.
- A 200 proves the handoff/receiver end-to-end. The fixture slug is synthetic (`cross-language-fixture`); remove it once the handoff is proven (recipe below) rather than leaving a stray card on the public blog.
- POISONING WARNING: a successful POST records a publication for the CURRENT ISO week, so the next REAL weekly run for that target short-circuits with `already_published_this_week` and reports `published: true` plus the FIXTURE's `public_url`. A run that reports `success` may therefore be the duplicate guard, NOT real generation — always inspect `public_url` (a fixture slug means the guard fired, nothing was generated).
- CLEANUP (do it, don't work around it): a Cloudflare D1 delete on the worker's `weekly_blog_articles` table, run from the Mac whose `wrangler` is authenticated — the deploy token's D1 scope is not the blocker it looks like, and running the delete from the runner's shell is what produces `7403 not authorized`. Back the row up first, delete by the fixture's own run id, then verify the index drops the slug and the page returns 404:

```bash
cd manager/workers/weekly-blog-publisher
mkdir -p /tmp/d1-backup
wrangler d1 execute weekly-blog-publisher --remote --json \
  --command "select * from weekly_blog_articles where run_id='fixture123456';" > /tmp/d1-backup/fixture-row.json
wrangler d1 execute weekly-blog-publisher --remote --json \
  --command "delete from weekly_blog_articles where run_id='fixture123456' and host='geo-analyzer.com';"   # expect changes: 1
wrangler d1 execute weekly-blog-publisher --remote --json \
  --command "select slug,week_start from weekly_blog_articles where host='geo-analyzer.com' order by week_start desc limit 4;"
```

  The same `select` shape (host, slug, week_start, published_at, run_id) is how you answer "what is actually live for this target, per week" — read it BEFORE deciding a week is free, because `week_start` and the date the card displays can sit in different ISO weeks. A fixture planted into a future week blocks that future week, not the current one.
- To sidestep the guard entirely when you only want to measure generation, use `--prepare-only` (it skips the guard) rather than letting a verification POST stand in a real week.
- A non-200 carrying a contract error (`lacks capture proof`, `Version N inspected source`) points at the RECEIVER validator, not the payload author — go fix the receiver (see the SKILL.md receiver-locator rule).

## Why not a real payload
Reproducing a real controller payload requires the exact hashes the controller computes (article, review, manifest, framework). The fixture is enough for a receiver-only check. Only run the full pipeline when you actually need a real article published.
