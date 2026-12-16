# PandaVideo host subdomains

PandaVideo serves videos through several `player-vz-<acct>.tv.pandavideo.com.br` subdomains, and they behave DIFFERENTLY:

| Host pattern | Purpose | What you get |
|---|---|---|
| `player-vz-<acct>.tv.pandavideo.com.br/embed/?v=<id>` | The embed iframe src in the page | Player page, NOT the raw stream |
| `b-vz-<acct>.tv.pandavideo.com.br/<id>/playlist.m3u8` | **The real HLS stream** | Full length video; hand this to yt-dlp |
| `vod-...tv.pandavideo.com.br` | Streaming/subscription endpoint that errors | 6-second stub clip (or a `subscriptionStatus: canceled` config) |

Rule: for a PandaVideo id, download from the `b-vz-` (streaming) subdomain using the `<id>/playlist.m3u8` path. If you get a file ~6s / ~94KB, you used a non-streaming host — change the subdomain and re-verify with ffprobe.

The account host (`vz-e7a9e9bc-988` and the `b-vz-e7a9e9bc-988` prefix) is consistent within a library; fetch it from a known-good embed src. No auth token is required if you have the direct `b-vz-` URL.

Player internals: the Bubble bundle (`main.*.bundle.js`) references `api-v2.pandavideo.com.br` and a "sharelock" token flow, but you do not need to reverse it — the direct stream URL is enough.
