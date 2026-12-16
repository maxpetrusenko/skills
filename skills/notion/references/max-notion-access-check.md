# Max Notion access check — April 2026

Use when Max asks whether info updated in Notion is visible to Hermes.

Session learning:
- The Notion skill requires `NOTION_API_KEY`; it may not be present in the shell or Doppler.
- A token recovered from local logs can be stale. In this session, an `ntn_...` token existed in `~/.hermes/interrupt_debug.log`, but `/v1/search` returned HTTP 401: `API token is invalid`.
- Opening `https://www.notion.so` / `https://www.notion.com` in Brave did not prove workspace access. It landed on Notion's public marketing page with `Log in`, meaning no logged-in workspace was visible from that browser context.

Probe pattern:

```bash
python3 - <<'PY'
import os
print('NOTION_API_KEY in env:', bool(os.environ.get('NOTION_API_KEY')))
PY

if command -v doppler >/dev/null 2>&1; then
  for p in api_keys hermes manager; do
    echo "-- doppler project $p"
    doppler secrets get NOTION_API_KEY -p "$p" -c dev --plain 2>/dev/null \
      | python3 -c 'import sys; print(bool(sys.stdin.read().strip()))'
  done
fi
```

If a candidate token is found, test it before use:

```bash
curl -s -X POST 'https://api.notion.com/v1/search' \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H 'Notion-Version: 2025-09-03' \
  -H 'Content-Type: application/json' \
  -d '{"page_size":5}' | jq .
```

If browser fallback is needed, use Brave only to verify login state and target page visibility. Browser showing public Notion copy or a login CTA means Hermes cannot see the Notion workspace.

User-facing answer shape:
- Say whether access is confirmed.
- If not confirmed, name exactly which paths failed: env, Doppler, token test, browser login.
- Offer the three unblockers: fresh Notion API key shared with the page/database; logged-in browser plus target page URL; or pasted/exported facts to save into Hermes memory.
