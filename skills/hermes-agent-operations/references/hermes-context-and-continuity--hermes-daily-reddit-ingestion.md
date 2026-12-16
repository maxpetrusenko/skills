---
name: hermes-daily-reddit-ingestion
description: Add r/hermesagent to daily update ingestion, pull one useful current item, smoke-test it when feasible, and preserve only durable lessons.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, reddit, ingestion, rss, daily-updates, skills]
---

# Hermes daily Reddit ingestion

Use this when the user wants daily Hermes update workflows to include r/hermesagent and to turn that feed into something useful instead of passive scrolling.

## Goal

On each review cycle:
1. fetch recent r/hermesagent posts reliably
2. identify one genuinely useful current item
3. smoke-test the actionable part on this machine when feasible
4. keep only durable lessons in memory/skills

## Current machine facts

- Reddit RSS may return a block page unless requests use a browser-like User-Agent.
- On this machine, `https://www.reddit.com/r/hermesagent/new/.rss` works reliably via `curl` when `-A 'Mozilla/5.0 HermesAgent/1.0'` is set.
- The daily digest source script is `~/.hermes/scripts/ai_updates_digest.py`.
- Community skills from `skills.sh` may require explicit install confirmation; piping `printf 'y\n' | hermes skills install <id>` works for bounded smoke tests.

## Preferred source

Primary:
- `https://www.reddit.com/r/hermesagent/new/.rss`

Fallbacks:
- `https://old.reddit.com/r/hermesagent/`
- direct repo or product link from a known post when RSS content already exposes it

## Reliable fetch pattern

Use this exact pattern first:

```bash
curl -L --silent --show-error --max-time 25 \
  -A 'Mozilla/5.0 HermesAgent/1.0' \
  'https://www.reddit.com/r/hermesagent/new/.rss'
```

If parsing inside Python, preserve the same UA behavior in the fetch function.

## Workflow

### 1. Inspect the feed
- Pull the RSS.
- Extract recent titles, links, and summaries.
- Ignore low-signal posts like generic pricing chatter, vague opinion prompts, or repost noise unless they point to a concrete tool or workflow.

### 2. Pick one useful item
Prefer items that are:
- directly usable in Hermes
- testable in under a few minutes
- likely to compound later

Good examples:
- a new skills repo
- a workflow fix
- a browser/auth workaround
- a Hermes-compatible plugin or integration

### 3. Smoke-test it
Do the smallest realistic proof, not a giant install.
Examples:
- inspect a linked skills repo with `hermes skills inspect ...`
- install one narrow safe skill
- run a read-only CLI command
- verify that a repo/endpoint is reachable and shaped as expected

Avoid broad installs, account linking, or risky automation unless explicitly requested.

### 4. Persist the right thing
- Save the user's preference for daily Reddit ingestion in memory if not already present.
- Save durable machine-specific lessons in memory only if they are stable.
- Save the workflow itself as a skill when it proves reusable.
- Do not save transient post content as memory.

## Updating the daily digest script

When wiring r/hermesagent into `~/.hermes/scripts/ai_updates_digest.py`:

1. add `('r/hermesagent', 'https://www.reddit.com/r/hermesagent/new/.rss')` to `RSS_SOURCES`
2. add an allowlist like:

```python
ALWAYS_INCLUDE_SOURCES = {
    'r/hermesagent',
}
```

3. include items from that source even if they do not match the normal AI keyword filter
4. ensure `curl_get()` sends a browser-like User-Agent

Recommended `curl_get()` shape:

```python
def curl_get(url: str, timeout: int = 20) -> str:
    proc = subprocess.run(
        [
            'curl', '-L', '--silent', '--show-error', '--max-time', str(timeout),
            '-A', 'Mozilla/5.0 HermesAgent/1.0',
            url,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
```

## Known-good smoke test from this machine

A proven useful subreddit item was the Google skills repo:
- post topic: official Google skills for Hermes agents
- repo: `https://github.com/google/skills`

Bounded smoke test that worked here:

```bash
hermes skills inspect skills-sh/google/skills/skills/cloud/google-cloud-recipe-auth
printf 'y\n' | hermes skills install skills-sh/google/skills/skills/cloud/google-cloud-recipe-auth
```

Installed path after test:
- `~/.hermes/skills/google-cloud-recipe-auth/`

## Verification

After changes:
1. run `python3 -m py_compile ~/.hermes/scripts/ai_updates_digest.py`
2. import the script and confirm `fetch_rss_candidates()` returns `r/hermesagent` items
3. run one bounded smoke test from a selected post
4. update todos and persistence only after verification succeeds

Example verification:

```bash
python3 - <<'PY'
import importlib.util, pathlib
path = pathlib.Path.home()/'.hermes'/'scripts'/'ai_updates_digest.py'
spec = importlib.util.spec_from_file_location('digest', path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
items = [x for x in mod.fetch_rss_candidates() if x['source']=='r/hermesagent']
print(len(items))
for item in items[:5]:
    print(item['title'])
PY
```

## Pitfalls

- Without a User-Agent, Reddit may return a network-security block page instead of RSS.
- If you rely only on keyword filtering, useful Hermes-specific posts may never enter the digest.
- Do not turn every subreddit find into durable memory; most posts are noise.
- Do not do large installs just to prove a post is real.
