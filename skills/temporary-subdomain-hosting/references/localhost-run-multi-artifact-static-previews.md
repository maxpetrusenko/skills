# localhost.run multi-artifact static previews

Use this when a session produces several static artifacts (for example: a research report, PRD, share summary, and prototype) and Max needs one phone-openable temporary URL.

## Pattern

1. Put all share artifacts under one temp root:
   - `~/.hermes/tmp-hosts/<slug>/index.html`
   - `~/.hermes/tmp-hosts/<slug>/<artifact>.html`
   - `~/.hermes/tmp-hosts/<slug>/<artifact>.md`
   - `~/.hermes/tmp-hosts/<slug>/links.html`
2. Serve the directory locally with one `python3 -m http.server <PORT> --bind 127.0.0.1` process.
3. Start one localhost.run reverse tunnel to that port.
4. Treat the tunnel URL as unstable until every user-facing path is verified with a content-specific needle.
5. Persist `state.json` with the canonical verified `host`, `url`, local port, root, server/tunnel session ids or PIDs, verification details, and a note if previous emitted hosts returned 503.

## Verification rule

For a multi-artifact share root, do not only verify `/` or `index.html`. Verify each exact path you plan to send:

```python
import urllib.request
base = 'https://<host>.lhr.life'
checks = {
  '/links.html': 'Hermes Assist artifacts',
  '/mike-summary.html': 'Proposed next step',
  '/hermes-assist-app.html': 'Hermes Assist',
  '/hermes-assist-prd.md': 'Send-to-Mike summary',
  '/index.html': 'Remote Setup Agent Research',
}
for path, needle in checks.items():
    with urllib.request.urlopen(base + path, timeout=20) as r:
        body = r.read(120000).decode('utf-8', 'replace')
    print(path, r.status, needle in body, 'interstitial=', 'Tunnel website ahead' in body[:3000])
```

## Flapping hostname behavior

localhost.run can print several `*.lhr.life` hosts for one long-running tunnel process. Older hosts may start returning `503 Service Unavailable` while the process keeps running and later emits a fresh working host.

Operational rule:
- If the old public URL returns 503, first check whether the local server is still running.
- If the local server is healthy, do not rebuild artifacts. Parse the tunnel log for the newest emitted `*.lhr.life` host, verify all exact paths there, and update `state.json`.
- If several hosts are visible, pick one currently verified hostname as canonical and stop bouncing links unless the canonical host fails.
- Keep a `links.html` hub so Max can share one URL even when individual artifact filenames multiply.

## Final response shape

When complete, send the share hub first, then direct links. Mention whether any source transcript/input was not found so Max does not mistake a synthesized follow-up page for a verbatim meeting summary.
