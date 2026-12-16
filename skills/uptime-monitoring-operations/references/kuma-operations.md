# Uptime Kuma operations

Self-hosted monitor, runs as a container (commonly `uptime-kuma`) with its SQLite DB at
`/app/data/kuma.db` on a named volume. Verify the real mount before touching anything:
`docker inspect <container> --format '{{range .Mounts}}{{.Type}} {{.Name}} -> {{.Destination}}{{println}}{{end}}'`.

## The push-monitor race: the single biggest source of false alert email

**Symptom.** A stream of alert emails, roughly one per check cycle, about a service that is
perfectly healthy — with a recovery email right after each one, so it reads as flapping.

**Cause.** A push monitor's `interval` is the maximum gap allowed between heartbeats. If the
cron reporter pushes on `*/5` (every 300s) and the monitor's `interval` is also 300s, the
"No heartbeat in the time window" evaluation and the arriving push race, and any jitter at all
makes Kuma declare DOWN milliseconds before the real push lands. The tell is unmistakable once
you look at the raw heartbeats: a DOWN and an UP **in the same second**, same monitor,
DOWN first:

```
18  2026-09-11 22:00:12.657  0  No heartbeat in the time window
18  2026-09-11 22:00:12.778  1  root 52% (warn 85%)
```

The metric itself is healthy. Nothing is wrong except the configuration. With `maxretries=0`
there is no de-bounce at all, so every race sends an immediate DOWN email and then a recovery
email — the worst possible alert path, because it trains the user to filter the channel.

**Fix.** Give the window room and add retries: `interval` to ~3x the reporter cadence
(`*/5` reporter -> `interval=900`), plus `retry_interval=60, maxretries=2`. For HTTP monitors,
`retry_interval x maxretries` IS the sustained-failure window before anything is sent — pick it
deliberately (e.g. 120s x 5 = ~10 min) so a fix-on-call has time to work first.

**Prove it afterwards, and check your own SQL.** Compare the last false DOWN against the
container's restart time (`docker inspect <kuma> --format '{{.State.StartedAt}}'`), and always
include a row count for the window as a sanity check — a query that matches nothing returns a
cheerful `0` that looks like success. Note SQLite stores these timestamps with a **space**
separator (`2026-09-11 22:00:12.657`), so a `'...T22:00'` literal compares as less-than and
silently matches no rows; use the space form.

```bash
docker exec <kuma> sqlite3 -header -column /app/data/kuma.db \
  "select monitor_id, max(time) from heartbeat where status=0 group by monitor_id;"
```

## Editing monitors (the supported, low-drama path)

Monitors can be changed without hand-writing SQL by using the Kuma UI, but for scripted/agent
work the DB edit is fine **if Kuma is stopped first** — it holds monitors in memory and overwrites
DB edits made while running. Stop, edit, start, and make the start unconditional so a failed edit
cannot leave monitoring down. See the quoting-trap section below.

## Reading and editing state

The DB is plain SQLite. Read monitors and their targets:

```bash
docker exec uptime-kuma sqlite3 /app/data/kuma.db \
  "select id, name, url from monitor"
```

Notification wiring lives in two tables: `notification` (the channel config) and
`monitor_notification` (the join that actually attaches a channel to a monitor). Always check
the join: a channel that exists but is attached to nothing changes no behaviour.

```bash
docker exec uptime-kuma sqlite3 /app/data/kuma.db \
  "select mn.monitor_id, m.name, n.name from monitor_notification mn
     join monitor m on m.id = mn.monitor_id
     join notification n on n.id = mn.notification_id"
```

Heartbeats: the `heartbeat` table keyed by `monitor_id`, where `status` `1` = up, `0` = down,
`2` = pending.

## The quoting trap when editing through `ssh` + `docker exec`

Nesting `ssh '...'` -> `docker exec ... sh -c "..."` -> `sqlite3 "..."` mangles quotes and
produces confusing `Parse error in Nth command line argument` / `unrecognized token` output.
Do not keep re-escaping. Feed the SQL on **stdin** through a heredoc, which sidesteps quoting
entirely:

```bash
ssh <host> 'bash -s' <<'EOS'
K=uptime-kuma; VOL=<kuma-volume>
sudo docker stop $K >/dev/null 2>&1
sudo docker run --rm -i -v $VOL:/d alpine sh -c \
  'apk add --no-cache sqlite >/dev/null 2>&1; sqlite3 /d/kuma.db' <<'SQL'
update monitor set url='https://correct.example.com/health' where id=14;
SQL
sudo docker run --rm -v $VOL:/d alpine sh -c \
  "apk add --no-cache sqlite >/dev/null 2>&1; sqlite3 /d/kuma.db 'select id,name,url from monitor where id=14;'"
sudo docker start $K >/dev/null 2>&1 && echo restarted
EOS
```

