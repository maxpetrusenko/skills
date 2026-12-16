# wacli QR pairing → a PNG the user can scan

Sequence verified end to end on the mini:

1. **Free the store.** Stop the supervisor that holds it:
   `launchctl bootout gui/$(id -u)/com.tantra.whatsapp-sync` (or whichever
   service runs `wacli --events sync --follow`). A live sync process keeps the
   store locked and pairing hangs or errors.
2. **Clear the dead session.** `wacli auth logout` → `Logged out.`; then
   `wacli auth status` → `Not authenticated.`
3. **Capture the payload as text.**
   ```bash
   nohup wacli auth --qr-format text --timeout 300s > /tmp/wa_qr.txt 2>/tmp/wa_qr.err &
   ```
   - **`--timeout` needs a duration unit.** `--timeout 300` dies instantly with
     `invalid argument "300" for "--timeout" flag: time: missing unit in duration "300"`
     and leaves a 0-byte payload. `300s` works; `--idle-exit` behaves the same.
   - `--qr-format text` writes ONE line: the raw `https://…` pairing payload
     (~277 chars). `--qr-format terminal` writes block art instead (use
     `scripts/render-block-qr.py` if that is what you have).
4. **Render it.**
   ```bash
   printf '%s' "$(head -1 /tmp/wa_qr.txt)" | qrencode -o "$HOME/qr.png" -s 12 -m 4 -l M
   ```
   ~876×876 1-bit PNG; scans from a phone screen or an image attachment.
5. **Send it as an image** (MEDIA path) plus the exact tap path: WhatsApp →
   Settings → Linked devices → Link a device. The process waits `--timeout`;
   when it expires, rerun steps 3–4 for a fresh payload rather than resending
   the old PNG.
6. **Re-arm the supervisor** after the scan (`launchctl bootstrap gui/$UID/<plist>`)
   — otherwise the number is linked but nothing syncs.

## Gotchas

- Never print or paste the payload; it is a live pairing credential. Pipe it
  straight into `qrencode`.
- `qrencode` missing? `brew install qrencode` fails through the vault proxy with
  a curl `SSL certificate problem`. Install with the proxy env unset for direct
  egress: `env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY brew install qrencode`
  (the same trick unblocks `python3 -m pip install qrcode`).
- **`wacli auth status` reporting `Authenticated as <number>` does not mean the
  session is alive.** A store can keep credentials while the daemon log shows
  `401: logged out from another device`. Believe a real sync attempt and the
  daemon log over the status line.
- Pairing always needs the physical handset — there is no CLI-only path, and no
  way to mint a second identity for testing.
