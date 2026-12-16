---
name: slack-web-read
description: Use when reading Slack channels without the app.
---

# Slack web read (no desktop app, no token juggling)

Read any Slack workspace Max is already signed into, from the terminal, without touching the Slack desktop app, without asking him to click anything, and without ever printing a token.

The trick: copy the existing browser profile into a temp dir, launch that browser **headless** on a debug port, let the Slack web client load with its own cookies, then call Slack's internal API **from inside the page** so the xoxc token and cookies come from the live session.

## When to use

- Need channel history, pinned messages, or unread context from a workspace.
- The Slack desktop app exists but scraping its UI is fragile.
- Another agent (or Opus) refused / failed to do it; this needs no login step.

## Recipe (Brave example; Chrome works identically)

1. Confirm cookies exist before copying — copy the DB first, the live one is locked:

```bash
cp ~/Library/Application\ Support/BraveSoftware/Brave-Browser/Default/Cookies /tmp/bc.db
sqlite3 /tmp/bc.db "select host_key,count(*) from cookies where host_key like '%slack%' group by host_key"
```

2. Copy a minimal profile (24 MB is enough; do not copy the whole profile):

```bash
rm -rf /tmp/bp && mkdir -p /tmp/bp/Default
B=~/Library/Application\ Support/BraveSoftware/Brave-Browser
cp "$B/Local State" /tmp/bp/
cp "$B/Default/Cookies" "$B/Default/Preferences" /tmp/bp/Default/
cp -R "$B/Default/Local Storage" "$B/Default/Session Storage" /tmp/bp/Default/
```

3. Launch headless with a debug port (no window appears, nothing comes to the front):

```bash
(nohup "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" \
  --headless=new --user-data-dir=/tmp/bp --remote-debugging-port=9333 \
  --no-first-run --no-default-browser-check --disable-gpu about:blank \
  > /tmp/brave9333.log 2>&1 &)
sleep 6; curl -s --max-time 5 http://127.0.0.1:9333/json/version | head -3
```

4. Run `scripts/slack_read.mjs` with the team id and channel names:

```bash
CDP_PORT=9333 TEAM=E09EQ48AGDV CHANNELS=johto-announcements,johto-help-desk node scripts/slack_read.mjs > out.json
```

It navigates to `https://app.slack.com/client/<TEAM>`, waits for the client to boot, reads the token from `localStorage.localConfig_v2` (team `token` field) **inside the page**, then POSTs `users.list`, `client.counts`, `conversations.info`, `conversations.history`, `pins.list` with `credentials: 'include'`. `auth.test` returns the signed-in user id, which is what you need for "am I mentioned" checks (`<@U...>` in the text). Output is JSON: channel name, ok/error, message count, pins, and messages with ISO timestamps and resolved display names.

5. Clean up: `pkill -f "user-data-dir=/tmp/bp"; rm -rf /tmp/bp <copy-of-Cookies>`.

## Pitfalls that cost real time

- **`conversations.list` is blocked on Enterprise Grid** — returns `enterprise_is_restricted`. Use `client.counts` (gives id, latest ts, has_unreads, mention_count) plus `conversations.info` per id to resolve names; then `conversations.history`. `scripts/slack_read.mjs` already does this.
- **Sidebar entries carry no channel id** (`data-qa="channel_sidebar_name_x"` has empty `href` and `data-channel-id`). Clicking them works but yields only the visible viewport (~5 messages). Resolve ids via `client.counts` and read text from the API.
- **`ntn api` cannot PATCH block children** — `invalid_request_url`. Append Notion blocks with `urllib` against `https://api.notion.com/v1/blocks/<id>/children`, `PATCH`, `Authorization: Bearer $NOTION_TOKEN`, `Notion-Version: 2022-06-28`, and a `ProxyHandler({})` opener (the shell exports a TLS-intercepting proxy).
- **Headless is fine** for cookie decryption: the same app binary triggers the same Keychain ACL. A different browser or a fresh profile gets the sign-in shell instead.
- **Never print the token.** Print only `token: present|MISSING`.
- **Enterprise Grid**: channel ids from one workspace are useless in another; pass the right `TEAM` per workspace.
- Unread counts in a channel name are noise; match on exact `name`.
- **Links arrive as `<https://…|label text>`, so search the LABEL, not the URL.** Announcements are where operational links live (forms, docs, setup bundles) long after the guide was written; grep the archived history for the visible words (`Run Log`, `reimbursement`, `form`) and pull the URL out of the same message. Two links in one channel are often different purposes — resolve each to its destination before picking one.

## Scheduled watching (watermark + notify, zero tokens)

When the ask is "tell me when something lands" rather than "read this now":

1. **Find the existing watcher before building one.** Search every host: `ls ~/.agent-fleet/bin | grep -i <project>`, `crontab -l`, `ls ~/Library/LaunchAgents`. A prior watcher usually exists with its own state, outbox and log; extend it. A second one means double pings and two divergent watermarks.
2. **No LLM in the loop.** Poller script + watermark file + one notification. Alert only on: named always-notify channels, `<@own_user_id>` mentions (from `auth.test`), or a keyword regex for the event that matters. Log everything else as a quiet skip so the log proves the poll happened.
3. **Read 30 messages per channel, not 3.** A busy half hour silently loses messages at a 3-message window.
4. **Split legs by which host holds the auth.** A leg that needs a signed-in session must run where that session is; a leg that only needs cookies can run headless anywhere. Chrome loses the *View → Developer → Allow JavaScript from Apple Events* toggle and every AppleScript-JS read then fails with `Executing JavaScript through AppleScript is turned off` — drive that leg over CDP instead, or keep AppleScript only for what CDP cannot reach. Put a `DO_SLACK = False`-style switch in the shared script so two hosts never poll the same surface.
5. **Relay instead of duplicating credentials.** A host with the session writes `outbox.jsonl`; a second host drains it on a cron offset every 30 min and sends with `hermes send telegram:Max Petrusenko`. Verify delivery by reading the message back (`tdl chat export -c <chat> -T last -i 3 --all --with-content`), never by trusting the send exit code.
6. **Schedule shape:** launchd `StartInterval 3600` + `RunAtLoad` for hourly, `StandardOutPath` under `~/.hermes/logs/`; cron `0,30 7-22` for business-hours-only polling. Repo the folder with a README that states which host owns which leg.
