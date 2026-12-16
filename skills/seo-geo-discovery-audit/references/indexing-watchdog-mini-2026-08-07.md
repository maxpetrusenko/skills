# Indexing Watchdog (silent site: probe on the always-on mini)

Built 2026-08-07 for tantrastudio.app after GSC was verified but before any
index existed. Detects the first indexed URLs WITHOUT burning tokens and
without polluting a chat session: a no-agent cron on the Mac mini that stays
silent until the domain shows up in search, then pings WhatsApp home channel.

## Why this shape

- Google SERP is hard-blocked from Max's IP; DDG `site:` gives clean
  "No results found" without CAPTCHA; Brave plain-domain query is the
  brand-surfaces signal; Bing via scrapling returns a JS shell (useless).
- The site is brand-new (zero index expected for 3-4 weeks passive, 2-5 days
  after GSC verify). Manually checking every day is forgettable; an LLM cron
  every day burns tokens for a "still nothing" answer. The no-agent script
  cron is zero-token and only speaks when there's news.

## The probe script (~/.hermes/scripts/tantra_index_probe.sh on mini)

Behavior: exit 0 with EMPTY stdout = silent (not indexed yet). Non-empty
stdout = indexed URLs, delivered verbatim by the cron.

1. Get a Brave key WITHOUT echoing it:
   `KEY_LINE=$("$HOME/.hermes/scripts/brave-key" export | tail -1)` then
   `eval "$KEY_LINE"` and read `$BRAVE_SEARCH_API_KEY`.
2. Query Brave API: `curl -s -m 20 "https://api.search.brave.com/res/v1/web/search?q=<domain>&count=10" -H "Accept: application/json" -H "X-Subscription-Token: $KEY"`.
3. Python one-liner filters results where `'<domain>' in r['url']`; if any,
   print `- title | url` lines. (Brave `site:` operator returns 0 even for
   indexed domains — use the plain domain query.)
4. If Brave empty, second signal via DDG html endpoint
   (`https://html.duckduckgo.com/html/?q=site%3A<domain>`); grep for
   "No results found" (silent) vs domain presence (print URLs).

## The cron (created on mini, not the laptop)

```bash
ssh maxiclaw 'zsh -lc "hermes cron create \"0 9 * * *\" --name tantra-index-probe --script tantra_index_probe.sh --no-agent --deliver whatsapp --repeat 30"'
```

- `--no-agent` = script IS the job; stdout delivered verbatim, empty = silent.
- `--deliver whatsapp` — VERIFY the target channel is actually connected
  before trusting delivery. On the mini (2026-08-07): `grep -E "✓|connected" ~/.hermes/logs/gateway.log` showed
  `✓ whatsapp connected` and `WHATSAPP_ENABLED=true`; Telegram adapter was NOT
  connected (`telegram adapter not connected yet`), Matrix deps missing. The
  messaging-delivery lesson "Telegram is the dependable channel" applies to
  the main Mac, NOT the mini — on the mini WhatsApp is the live one. Always
  check gateway.log on the target host, never assume.
- `hermes cron create` supports: schedule, --name, --deliver (origin/local/
  telegram/discord/signal/platform:chat_id), --repeat, --skill, --script,
  --no-agent, --workdir, --model/--provider. No `--toolsets` flag at CLI —
  restrict scope via --script + --no-agent instead.
- First run is next scheduled tick; verify with `hermes cron status` (shows
  ticker heartbeat) and `hermes cron list`.

## Verify the probe before scheduling

Run the script once on the mini by hand: `~/.hermes/scripts/tantra_index_probe.sh`
should exit 0 with empty output for a not-yet-indexed domain. If it prints a
PROBE_ERROR line instead, the key path is wrong — fix before trusting the cron.

## When it fires

Max gets one WhatsApp message with `- title | url` lines for the first
indexed pages. That is the trigger to: submit the sitemap again if needed,
URL-Inspect remaining priority pages, and stop the watchdog (or let the
repeat count expire).
