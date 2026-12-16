# Home Assistant on maxiclaw — local REST auth + user invites

Home Assistant runs on the mini (maxiclaw) as an always-on local service:
- Process: `~/.homeassistant-core/venv/bin/hass --config /Users/maxsmacmini/.homeassistant` (venv python3.14), listens on `*:8123`.
- LAN: `http://192.168.1.206:8123` · Tailscale: `http://100.121.158.120:8123` (invitees on the tailnet, e.g. `leramuradyan@` MacBook Air, can reach it remotely).
- Users live in `~/.homeassistant/.storage/auth` (users: `max` = owner, `mindfold` = Lera admin; credentials map usernames to users). A `Lera` admin already exists with login `mindfold`.

## Getting a Bearer token without a stored token (REST login flow)

The HA auth API is version-sensitive; these exact shapes worked on 2026-08:

1. Start the login flow. **Handler is a 2-element list and the provider is `homeassistant`, NOT `local`**:
   ```python
   POST /auth/login_flow
   {"client_id": "http://127.0.0.1:8123/", "handler": ["homeassistant", None], "redirect_uri": "http://127.0.0.1:8123/"}
   ```
   Pitfalls: `["local", null]` → 500 `Unknown auth provider ('local', None)`; `"local"` alone → 400 `length of value must be at least 2`; dict handler → 400 `expected a list`. The source of truth is `homeassistant/components/auth/login_flow.py` (`vol.Required("handler"): vol.All([vol.Any(str, None)], vol.Length(2, 2), ...)`).
2. Submit credentials — **repeat `client_id` in the step body** or you get `required key not provided @ data['client_id']`:
   ```python
   POST /auth/login_flow/{flow_id}
   {"client_id": "...", "username": "...", "password": "..."}
   # 200 -> {"result": "<code>"} (result_type create_entry)
   ```
3. Exchange the code for a token — **form-encoded, NOT JSON**:
   ```python
   POST /auth/token   (Content-Type: application/x-www-form-urlencoded)
   grant_type=authorization_code&code=<code>&client_id=http://127.0.0.1:8123/&redirect_uri=http://127.0.0.1:8123/
   # 200 -> {"access_token": "...", "refresh_token": "..."}
   ```
   Then use `Authorization: Bearer <token>` on `/api/*`.

## Sending an invite / sharing access

HA's UI invites users by email, but the fast programmatic path on this setup:
1. Verify (or create) the target account — check `.storage/auth` `users`/`credentials`; verify the login actually works with the flow above before claiming it's valid.
2. Email the recipient the login URL + username/password via `gws` (see google-workspace skill; binary at `~/.local/bin/gws` on maxiclaw): `gws gmail +send --to <addr> --subject "..." --body "$(cat /tmp/body.txt)"`.
3. Verify the send by readback, not just the send result: `gws gmail users messages list --params '{"userId":"me","q":"in:sent to:<addr> newer_than:1d"}'` then `messages get --format metadata` and confirm To/Subject/snippet.

Security note: credentials sent in plaintext email are the requester's call; say so once, then do it.
