# Neighbor-host wake, reachability, and Hermes-loop triage (Tailscale + LAN)

Field-tested patterns for waking a neighbor Mac (Nina's MacBook Pro 2015, and similar) and triaging a Hermes installation that may be in a runaway state, reached via the Tailscale-routed Hermes fleet.

## When this applies

- A neighbor machine is documented in `brain/shared/machines/` with LAN IP (e.g. `192.168.1.x`) and SSH credentials, but it is unresponsive.
- The orchestrator is on a different subnet than the neighbor; the **mini/max-mini** host is the bridge between subnets.
- Tailscale is in play but the user's Mac may not have MagicDNS or mDNS working for the bridge's `.local` name.
- The neighbor host is suspected of being CPU-saturated by Hermes, Codex, or Claude CLI loops.

## Hostname and SSH: pick the right name first

The MacBook Pro orchestrator (`max-macpro`) typically has LAN on `192.168.2.x`. The neighbor LAN (e.g. Nina's network) is on `192.168.1.x`. They are bridged by `max-mini` (also called `maxiclaw`).

- `~/.ssh/config` on the orchestrator usually has an alias like:
  ```
  Host max-mini mini maxiclaw
      HostName maxiclaw.local
      HostKeyAlias maxss-mac-mini
  ```
  That alias relies on **mDNS / `.local` resolution from the calling machine**. From a Tailscale-routed Mac, `maxiclaw.local` may not resolve even though SSH over the Tailscale IP works.
- **Pitfall:** don't burn a turn trying `ssh maxsmacmini@maxiclaw.local` from the orchestrator. Probe both forms and fall back to the tailnet IP early.
- The bridge host's Tailscale IP is the durable answer. Known values live in memory and in `brain/shared/ops/agent-fleet-ops.md`; the WebUI hint is usually the same IP (e.g. `100.121.158.120` for max-mini).
- Pattern that works first try:
  ```bash
  ssh -o ConnectTimeout=5 -o BatchMode=yes maxsmacmini@<tailscale-ip> 'uname -a'
  ```
  If the bridge LAN is reachable from the bridge, the LAN neighbors are too — just run commands on the bridge.

## Wake-on-LAN from the bridge, not the orchestrator

**Pitfall:** sending a WoL magic packet from a different subnet than the sleeping host is a no-op. ARP from the orchestrator won't even contain the target MAC. The right sender is the bridge host that is on the same LAN as the target.

- Pull the target MAC from the **bridge's** ARP table:
  ```bash
  ssh maxsmacmini@<tailscale-ip> 'arp -a | grep <target-ip>'
  ```
  Entries can stay warm; a recent hit is enough.
- `wakeonlan` / `etherwake` are often not installed on the bridge. `brew` itself may be missing on a stripped image. Use a Python one-liner instead — it always works on macOS with the system `/usr/bin/python3`:
  ```bash
  /usr/bin/python3 - <<'PY'
  import socket
  mac = "ac:bc:32:ab:c8:49"  # the target MAC
  b = bytes.fromhex(mac.replace(":", ""))
  pkt = b"\xff" * 6 + b * 16
  s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
  s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
  # Send to the LAN broadcast first, then the global broadcast as a fallback.
  s.sendto(pkt, ("192.168.1.255", 9))
  s.sendto(pkt, ("255.255.255.255", 9))
  s.close()
  print("wol sent", mac)
  PY
  ```
- Send to the **subnet-directed broadcast** the ARP table is in (e.g. `192.168.1.255`), not just the global one. Some switches drop the global broadcast on segmented LANs.
- Verify by polling ping from the bridge: reply within ~10s means the box woke, ~30s means it was in deep sleep with a long POST. Wide RTT variance during wake is normal; once steady, SSH will follow.

## First-reply capture for flaky hosts

If a host has been unreachable, then answers SSH once, then drops again, **assume it is about to die**. Pattern:

- Don't start with `uptime` and `uname -a` for a "what's wrong" question. Run the diagnostic capture **first**:
  ```bash
  ssh nina@<lan-ip> 'ps -axo pid,pcpu,pmem,etime,command 2>/dev/null \
    | sort -k2 -nr | head -40' > /tmp/<host>-ps-$(date +%s).txt
  ssh nina@<lan-ip> 'top -l 1 -n 0 -i 0'  >> /tmp/<host>-top-$(date +%s).txt
  ```
- Then poll load average and uptime in a follow-up.
- Load average > ~10x core count on macOS is a Hermes / Codex / Claude CLI loop. The first one to check is whatever was installed most recently.
- Even if the SSH session dies mid-output, the file is already on the bridge (or the orchestrator via `>`) — not lost.

## Triage of local Hermes loops on the orchestrator

Memory says: "Do not stop or restart Hermes unless Max explicitly asks." So the only kills that are safe are ones Max names, or ones that are clearly *not* the gateway/watchdog.

Identify the keepers:
- `ai.hermes.gateway` (`hermes_cli.main gateway run`) — primary lane, never kill unprompted.
- `com.hermes.service-watchdog` — long-lived by design, low CPU, do not kill.
- `com.hermes.bee-hear-watch` / `com.hermes.bee-wake-router` — long-lived watchers, expected uptimes of days, do not kill unless Max says so.

The killable candidates are the bare `hermes` CLI processes (Python at `~/.local/bin/hermes`) that are stacked outside the gateway. They are usually:
- Old interactive sessions Max forgot to exit.
- Cron-driven workers that failed to terminate.
- Stuck chat replays.

Process listing pattern:
```bash
ps -axo pid,etime,pcpu,pmem,command \
  | grep -E "hermes" | grep -v grep
```
Sort by `etime` to see the oldest. Report the list back to Max with PIDs, etime, and CPU% and ask which to kill. Do not auto-kill.

## Telegram status post protocol

Memory and AGENTS.md both flag Telegram as an external, user-visible surface requiring `scripts/agent-post` + approval. The "post a status to channel X" request must be split into:

1. **Draft the message** locally; show Max the exact text and target.
2. **Get explicit approval** ("post it" / "yes, send").
3. **Post via the broker** — not via direct curl / Bot API calls.

For fleet status (a host unreachable, a wake event, a loop kill), a short note with status emoji is the right shape: `⏳`, `✅`, `⚠️`. Long status dumps do not belong in Telegram; route the detail to Matrix `#Monitoring` room or a log file.

## Reference: known neighbor machines

- **Nina's MacBook Pro** (`nina@192.168.1.236`, MAC `ac:bc:32:ab:c8:49`, hostname `Eninas-MacBook-Pro.local`):
  - Brain: `brain/shared/machines/nina-macbook-pro.md`
  - macOS 12.7.6 Monterey, Intel x86_64.
  - SSH password in Doppler `api_keys/dev_personal` key `NINA_ARBER_NEIGHBOR_SSH_PASSWORD`.
  - Hermes installed but gateway stopped; no messaging platform configured.
  - Documented health checks:
    - `ssh nina@192.168.1.236 'git --version'`
    - `ssh nina@192.168.1.236 'codex --version'`
    - `ssh nina@192.168.1.236 'claude --version'`
    - `ssh nina@192.168.1.236 'hermes fallback list'`
    - `ssh nina@192.168.1.236 'browse.sh get https://example.com'`
  - Mac Pro access from workers is broker-gated; see `docs/personal-vaultwarden.md` and `scripts/mac-pro-access-lease`. A timed lease is required before any persistent worker SSH. Wake + diagnostic probe from the bridge does not need a lease.

## Pitfalls (additive)

1. Don't reach for `wakeonlan` from `/usr/bin` if brew isn't on the bridge — go straight to the Python UDP broadcast; it works everywhere with the system interpreter.
2. Don't trust an ARP hit alone as proof the host is up. Probe with `ping -c 1 -W 1500` after WoL, then SSH, with a polling loop. A 30s window is reasonable for deep-sleep wake.
3. Don't run a 5-minute CPU sample on a saturated host. Capture `ps` + `top` snapshot on the first SSH reply; the second reply may not come.
4. Don't kill a `hermes` PID without a list-back and Max's go-ahead. Memory's "do not stop or restart Hermes" rule applies even to non-gateway children.