Notes that matter:

- **Stop before editing, start after.** Kuma keeps monitors in memory and will overwrite a DB
  edit made while it runs. Make the restart unconditional (no `set -e` ahead of it) so a failed
  edit cannot leave monitoring stopped.
- Mounting the volume into a throwaway `alpine` container that has `sqlite` is the least
  invasive way in when the app container is stopped.
- Inside sqlite, `datetime()` modifiers must be single-quoted (`'unixepoch'`). Prefer plain
  `select status, substr(msg,1,46) from heartbeat ... order by time desc limit 4` instead of
  fighting nested quotes for a formatted timestamp.

## Email alerts through Resend

Resend's SMTP relay avoids adding a second provider when the project already sends through
Resend:

- host `smtp.resend.com`, port `465`, SSL
- username `resend`
- password = the Resend API key
- from an address on a domain already **verified** in Resend

Store the key in whatever secrets store the box already uses and read it at runtime; never
inline it. Prove delivery against Resend's own API (`GET /emails`, or the send response id)
rather than assuming the channel works.

## Host metrics (disk / swap / memory)

Kuma cannot poll these, because there is no URL. Use **push monitors**: create a monitor of
type `push` to get a token, then have a cron script on the host report the metric to that
monitor's push URL. Put the raw value in the message so a DOWN alert is self-explanatory
(e.g. `root 64% (warn 85%)`), set the monitor's acceptable range so it flips DOWN when the
threshold is crossed, and keep the reporter in a cron entry that survives reboot.

**Choose a threshold that indicates harm, not one that is merely readable.** Disk and memory
percentages are honest signals. **Swap fill is not:** a swapfile at 99-100% with RAM free is normal,
because Linux keeps cold pages swapped out and only faults them back on access. A fill-based swap
monitor is therefore permanently red — the worst kind of alert, since it trains the user to ignore
the channel. Report swap *activity* (pages actually moving to and from disk) by sampling
`/proc/vmstat` twice in the reporter:

```sh
sio() { awk '/^pswpin/ {i=$2} /^pswpout/ {o=$2} END {print i+0, o+0}' /proc/vmstat; }
set -- $(sio); in1=$1; out1=$2
sleep 10
set -- $(sio); in2=$1; out2=$2
swapio=$(( (in2 - in1) + (out2 - out1) ))          # pages moved in the window
[ "$swapio" -lt 200 ] && s=up || s=down
push <token> "$s" "swap ${swapio} pages/10s moving, ${swap}% used (warn 200)"
```

Keep the fill percentage in the message for context, but threshold on `swapio`. Rename the monitor
to what it now measures (e.g. `Host swap activity`) — a monitor whose name implies fill while it
thresholds activity misleads the next reader.

**Encode the push payload properly — do not hand-roll it.** A percentage reading is the classic
breaker: `swap 98% (warn 80%)` through a `sed 's/ /%20/g'` "escaper" becomes the malformed
`swap%2098%%20(warn%2080%)`, because that substitution encodes spaces and nothing else. The
request can still return 200 while Kuma records nonsense, and the monitor then reads
`No heartbeat in the time window` instead of the real value. Let curl build the query:

```sh
base=http://127.0.0.1:3001/api/push
curl -fsS --max-time 10 -G "$base/$token" \
  --data-urlencode "status=$status" --data-urlencode "msg=$msg" >/dev/null
```

- **Never let one push abort the rest.** With `set -u` and no `set -e`, call `push` per metric and
  log failures to stderr (`echo "push failed token=$token status=$status" >&2`) instead of exiting;
  a chain that dies on the first curl leaves the other monitors silently stale.
- **Verify by running the reporter directly** and then reading back the last heartbeat per monitor —
  `select m.id, m.name, h.status, substr(h.msg,1,34) from monitor m left join heartbeat h on
  h.id = (select max(id) from heartbeat where monitor_id = m.id) where m.id in (...) order by m.id;`
  A correct run shows each monitor carrying its real reading, not a stale or garbled one.

## Reducing Kuma's own CPU

Poll interval is the lever. A large set of HTTP monitors on a 60-second interval can burn a
meaningful fraction of a CPU; moving the low-value ones to 300 seconds cuts that by an order of
magnitude. Check this before blaming the monitored services for host load.
