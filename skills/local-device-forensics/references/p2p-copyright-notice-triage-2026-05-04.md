# P2P Copyright Notice Triage — macOS Session Detail (2026-05-04)

## Scenario

User provided a copyright/P2P notice table:

- Content: Game of Thrones
- Release/file name: `Game.of.Thrones.S01-08.LostFilm.AlexFilm.Dub.Eng.BDRip.1080p`
- Owner/contact: Home Box Office, Inc. / IP-Echelon
- Notice ID: `WEB-20260502045656.298`
- Port: `53290`
- Timestamp: `02/05/2026 04:56`

Goal: check the local Mac for matching artifacts without deleting anything.

## Field-Tested Checks

1. Identify live machine:
   - `USER=maxpetrusenko`
   - `HOME=/Users/maxpetrusenko`
   - macOS 15.5 on Darwin 24.5.0
2. Spotlight searches:
   - exact release string
   - `Game.of.Thrones.S01-08`
   - `LostFilm AlexFilm`
   - `Game of Thrones LostFilm`
   - `Game of Thrones`
3. Read-only scans:
   - `~/Downloads`, `~/Movies`, `~/Desktop`, `~/Documents`, `~/Public`, `/Users/Shared`
   - small `.torrent`, `.magnet`, `.json`, `.plist`, `.dat`, `.resume`, `.fastresume`, `.conf`, `.ini` files
   - torrent/media app support directories under `~/Library/Application Support`
4. Live process/port checks:
   - bracketed `pgrep` patterns for uTorrent/Transmission/qBittorrent/Deluge/Stremio/Plex/etc.
   - `lsof -nP -iTCP:53290 -iUDP:53290`
   - listening TCP process list filtered for port/client names
5. Parsed uTorrent Web `settings.dat` with a small bencode parser to extract top-level keys and historical counters.

## Findings From This Session

No strong evidence for the specific accused release on this Mac:

- No exact release filename/path match.
- No `.torrent`/metadata match for `Game.of.Thrones.S01-08.LostFilm.AlexFilm...`.
- No current process using port `53290`.
- No current torrent/media process.
- `/Users/maxpetrusenko/Downloads/Torrents` existed and contained old torrent files, but not Game of Thrones.

Relevant context:

- `/Applications/uTorrent Web.app` existed.
- `~/Library/Application Support/uTorrent Web` existed and was last modified around 2024-07-30.
- uTorrent Web `settings.dat` showed historical/default `save_path` of `/Users/maxpetrusenko/Downloads/Torrents` and `active_seeding_torrents: 7` historically. No current process was running.
- Stremio app/server state existed under:
  - `~/Library/Application Support/stremio-server`
  - `~/Library/Application Support/Smart Code ltd/Stremio`
- Stremio catalog cache contained generic Game of Thrones catalog metadata (`tt0944947`), but actual Stremio media cache `~/Library/Application Support/stremio-server/stremio-cache` was empty. Catalog metadata is weak evidence only.

## Useful Commands / Patterns

Bracket process regexes to avoid matching the grep/wrapper shell:

```bash
pgrep -afil '[u]Torrent|[T]ransmission|[q]Bittorrent|[d]eluge|[w]ebtorrent|[a]ria2|[s]tremio|[p]opcorn|[p]lex|[j]ellyfin|[e]mby' || true
```

Port check:

```bash
lsof -nP -iTCP:53290 -iUDP:53290 2>/dev/null || true
```

uTorrent Web bencoded settings can expose useful context:

- `active_seeding_torrents`
- `count_seeding_torrents`
- `save_path`
- stats timestamps / deleted torrent counters

Do not overclaim from uTorrent historical counters. They prove old torrent-client activity, not the specific notice.

## Reporting Lesson

Best report shape was concise:

- Start with “I did not find that specific artifact.”
- List what was checked.
- Separate exact negative evidence from contextual findings.
- Include NAT caveat: a home-IP notice could have come from another device on the network.
- Recommend safe cleanup only as next steps, not automatic deletion.
