---
name: local-device-forensics
description: Use when checking Max's machine or home network for traces of suspicious local activity, copyright/P2P notices, unknown ports/processes, downloaded media/torrents, malware-ish persistence, or app artifacts. Focuses on safe read-only triage, evidence paths, and non-destructive cleanup recommendations.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [security, forensics, macos, p2p, network, triage, evidence]
    related_skills: [systematic-debugging, apple-reminders, hermes-agent]
---

# Local Device Forensics

## Overview

Use this skill for read-only local triage when Max asks whether something suspicious exists on his computer, especially:

- ISP/copyright/P2P notices with a title, release name, timestamp, and port.
- Unknown open ports or processes.
- Suspected torrent/Stremio/media artifacts.
- Suspicious persistence, launch agents, caches, app support dirs, or downloads.
- "Check my computer for X" where the answer must be grounded in live system state.

Default posture: verify from the live machine, avoid panic, avoid deleting anything unless Max explicitly approves cleanup. Report concise findings, paths, timestamps, and confidence.

## Safety and Scope

1. Keep the first pass read-only: `mdfind`, `find`, `lsof`, `ps`, `launchctl print`, metadata parsing, directory listings.
2. Do not hard-delete apps, caches, launch agents, torrents, or browser data without explicit approval.
3. If the suspicious activity is tied to a home IP, say clearly that this machine may not be the only device behind NAT.
4. Do not provide piracy assistance, source discovery, magnet links, evasion, or ways to continue infringing. The goal is local cleanup/diagnosis.
5. Redact secrets and avoid dumping browser DBs or account/session material. Quote only the short evidence needed.

## Security-Alert SMS / Account-Takeover Triage

Use this pattern when Max sends a suspicious SMS screenshot from a financial app, social account, or identity provider and asks "who is hacking me?" Keep the posture calm: classify the alert, separate phishing from real account events, and give immediate safe actions.

1. Do not call or reply to the number in the SMS. Do not click links. If action is needed, use the official app/site opened directly.
2. Identify the sender and message text from the screenshot. Search public reputation for the exact phone number and quoted phrase, but treat crowd-sourced reports as supporting evidence, not proof.
3. Check official vendor guidance for verified support numbers/domains and anti-phishing rules. For Cash App, official guidance says support calls are through `1 (800) 969-1940`; callbacks may come from `1 (858) 227-4267` or `1 (415) 523-2287`; suspicious Cash App texts/calls should be reported through the app or `cash.app/help`.
4. Search local Messages read-only for the exact sender/text and nearby related alerts. If `imsg` is unavailable, use the read-only SQLite fallback from the `imessage` skill against `~/Library/Messages/chat.db`.
5. Search Gmail for matching account-change/security alerts using exact phrases and vendor domains. Read headers for high-signal account alerts; phishing emails can pass SPF/DKIM for their own lookalike domains, so authenticate against the expected sender domain, not just `dkim=pass`.
6. Classify findings:
   - Likely phishing/noise: suspicious sender number/domain, no official account-change email, no in-app evidence, public reports match scam text.
   - Real compromise signal: official domain account-change email, password changed, new sign-in, new device, changed recovery/phone/email, or in-app account state changed.
   - Unknown: SMS looks real but external evidence is mixed; tell Max to verify in-app and contact official support.
7. Final shape: start with the verdict, then bullets for evidence, then immediate actions. Do not overclaim attribution to a human attacker unless you have logs/account data showing a source.

## P2P / Copyright Notice Triage

When the user gives a notice table or filename like a TV/movie release plus a port:

1. Identify the live machine and user context:
   ```bash
   printf 'USER=%s\nHOME=%s\nPWD=%s\n' "$USER" "$HOME" "$PWD"
   uname -a
   sw_vers 2>/dev/null || true
   ```
2. Search exact and fuzzy strings with Spotlight first:
   ```bash
   mdfind 'Exact.Release.Name.Here' | head -50
   mdfind 'Title keywords LostFilm AlexFilm' | head -50
   mdfind 'Game of Thrones' | head -50
   ```
   Treat generic title hits in password dictionaries, catalogs, source code, or app caches as weak/non-evidence.
3. Search common user-facing locations before broad home scans:
   - `~/Downloads`
   - `~/Movies`
   - `~/Desktop`
   - `~/Documents`
   - `~/Public`
   - `/Users/Shared`
   - mounted external volumes under `/Volumes` when present
