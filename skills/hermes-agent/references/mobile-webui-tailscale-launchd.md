# Mobile Hermes WebUI over Tailscale + launchd

Use when Max asks to connect Hermes from iPhone/mobile via Hermes WebUI, especially on the Mac mini (`maxiclaw`) or another always-on host.

## Field-tested pattern

1. Prefer an always-on worker host over the laptop for phone access.
   - For Max's fleet, `maxiclaw` is reachable as `maxsmacmini@maxiclaw.local`.
   - To get the current Tailscale IP, use `tailscale ip -4` if available, or check with `ifconfig | grep -E 'inet.*100\\.' | head -1` as fallback.
   - Do not rely on memorized IPs; always check the current value before connecting.
2. Install/update WebUI under the user's Hermes home:
   ```bash
   install_dir="$HOME/.hermes/hermes-webui"
   if [ -d "$install_dir/.git" ]; then
     git -C "$install_dir" fetch --depth 1 origin master
     git -C "$install_dir" checkout master
     git -C "$install_dir" reset --hard origin/master
   else
     git clone --depth 1 https://github.com/nesquena/hermes-webui.git "$install_dir"
   fi
   ```
3. Generate/store a password outside chat-visible config output:
   ```bash
   pass_file="$HOME/.hermes/webui-password.txt"
   [ -s "$pass_file" ] || (umask 077; "$HOME/.hermes/hermes-agent/venv/bin/python" -c 'import secrets; print(secrets.token_urlsafe(24))' > "$pass_file")
   chmod 600 "$pass_file"
   ```
4. Bind to the Tailscale IP, not `0.0.0.0`, and enable password auth:
   ```env
   HERMES_HOME=/Users/<user>/.hermes
   HERMES_WEBUI_AGENT_DIR=/Users/<user>/.hermes/hermes-agent
   HERMES_WEBUI_PYTHON=/Users/<user>/.hermes/hermes-agent/venv/bin/python
   HERMES_WEBUI_HOST=<tailscale-ip>
   HERMES_WEBUI_PORT=8787
   HERMES_WEBUI_STATE_DIR=/Users/<user>/.hermes/webui
   HERMES_WEBUI_DEFAULT_WORKSPACE=/Users/<user>
   HERMES_WEBUI_PASSWORD=<password>
   ```
   Save this as `.env` in the WebUI repo with mode `0600`.
5. For durability on macOS, install a user LaunchAgent using `start.sh --foreground` and `HERMES_WEBUI_FOREGROUND=1`.
   - Label used in Max's fleet: `com.max.hermes-webui`.
   - Working directory: `~/.hermes/hermes-webui`.
   - Stdout/stderr: `~/.hermes/webui/launchd-stdout.log` and `launchd-stderr.log`.
6. Verify from both the host and controller machine:
   ```bash
   curl -sS --max-time 10 "http://<tailscale-ip>:8787/health?deep=1"
   curl -sS -L --max-time 10 "http://<tailscale-ip>:8787/" | head
   ```
   Browser-login once to prove the password works and the chat UI appears.

## iPhone handoff

Tell Max to connect the iPhone/WebUI/mobile app with:

- Server URL: `http://<tailscale-ip>:8787`
- Password: value from `~/.hermes/webui-password.txt`

Make sure the phone's Tailscale app is connected first. If the mobile UI shows examples like `https:////hermes.yourdomain.com`, correct the URL to the exact `http://<tailscale-ip>:8787` form (note: single slash after `https:` or use `http://`).

## Pitfalls

- Non-login SSH shells may not have `tailscale` on `PATH`; set `PATH=/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH` or use `command -v tailscale` after exporting PATH.
- Do not expose WebUI beyond localhost/private Tailscale without password auth and explicit approval.
- `ctl.sh start` is fine interactively, but supervised launchd jobs must run `start.sh --foreground`; otherwise supervisors can see the bootstrap exit and respawn into port conflicts.
- A HEAD request to `/` may return `501 Unsupported method`; verify with `GET /health` and `GET /` instead.
- Do not print full `.env` files or secrets in public reports. Passwords may be delivered directly to Max only when needed for connection, preferably as a spoiler in Telegram.
