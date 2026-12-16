# medium-share engine (additive to the draft lane)

Code: `maxpetrusenko/manager` `medium-share/`, deployed to `~/.hermes/scripts/medium-share/` on mini by `medium-share/deploy-mini.sh`.
Still draft-only: the engine never posts. It packages captions, cards and a social-poster payload.

Run: `python3 ~/.hermes/scripts/medium-share/run.py --lane new|older [--dry-run]`

What it adds over the plain draft recipe:
- ET-today detection with multiple articles per day, guid dedupe in the same state.json `records[]` (append-only).
- Friend link (`?sk=`) via `friend_links.json` override or `MEDIUM_FRIEND_LINK_CMD`; else plain URL and `friend_link_missing`.
  Mini's Medium profile is Cloudflare-blocked for automated browsers, so no automatic route exists yet.
- Grounding with `browse.sh stealth` (works on mini; plain `browse.sh get` is 403 there), RSS description fallback.
- DeepSeek captions: 8 candidates per network over 6 angles (story, question, scenario, thinking, pov, number), lint
  (no dashes/emoji/hashtags, X <= 280 weighted without link, LinkedIn 600-1000 with link second to last, IG hook <= 90),
  trigram similarity < 0.6 vs past hooks, angle differs from the last 5 posts, then a judge call preferring story/question.
- Cards 1200x675 / 1200x627 / 1080x1920 rendered from the approved template; IG bottom third kept clear for the link sticker.
- Older lane: catalog.json (export + earnings), pool older than 60d / unshared 90d / under 3 shares per 365d,
  score 0.5 earnings percentile + 0.3 staleness + 0.2 topic fit, seeded jitter in the top 5.
- LinkedIn link comment (`mshare/linkedin_comment.py`, own tab over CDP): "comment composer not found" is a FALSE NEGATIVE class.
  `wait_ready()` returns as soon as the owner-analytics link or the `• You` marker paints, which on a fresh SDUI post is ~4s
  BEFORE the comment editor mounts; judging `st["editor"]` from that pre-sleep snapshot refuses to comment on a page that has
  the editor. Fixed 2026-11-03: re-evaluate STATE_JS (up to 4 x 2.5s) after the settle sleep. Tell: repair reports `retry_wait`
  then `needs_human=1` after 2 attempts, while a manual CDP probe of the same permalink shows
  `[aria-label="Text editor for creating comment"]` visible + `• You` + analytics link. Post a stuck one from `medium-share/` with
  `MSHARE_MEDIUM_CDP=http://127.0.0.1:9334 ~/.browser-use-env/bin/python -m mshare.linkedin_comment <permalink> "<comment text>"` —
  idempotent (an existing Max comment carrying the article id returns ok/already) and verified by reload. The outbox retries link
  comments on a 30/180/720-min backoff and accepts the manual comment as done, so a manual fix reconciles itself (no double post).
  Unproven as of 2026-11-04: the Nov 3 18:03 `medium-new-article-share` run (post `urn:li:share:7523519792427978752`) still ended
  `browser fallback: comment composer not found (after 3 attempt(s))` + `live_verify_failed`, exit 1, after li-p3 (9334) had hung from 14:30.
  So three posts now need the manual comment above (Oct 29 `532307d3181f`, Oct 30 `af8663b9c46a`, Nov 3 Iran piece). Before blaming the
  editor, probe `curl :9334/json/version` and check for a wedged `agent-browser` pile; a hung CDP looks identical to a late editor mount.
  The API path is a separate, permanent 403 (`partnerApiSocialActions.CREATE`, missing `*_social_feed` scope), so every run exits 1 until the browser path lands.
- Run log JSONL compatible with `jobops_run_log.py` rows.
