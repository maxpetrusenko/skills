---
name: x-article-intake
description: Save, remix, queue, or draft X Articles from natural-language Telegram messages, Whisper voice transcripts, shared X/arXiv/blog URLs, or a configured X Bookmark Folder. Use for "make similar", "create an article from this view", "add this research keeping most of the points", "save for article", "remix", "set bookmark folder", or "article queue".
---

# X Article Intake & Remix Skill

Handle any natural-language Telegram message or transcribed voice note where Max shares an article/X/paper link (or asks to configure/inspect the X Article intake queue or X Bookmark Folder).

## When to Use This Skill Directly (Do NOT route to `telegram_orca_route.sh`)

Trigger immediately when Max's message (typed or Whisper voice transcript) matches any of these intents:
- **Save / Remix / Queue an article idea**: contains an X, arXiv, Substack, Medium, GitHub, or blog URL with phrases like:
  - *"make similar"*, *"similar article"*, *"like this"*, *"save for article"*, *"remix"*
  - *"create an article from this view..."*, *"from my angle..."*, *"reframe..."*, *"counter..."*, *"argue that..."*
  - *"add this research ... keeping most of the points"*, *"keep the points"*, *"upgrade this"*, *"add papers"*
  - *"draft now"*, *"write now"*, *"create now"*
- **Configure X Bookmark Folder**: *"set bookmark folder <url-or-id>"*, *"watch bookmark folder <url-or-id>"*, or sends an `https://x.com/i/bookmarks/<digits>` link to watch.
- **Inspect the queue**: *"article queue"*, *"list article seeds"*, *"what's in the article queue"*, *"poll bookmarks"*.

## Commands on `mini`

Always invoke the CLI with `/opt/homebrew/bin/python3 ~/.hermes/scripts/x-articles/xa_cli.py intake ...`:

### 1. Save / Queue an Article Seed (Default)
Pass Max's exact raw message (with all URLs intact!) so deterministic parsing captures primary URL, extra research URLs, modifiers (`new_perspective`, `expand_with_research`, `keep_points_and_upgrade`, `similar_angle`), and Max's verbatim opinion:

```bash
/opt/homebrew/bin/python3 ~/.hermes/scripts/x-articles/xa_cli.py intake add \
  --source telegram \
  --text "<exact user message>" \
  --json
```

### 2. Production — Start It Now ("make similar" is not "save for later")

Run production immediately for **"draft now" / "write now" / "create now" / "generate now"** and for **"make similar article"** on a single link. "Make similar" is a request for an artifact, not a queue entry: the research cron only fires Mon/Thu 07:00 and the backlog cron Mon/Wed/Thu/Sat 08:30, so a bare queue can sit for days. Queuing alone stays correct for explicit "save for article" / "keep this" and batch bookmark intake.
First run `intake add` above to capture the `seed_id` (confirm `seed.run_now == true` or explicit immediate-draft request), then run `intake produce`:

```bash
/opt/homebrew/bin/python3 ~/.hermes/scripts/x-articles/xa_cli.py intake produce "<seed_id>" --max-rounds 2 --json
```

If `intake produce` will run longer than a quick reply window, launch it in the background (detached, logging to `~/.hermes/state/x_articles/intake/<seed_id>.log`) and immediately report the `seed_id` and that drafting has started. Confirm the process actually started: the research phase buffers output, so expect a 0-byte log for the first half minute and a live `xa_cli.py intake produce <seed_id>` child pid.

### 2b. Long-form X Article Sources (full body, not the teaser)

When the shared X post *is* the article (long-form post, or one linking `https://x.com/i/article/<id>`), the intake fetch only sees the teaser: `x.com/i/article/...` is a login wall and the syndication fallback returns the first paragraph. Get the real body with bird, which returns the entire long-form text:

```bash
set -a; source ~/.config/bird/x-cookies.env; set +a
/usr/local/bin/bird read <tweet-id> --json --plain
```

Save it as `~/.hermes/state/x_articles/intake/source-<tweet-id>.txt` and record it on the seed so later stages can find it (`primary_source.full_text_file`, `.full_text_chars`, `.fetch_method = "bird_read_full"`).

Know the ceiling before promising coverage: every source `excerpt` is capped at 1500 chars when normalized, and the pipeline's evidence gates only accept quotes that appear verbatim in `sources_manifest`. A 12k-char tutorial therefore reaches the writer as its thesis plus opening steps, enriched by live research. State that limit in the reply instead of implying the whole source is in play, and offer to wire the full text through when Max wants the original's full structure reproduced.

### 3. Set X Bookmark Folder
Accepts either a full `https://x.com/i/bookmarks/<digits>` URL or raw numeric folder ID:

```bash
/opt/homebrew/bin/python3 ~/.hermes/scripts/x-articles/xa_cli.py intake set-folder "<url-or-id>" --json
```

Optionally run a poll right after setting the folder if Max asks to pull bookmarks immediately:

```bash
/opt/homebrew/bin/python3 ~/.hermes/scripts/x-articles/xa_cli.py intake poll-bookmarks --count 20 --json
```

### 4. Inspect Article Queue

```bash
/opt/homebrew/bin/python3 ~/.hermes/scripts/x-articles/xa_cli.py intake list --status queued --json
```

Use `--status all` if Max asks for past/drafted seeds too.

## Telegram Reply Format

Keep replies crisp, scannable, and concrete:

- **On `intake add`**:
  - **Seed ID**: `<seed_id>` (note if `duplicate: true`)
  - **Mode / Modifiers**: `<mode>` (`<modifiers>`)
  - **Title**: `<extracted title>`
  - **Primary / Extra URLs**: `<primary_url>` (+ any `extra_research_urls`)
  - **Captured Opinion**: `<user_opinion>` (if present)
  - **Next Action**: `Queued for next research & drafting cycle` (or `Drafting now in background` if `run_now`)
- **On `intake set-folder`**: confirm folder ID, folder URL, and that the `xa05intake26` watcher cron polls it every 2 hours (`15 */2 * * *`).
- **On `intake list`**: numbered list of queued seeds with `seed_id`, `mode`, `title`, and `primary_url`.
