# Self-hosted host maintenance

Reclaiming capacity on a long-running self-hosted box (Coolify/Contabo-style), and
making removed services actually stay removed. Companion to the "Oversubscribed
self-host VPS" and "High load is not always containers" sections in SKILL.md.

## 1. "Running" is not "used" — find idle weight before stopping anything

`docker stats` ranks by resource use, which is exactly the wrong axis for finding
reclaimable capacity: an idle service still holds its RAM. Read the logs instead.

```bash
# per-container resource snapshot, biggest first
docker stats --no-stream --format "{{.MemUsage}}\t{{.CPUPerc}}\t{{.Name}}" | sort -hr -k1

# who is error-looping: >=20 error-ish lines in their last 60
for c in $(docker ps --format '{{.Names}}'); do
  logs=$(docker logs --tail 60 "$c" 2>&1)
  errs=$(printf '%s' "$logs" | grep -ciE 'error|fail|refus|denied|timeout|exception|unauthorized|retry')
  [ "$errs" -ge 20 ] && echo "$c: $errs"
done

# has it done any real work lately?
docker logs --since 720h <container> 2>&1 | grep -ciE 'POST|GET|request'
```

Idle signatures that justify reclaiming:

- **Every log line is the service's own health check.** Requests arriving from
  `127.0.0.1` on `/health` or `/` are the stack talking to itself, not traffic.
  A stack like this can sit "Up 16 hours" with ten containers and zero users.
- **A broken service failing on a timer.** A worker looping
  `... failed: Not logged in. Run "<cli> login" first` has not done its job since
  the credential expired. It is spending CPU to accomplish nothing, so stopping
  it loses no functionality — but say that explicitly, and record that restoring
  it requires the login step, not just a start.
- **Zero real requests over a long window** (`--since 720h` returns 0).

Verify a service you intend to keep is genuinely healthy via its own request
path, not just its container status.

## 2. Reclaiming disk, cheapest and safest first

```bash
docker system df                          # shows what is actually reclaimable
df -h /
journalctl --disk-usage
```

Order that cannot break a running deployment:

1. **Exited containers** — `docker container prune -f`.
2. **Build cache** — `docker builder prune -af`. Usually 100% reclaimable and
   pure waste on a host that no longer builds.
3. **Unused images** — `docker image prune -af`. Only removes images no container
   references, so a running app is safe. Expect this to be the single biggest
   win on a box with frequent deploys.
4. **Journal** — `journalctl --vacuum-size=200M` (a few GB is common on a
   months-long box).
5. **Oversized logs** — `find /var/log -type f -size +50M`. `/var/log/btmp` is the
   failed-login record and grows unbounded on an SSH-exposed host; truncate it
   (`truncate -s 0 /var/log/btmp /var/log/btmp.1`). Do not delete `/var/log/sysstat`
   — `sar` history is useful.

Prevent recurrence with an **age-filtered** prune, never an unfiltered one — a
filter keeps it from deleting an image an in-flight or recently-triggered deploy
still needs:

```sh
# /etc/cron.weekly/docker-prune
#!/bin/sh
docker container prune -f                      >/dev/null 2>&1
docker image prune -af --filter "until=336h"   >/dev/null 2>&1
docker builder prune -af --filter "until=336h" >/dev/null 2>&1
```

**Read `/etc/docker/daemon.json` before writing log rotation into it.** It is
frequently already configured (`log-opts.max-size` / `max-file`); rewriting it
blindly risks clobbering unrelated keys such as `default-address-pools`. Merge,
validate the JSON, then `systemctl reload docker` (applies to new containers,
leaves running ones untouched).

**Never delete volumes that hold data** as part of a capacity cleanup. List them
(`docker volume ls -f dangling=true`) and report them instead; a dangling volume
from a removed stack is still somebody's database.

## 3. Keeping a service down

`docker stop` and `docker compose stop` are not a plan — they are state, and
state can be reverted. If a stack you stopped comes back, stop re-stopping it and
remove its ability to start:

```bash
cd <stack dir>
docker compose down                                    # removes containers + net, keeps volumes
mv docker-compose.yml docker-compose.yml.DISABLED-<reason>
ls docker-compose*.yml                                 # MUST be empty afterwards
```

Two things that make the rename insufficient on their own:

- **A bare `docker compose up` uses the default `docker-compose.yml`.** Renaming
  only the file you happened to find leaves a startable path, because stack
  directories commonly ship siblings (`docker-compose.cpu.yml`,
  `docker-compose.<host>.yml`). Enumerate and disable every variant.