4. Search torrent/media app state:
   - installed apps: `/Applications`, `~/Applications`
   - app support: `~/Library/Application Support/{uTorrent Web,Transmission,qBittorrent,Deluge,Stremio,stremio-server,BitTorrentHelper,Vuze,BiglyBT}`
   - preferences/containers/launch agents: `~/Library/Preferences`, `~/Library/Containers`, `~/Library/LaunchAgents`, `/Library/LaunchAgents`, `/Library/LaunchDaemons`
   - common torrent save paths such as `~/Downloads/Torrents`
5. Check live processes and the noticed port:
   ```bash
   pgrep -afil '[u]Torrent|[T]ransmission|[q]Bittorrent|[d]eluge|[w]ebtorrent|[a]ria2|[s]tremio|[p]opcorn|[p]lex|[j]ellyfin|[e]mby' || true
   lsof -nP -iTCP:<PORT> -iUDP:<PORT> 2>/dev/null || true
   lsof -nP -iTCP -sTCP:LISTEN 2>/dev/null | awk 'NR==1 || /<PORT>|uTorrent|Transmission|qBittorrent|Deluge|Stremio|aria2|Plex|Jellyfin|Emby/' || true
   ```
6. Parse config/metadata carefully:
   - uTorrent Web `settings.dat` is bencoded and can reveal historical `save_path`, `active_seeding_torrents`, and timestamps.
   - uTorrent `resume.dat` / `store.dat` may not be simple bencode; use strings/search before claiming parsed contents.
   - Stremio catalog cache can contain titles without proving playback/download. Actual cached media is usually under `~/Library/Application Support/stremio-server/stremio-cache`.
7. If a broad home scan is needed, prune obvious huge/noisy dirs (`node_modules`, `.git`, caches, browser caches) and search filenames plus small metadata files only. Do not dump raw DB contents.

## Evidence Classification

Use simple language in the final report:

- Strong evidence: exact filename/release path, `.torrent` containing exact release/title + tracker/hash, active process using the notice port, media file matching title/release, resume record with save path/title/hash.
- Medium evidence: torrent client installed with recent config, historical active seeding count, known save path with torrent files, Stremio server configured with BT settings.
- Weak evidence: generic title in browser/catalog/cache/password dictionary/source code; old app install with no matching content; unrelated occurrence of port number in random logs.
- Negative evidence: no exact/fuzzy artifact found, no current process/port, no matching saved media/torrent in common locations.

## Reporting Shape

Start with the answer:

```text
Checked this Mac. I did/did not find the specific artifact.

What I checked:
- ...

Findings:
- ...

Caveat:
- If the notice came from the home IP, another device behind the router could be responsible.

Safe next move:
1. ...
```

Keep it short unless Max asks for a full evidence log. Include exact paths only when useful.

## Cleanup Guidance

Do not clean automatically. If Max approves cleanup:

1. Quit the relevant app first.
2. Archive before deleting if there is any chance of needing evidence:
   ```bash
   archive="$HOME/Desktop/forensics-archive-$(date +%Y%m%d-%H%M%S)"
   mkdir -p "$archive"
   cp -a "<path>" "$archive/"
   ```
3. Remove or uninstall only named artifacts Max approved.
4. Verify no matching process/port remains and that the app is not in Login Items/LaunchAgents.

## References and Helpers

- `references/p2p-copyright-notice-triage-2026-05-04.md` captures the field-tested macOS workflow from a Game of Thrones / uTorrent Web / Stremio notice triage session.
- `scripts/p2p_notice_triage_macos.py` is a read-only helper for future macOS P2P notice checks. Copy/run it locally with a release/title/port and review output before summarizing.

## Pitfalls

- `pgrep -afil pattern` can match the wrapper shell command itself. Use bracketed regex (`[u]Torrent`) or verify with `ps`/`lsof`.
- `mdfind 'Game of Thrones'` returns generic false positives from dictionaries, source files, browser data, and catalogs. Exact release terms matter.
- Stremio metadata for a title is not proof of infringement; distinguish catalog cache from media cache.
- Historical torrent client config is not proof of the specific notice. Report it as historical context only.
- A closed port now does not disprove activity at the notice timestamp.
- Home-IP notices implicate the NAT/network, not automatically the current Mac.
