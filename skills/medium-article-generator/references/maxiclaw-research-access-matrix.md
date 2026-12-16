# Research access matrix on maxiclaw (verified 2026-12-07)

Use when the weekly YouTube-to-Medium run must satisfy the 20-source gate and the usual search tools fail.

- **X posts:** `web_extract` on the individual `https://x.com/<user>/status/<id>` URL returns the post text. `bird search` is disabled for the @maxsagent account (`ProductDisabled: Closed gate ... LatestTabSrpDenySuspendedUsers`), so discover X URLs with `web_search 'site:x.com ...'`, then open each URL.
- **Reddit:** reddit.com and old.reddit.com serve a bot wall, and `browse.sh` fails on both. Use the Arctic Shift API: `https://arctic-shift.photon-reddit.com/api/posts/ids?ids=<id>` and `.../api/comments/search?link_id=t3_<id>&limit=20`. Post + comment text is substantive enough to inspect; record the archive URL as the access route.
- **LinkedIn:** guest `linkedin.com/pulse/...` and `linkedin.com/news/story/...` pages return 200 via `web_extract`. Profile URLs are useless for discovery.
- **Specialist forums:** MacRumors and AppleInsider threads open cleanly with `web_extract`; each thread counts as one source.
- **Search:** DuckDuckGo via scrapling is CAPTCHA-blocked; Google News RSS (`news.google.com/rss/search?q=...`) and the built-in `web_search` are the working discovery surfaces.
- **GStack browse wrapper on this host:** `~/.hermes/skills/gstack/browse/dist/browse` execs a missing `~/Desktop/Projects/oss/gstack/browse/dist/browse`, so it fails before doing anything. Do not spend a repair cycle inside a timed cron run; use `browser_exec` for a quick live-page check, or curl for static proof.
- **Quota classes:** never substitute a class. If X or LinkedIn is genuinely unreachable after two routes, stop as `research_insufficient` rather than relabeling another class.