- **Write a `README-DISABLED.md` beside it** naming the reason and the exact
  restore steps, and state that named volumes were preserved. A future agent
  finding a renamed file with no explanation may "fix" it.

Verify the end state, don't assume it: container count in ANY state is 0, and
startable compose files in each directory is 0.

```bash
docker ps -a --format '{{.Names}}' | grep -c <stack-pattern>   # want 0
```

### Prove a stop actually happened

A stop command exiting 0 does not prove the container stopped, and a summary of a
stop is not evidence. Check container state directly against the time you thought
you stopped it:

```bash
docker inspect -f '{{.State.StartedAt}}' <container>
date -u
```

If `StartedAt` predates your stop, the stack never went down — a previous
"stopped it" report was wrong, regardless of how confidently it was written.

When a stopped stack reappears and you want the cause, rule these out in order:
systemd units (`systemctl list-units --all`, plus unit files running
`docker compose`), cron in **every** location (`/etc/cron*`, `/var/spool/cron/crontabs/*`,
and the other always-on hosts), shell history, SSH logins (`auth.log`,
`, `last`), orchestration labels (`coolify.*` on the containers), and a daemon
restart (`NRestarts` / `ExecMainStartTimestamp` from `systemctl show docker`).
If a stack reappears with no orchestrator label and a daemon that never
restarted, an interactive actor (a human or another agent with shell access) is
the remaining explanation — stop guessing and remove the ability to start instead.

## 4. SSH hardening

Check the volume first: `sudo lastb | wc -l` (failed logins) and
`sudo sshd -T | grep -iE '^(passwordauthentication|permitrootlogin|pubkeyauthentication)'`.
`permitrootlogin without-password` means root is already key-only, so remaining
exposure is other accounts.

**sshd honours the FIRST value it sees.** `/etc/ssh/sshd_config.d/*.conf` is
expanded at the `Include` line in **alphabetical** order, so a drop-in named
`99-hardening.conf` can be completely inert because `50-cloud-init.conf` ships
`PasswordAuthentication yes` and wins. This is the classic silent failure: the
file is present, the syntax is valid, and the setting still does not apply.

```bash
# 1. name it so it sorts FIRST — 00-, not 99-
# /etc/ssh/sshd_config.d/00-hardening.conf
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin prohibit-password
PubkeyAuthentication yes

# 2. stop cloud-init re-arming cloud-init's own default on boot
# /etc/cloud/cloud.cfg.d/99-disable-ssh-pwauth.cfg
ssh_pwauth: false
```

Before applying, confirm your own access is public-key only (`~/.ssh/config`
entry with `IdentityFile` + `PreferredAuthentications publickey`), or you will
lock yourself out. Then:

```bash
sshd -t                      # validate BEFORE applying; a bad config locks you out
systemctl reload ssh         # Debian/Ubuntu unit is ssh.service, NOT sshd.service;
                             # reload keeps existing sessions alive
sshd -T | grep -i passwordauthentication   # must now read 'no'
```

Verify **both directions**, because a config that reads correctly can still not
be in effect:

```bash
ssh <host> 'echo key-login-ok'                                        # must succeed
ssh -o PreferredAuthentications=password -o PubkeyAuthentication=no <host> true
# must fail with: Permission denied (publickey).
```

## 5. traefik / ACME failures on Cloudflare-proxied domains

Signature: the reverse-proxy container's log is dominated by
`Unable to obtain ACME certificate for domains ...`, retrying a set of hostnames.

Cause: the hostnames resolve to **Cloudflare**, so the HTTP-01 challenge cannot
complete from the origin — the challenge is answered by the CDN, not by traefik.
Visitors are unaffected because Cloudflare terminates TLS for them; the practical
cost is log volume and wasted retries, not an outage.

Confirm before acting:

```bash
docker logs --tail 2000 <proxy> 2>&1 | grep -oE 'Unable to obtain ACME certificate for domains "[^"]+"'
docker logs --since 10m <proxy> 2>&1 | grep -c 'Unable to obtain ACME'
getent hosts <failing-domain>     # Cloudflare IP ranges = CDN-proxied
```

Do **not** "fix" this by touching DNS, proxying, or certificates for live apps
without explicit sign-off — guessing wrong takes a live site offline. Split the
list by whether the owning platform reports the app as running or exited; a dead
app's domain can be cleared safely, live ones need a deliberate decision
(DNS-01 token for the proxy, or grey-cloud the hostnames). State the split and
the risk rather than making the call unilaterally.
