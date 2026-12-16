# Host hardening and reclaim (self-hosted Linux)

Routine maintenance for a long-lived shared host: getting disk back, closing internet-facing
exposure, and deciding what is safe to disable. None of it needs a reboot, and all of it is worth
measuring before and after.

## Reclaim disk

Disk on a shared host creeps back, so a one-off clean is a half-fix: reclaim, then schedule.

```bash
df -h /                        # baseline
docker system df               # what is reclaimable, and of which type
docker container prune -f      # exited containers
docker builder prune -af       # build cache
docker image prune -af         # unused images; running containers keep theirs
journalctl --disk-usage
journalctl --vacuum-size=200M
```

- **Build cache is the silent one.** `docker system df` reports it separately from images, it is pure
  garbage, and it is routinely several GB. A host can look merely "busy" at ~60% used while tens of GB
  sit reclaimable.
- **`docker image prune -af` only removes images no container uses** — safe to run, and a running
  container keeps its image, so it cannot break what is currently serving.
- **Never schedule an unfiltered image prune.** A recurring job must be age-filtered so it cannot
  delete an image a rollout still needs:

```sh
# /etc/cron.weekly/docker-prune
#!/bin/sh
docker container prune -f                    >/dev/null 2>&1
docker image prune -af --filter "until=336h" >/dev/null 2>&1
docker builder prune -af --filter "until=336h" >/dev/null 2>&1
```

- **Container logs are part of the disk problem.** Bound `json-file` growth with daemon `log-opts`
  (`max-size`, `max-file`). They apply to *new* containers after `systemctl reload docker`, which does
  not disturb running ones. Rewriting `daemon.json` must preserve existing keys (e.g.
  `default-address-pools`), and validate the JSON before reloading — a malformed daemon config is a
  next-restart outage.
- **`/var/log/btmp` is failed logins, and it grows without bound on a public box.** It can reach
  hundreds of MB. Truncating it is safe; hardening SSH (below) is what stops it growing back.

## Harden SSH

**The trap: sshd honours the FIRST value it sees for each keyword.** The
`Include /etc/ssh/sshd_config.d/*.conf` line sits early in the main file and the glob expands
alphabetically. A stock cloud image ships `50-cloud-init.conf` containing
`PasswordAuthentication yes`, so it beats `60-cloudimg-settings.conf` and every `99-*.conf`. Writing
`99-hardening.conf` with `PasswordAuthentication no` therefore looks applied, raises no error, and
does nothing.

```bash
# 1. Name it so it sorts FIRST
sudo tee /etc/ssh/sshd_config.d/00-hardening.conf >/dev/null <<'CONF'
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin prohibit-password
PubkeyAuthentication yes
CONF
sudo chmod 600 /etc/ssh/sshd_config.d/00-hardening.conf

# 2. Stop cloud-init re-enabling password auth on boot
sudo tee /etc/cloud/cloud.cfg.d/99-disable-ssh-pwauth.cfg >/dev/null <<'CFG'
ssh_pwauth: false
CFG

# 3. Validate BEFORE applying — a bad config locks you out
sudo sshd -t

# 4. Read the EFFECTIVE config — this, not the file you wrote, is the proof
sudo sshd -T | grep -iE '^(passwordauthentication|permitrootlogin|pubkeyauthentication)'

# 5. Reload, do not restart. The Debian/Ubuntu unit is ssh.service (sshd.service does not exist)
sudo systemctl reload ssh
```

Then prove BOTH directions over a fresh connection:

```bash
ssh <host> 'echo key login ok'                                    # must succeed
ssh -o PreferredAuthentications=password -o PubkeyAuthentication=no <host> 'echo nope'
#   -> Permission denied (publickey)   is the success case
```

- **Check how YOU reach the box before disabling password auth** — `~/.ssh/config` `IdentityFile` plus
  `PreferredAuthentications publickey`. A box you only reach by password is a box you are about to lock
  yourself out of.
- **`reload sshd || reload ssh` is not a working fallback.** The pipeline's exit status is the last
  command's, so the fallback never runs and reports no error. Name the right unit explicitly.
- **Reload, never restart**, when you are connected over the very SSH you are changing: a reload keeps
  existing sessions alive.
- Root already being key-only (`PermitRootLogin prohibit-password`) does **not** mean the box is safe —
  `PasswordAuthentication yes` still applies to every other account.

## Judging whether a service is actually used

Before disabling anything, judge usage by log **content**, not by activity volume.

- **A grep for `request|GET|POST` counts the service's own probes.** One stack showed ~120 "recent
  requests" per hour that were all `127.0.0.1 ... GET /health` self-checks — completely idle. Read the
  source address and path before concluding anything is being served.
- **The same error repeated is a failing service, not a busy one.** A log full of
  `sync failed: ... Not logged in` is a retry loop burning CPU to accomplish nothing. Check the
  timestamp span to confirm it is a loop rather than one old failure.
- **A service can come back after you stop it.** Verify it *stayed* down before reporting the win —
  re-read the running-container count a few minutes later. See the disable-a-service notes in
  SKILL.md pitfall 28.
