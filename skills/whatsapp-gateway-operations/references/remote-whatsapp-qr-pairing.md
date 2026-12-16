# Remote WhatsApp QR Pairing via tmux

Session-derived pattern for pairing a dedicated Hermes WhatsApp agent number on a remote always-on Mac mini.

## Problem

QR pairing is interactive and time-sensitive. Running it through a nested SSH one-liner is brittle because:

- Baileys prints a terminal QR that must remain visible long enough for the user to scan.
- SSH may disconnect or the parent session may end.
- Nested `ssh 'zsh -lc "..."'` quoting fails easily once env vars, pipes, and `$HOME` are involved.

## Reliable Pattern

1. SSH to the gateway owner host with read-only checks first:

```bash
hostname
whoami
command -v hermes || true
command -v tmux || true
command -v node || true
test -d ~/.hermes/hermes-agent/scripts/whatsapp-bridge && echo BRIDGE_OK || echo BRIDGE_MISSING
test -f ~/.hermes/whatsapp/session/creds.json && echo CREDS_EXISTS || echo NO_CREDS
```

2. Start pair-only mode inside `tmux` on the remote host:

```bash
SESSION="$HOME/.hermes/whatsapp/session"
BRIDGE="$HOME/.hermes/hermes-agent/scripts/whatsapp-bridge"
LOG="$HOME/.hermes/logs/whatsapp-pair.log"
mkdir -p "$SESSION" "$HOME/.hermes/logs"
tmux kill-session -t whatsapp-pair 2>/dev/null || true
tmux new-session -d -s whatsapp-pair -x 110 -y 45 \
  "zsh -lc 'export PATH=/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin; export WHATSAPP_MODE=bot; export WHATSAPP_ALLOWED_USERS=<user-phone-e164-no-plus>; cd \"$BRIDGE\"; node bridge.js --pair-only --session \"$SESSION\" 2>&1 | tee \"$LOG\"'"
sleep 8
tmux capture-pane -t whatsapp-pair -p -S -200
```

3. If quoting fails, create a helper script instead of escalating the one-liner. A tiny Python script that calls `tmux new-session ... zsh -lc <cmd>` avoids multiple shell-escape layers.

4. Paste the captured QR to the user and say exactly how to scan:

```text
WhatsApp / WhatsApp Business → Settings → Linked Devices → Link a Device
```

5. After the user scans, verify:

```bash
test -f ~/.hermes/whatsapp/session/creds.json && echo PAIRED || echo WAITING
tail -40 ~/.hermes/logs/whatsapp-pair.log
```

6. Then enable/restart gateway:

```bash
# set WHATSAPP_ENABLED=true in ~/.hermes/.env if needed
hermes gateway restart  # or start, depending on current service state
hermes gateway status
```

## Notes

- Pairing complete is not the same as gateway ready. Credentials first, gateway restart/status second.
- Keep the QR session alive until scan completes; `tmux` lets another agent or future turn recapture it.
- If a command is denied by an approval guard, stop and ask for/accept explicit scope. Do not route around denial.
- If a QR expires, rerun the same pair-only tmux session and capture a fresh pane.
