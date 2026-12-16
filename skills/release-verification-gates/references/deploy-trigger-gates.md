# Event-triggered deploy gates: the ways they lie

For a gate that is no longer polled but is started by a deploy trigger (GitHub webhook,
Netlify/Coolify post-deploy hook, CI job). Every rule below came from a real gate that
reported green while its site was broken, or reported nothing while a deploy never ran.

## The trigger is not the deploy

- **A trigger firing proves a deploy EVENT, never a healthy site.** Re-assert the artifact on
the live host (fetch it, parse it, compare to what the checkout builds) on every triggered
run. "Nothing changed, so nothing to check" is only ever allowed after a 200.
- **Require a 200 before any skip path — and a RECORDED BASELINE.** A run that concluded "no
visible change" from a 404/5xx during its propagation wait recorded `last_ok` for a site that was
DOWN. Extract the skip predicate into a named function (`may_skip_deploy()`) so a test can pin it,
and make an unfetchable artifact a FAIL in the freshness step, not a skip. Then check what the
predicate actually compares against: the propagation wait returned `live_fingerprint: None` on
timeout, so a skip fell back to the previous run's digest — absent on a fresh state — and the site
was declared unchanged and green on EVERY subsequent run while never once being fetched. Carry the
last observed digest out of the wait loop and require an explicit `had_baseline` in the predicate:
"nothing changed" is only sayable about something you recorded.
- **Recency is the wrong default when deploys are event-driven.** `<lastmod>` is the date the
content changed; a re-deploy that changes nothing legitimately ships an unchanged date, so
"newest lastmod is today" fails every such deploy. Assert artifact parity (same URL set as the
build, not stamped older than it). Keep an explicit opt-in (`freshness_rule: today`,
`freshness_max_lag_days: N`) for sites that genuinely stamp build time — and if a numeric
bound means "0 = fail unless today", write that down, because 0/absent read identically in a
config file. Read it by KEY PRESENCE in code (`'freshness_max_lag_days' in site`): the common
`site.get(k) or default` idiom coerces a legitimate `0` back to the default and quietly turns the
strictest bound into no bound at all.
- **Compare dates at day granularity in ONE zone.** Extract the leading `YYYY-MM-DD` from a
stamp so an offset like `+02:00` cannot shift the parse; accept that a `today` bound is still
off by one for a publisher in another timezone. That off-by-one is exactly why the recency
bound must be a per-site opt-in while artifact parity is the default.
- **A configured build that produced no artifact must FAIL.** `build_cmds` set plus no
`sitemap.xml` in the checkout is an unverifiable run; passing it is the same silent hole as
skipping a 404.
- **A check that asserted NOTHING must not print the same status as one that asserted something.**
When a site has no build artifact, no trigger date and no age rule, the honest outcome is a third
status — `unverified`, carried in the headline (`OK (unverified artifact)`) — not `ok`. `ok` there is
the fake green this gate exists to kill. Keep downstream steps keyed on `fail` (known-bad) rather
than `!= ok`, or the honest label quietly stops pristine-but-unasserted sites from ever submitting,
and let a per-site rule be what promotes `unverified` to `ok`.
- **A trigger's own evidence must be PARSED and shown to exist for every event you subscribe to.**
Reading the commit id/date from the top-level payload left it empty for every `workflow_run`
delivery, so the trigger-date rung never executed for 9 of 10 sites; and the value that does arrive
carries the committer's own UTC offset, so comparing it as a raw string against a UTC-served sitemap
date false-REDs a site whose commit was stamped the next day locally. Log one real payload per event
type, normalise both sides to a UTC day, and treat absent/unparseable as absent (logged) — never as a
comparison input.

## systemd, locks, and lost work

- **`systemctl start` on an already-active unit MERGES the trigger.** The webhook returns 202
and the delivery is never gated. The receiver must detect the active unit (`systemctl is-active`)
and leave a marker file (`/run/<gate>-<site>.pending`); the wrapper re-runs once when it finds a
marker newer than the run start. Prove it: start a run, touch the marker mid-flight, grep the
journal for the re-run.
- **The trigger RECORD is a queue entry, not a slot.** One `<site>.trigger.json` per domain is
overwritten by the next delivery while a run is still in flight, so the waiting run asserts deploy
N's artifact against deploy N+1's `content_date`/commit (a false RED) and deploy N's evidence is gone
by its re-run. Append one JSON line per delivery carrying its own `received_epoch`, consume only
entries stamped at or before the run's start, and leave newer ones for the run that waited on them.
Compare marker mtimes at second granularity on both sides (`-lt` so a same-second write still counts
as live) and clear a marker older than the current run start — nothing will ever read it.
- **Lock the resource that is actually mutated — the CHECKOUT — not the domain.** Three sites
can share one working tree, so a per-domain lock lets two builds race in the same directory
while looking correct. And use a WAITING lock (`flock -w 900`): `flock -n -E 0` returns 0 when
busy, which a timer-plus-`|| true` caller reads as success, silently dropping deploys.
- **`ExecStart` must call the WRAPPER, never the `.py`.** A unit pointing straight at the script
bypasses the wrapper's lock, its mid-run re-run and its recovery notice while still looking
fine. Unit-file regressions are invisible to a test suite: assert the ExecStart line itself in
the installer (`grep -q 'ExecStart=…wrapper --site %i' /etc/systemd/system/<unit>`) and fail the
install when it drifts.
- **Propagate the WORST exit code through any retry loop, not the last one.** `exit $rc` after the
final attempt reports green when the final attempt passed and an EARLIER one failed — the deploy
whose gate failed is then never alerted. Track `[ "$rc" -gt "$worst" ] && worst=$rc` and exit
`$worst`. Check the journal's `Failed with result 'exit-code'`, not `systemctl show -p
ExecMainStatus` on a `--collect` unit — the property can read `0` after the unit is gone.
- **Cap the re-run loop AND consume the marker when it exits.** A trigger that arrives during
the LAST allowed re-run leaves a pending marker nothing will ever read: that delivery was
answered 202 and never gated, and no alert fires. Clear the marker when the loop hits its cap
and exit non-zero with an explicit message so `OnFailure=` does — a leftover marker is a silent
loss, not a harmless artifact. Do not repair this by re-`systemctl start`ing the unit from inside
the unit: that start merges into the job still running the wrapper and is lost. Defer it
(`systemd-run --on-active=5 --collect --unit=<name> systemctl start --no-block <unit>`) so the
delivery is genuinely gated, then clear the marker and exit non-zero.

## Alerting that cannot lose an alert

- **Write the dedupe marker only AFTER a channel accepted the message.** Recording it first
means the one attempt that failed suppresses every retry, forever. Store `delivered: true`
with the marker, treat a marker without it as undelivered, and exit non-zero when no channel
worked so the unit stays red.
- **Build the dedupe key with a separator that cannot occur in the fields.** Splitting the state
with a whitespace `read` shifted a headline containing spaces into the next field, so the key
differed on every run and the same red re-sent forever — a dedupe that never dedupes teaches
everyone to ignore the channel. Join with `\x1f` and split with `IFS=$'\x1f' read -r …`.
- **The WRAPPER's own failures must write the state too.** A lock timeout or a failed exec happens
before the gate writes any state, so `OnFailure=` alerts with the body of the last GREEN run and the
dedupe key suppresses every repeat — the site reads healthy in exactly the state that means "the gate
never ran". Detect it in the wrapper, write a `WRAPPER-FAILED` headline with the reason (lock timeout,
cannot exec), and exit non-zero.
- **Edge-trigger both directions.** A recovery notice (`--recovered <site>`, fired when a run
goes green while a marker exists) turns "did it come back?" into a message instead of a
`systemctl status`.
  Assert the no-op branch too: `--recovered <site>` with NO marker must print nothing-to-clear
  and exit 0, or every healthy deploy sends a GREEN message and the channel gets muted — which
  is the same as having no channel at all.
- **Prove the channel, don't assume it.** Point the alert script at a local HTTP listener to
test the logic (delivered marker, dedupe, recovery, dead-channel), then send ONE clearly
labelled test through the real channel and confirm the provider's status code. A gate whose
notification path is unverified is an unmonitored gate.
- **A burst must be bounded, and a per-RECV socket timeout is not a DEADLINE.** Cap in-flight
threads (semaphore) AND give each connection a TOTAL deadline: `settimeout(20)` re-arms on every
byte, so 32 sockets dribbling one byte every 19s hold 32 threads forever — a self-inflicted DoS that
still answers `/healthz`. Re-arm the timeout against a fixed per-connection deadline on each read
(wrap the request file object) and close the socket when it passes.

## Endpoints and the tools that read them

- **A public `/healthz` must not enumerate the estate.** `{ok, gated: N, pid}` is enough; a
domain list on an unauthenticated endpoint publishes the whole portfolio. Related routes should
404/403 without leaking whether a domain is known.
- **When you harden an endpoint, fix every consumer in the same pass.** A coverage tool that
read the gated-domain list off `/healthz` flipped all ten sites to ABSENT the moment the list
was removed. Gated-ness belongs in the config the receiver is installed from; use the endpoint's
COUNT as a cross-check that the deployed config matches the repo, and keep a "nothing verified →
not green" exit path so a broken instrument cannot print a clean summary.
- **API verification needs the right credential, and "UNVERIFIED" must say WHICH.** Netlify
hooks need a token; a self-hosted Coolify behind Cloudflare Access answers 200 with a sign-in
PAGE (not 401) and needs `CF-Access-Client-Id`/`Secret` service-token headers — an empty
extracted token plus a Cloudflare 1010 on a default UA both read as "no token" and hide the
actual blocker.
- **Harden the calls the gate itself makes.** `curl -k` on an alert POST accepts any certificate for
a request carrying a shared secret (drop it, or pin `--cacert`); a root-run script writing its
response body to a fixed path in a world-writable dir (`/tmp/.alert-resp`) can be symlinked
(`-o /dev/null`, `mktemp`, `PrivateTmp=yes`); and a token passed in argv is readable from
`/proc/<pid>/cmdline` by every local user on the host.

## Verifying the fix itself

- **Prove it on the deployed host with a synthetic site, then restore the config.** Add a temp
site whose `sitemap_url` points at a closed port, inject a trigger record, run the real
installed wrapper, and quote the exit code plus the log line (`NOT SKIPPING — the live sitemap
never answered 200`). A unit test pins the predicate; the host run proves the wiring.
- **Clean up after the probe in the same script** (`trap … EXIT` restoring `sites.json`,
`alert.conf`, deleting fake markers), and check `git status` afterwards: a probe that leaves a
test site in the production config is worse than no probe.
- **Ship the deployable tree, then re-verify on the host.** `install.sh` should checksum every
file it installs (`sha256sum` both sides), purge editor junk (`._*` AppleDouble files once
landed in `/srv` from a macOS rsync), and print the receiver's actual startup line so that
"the running process matches the repo" is a single screen of output. Checksum the UNIT files in that
same loop and assert no drop-ins (`systemctl show <unit> -p DropInPaths` empty) — a one-line unit
regression is invisible to the test suite and a drop-in overrides `ExecStart` behind the installer's
back. A remote verification block piped into `sed`/`grep` swallows its own exit status: capture the
ssh status, assert `systemctl is-active`, and fail the install when the host disagrees. Require the
secret files (`test -s`), prune tools/tests that no longer exist in the repo, and run the shipped
test suite on the host before calling the install good.

## Hardening that has to hold when the harness itself is wrong

An adversarial pass over a gate like this found defects the suite was passing over. The rules
below are each a defect class, not a one-off fix.

- **Guard production-touching tests at the RUNNER, not in the harness.** The host suite runs as
  root on the builder, so one un-stubbed binary is a production call: a test that did not stub
  `systemd-run` started a REAL unit for a fake site, the gate exited 2, `OnFailure` fired and the
  alert paged the user. Stubbing is exactly the layer that failed, so add a layer that cannot
  fail: `systemd-run --wait --pipe --collect --quiet -p DynamicUser=yes -p PrivateNetwork=yes
  -p PrivateTmp=yes -p InaccessiblePaths=/run/systemd/private -p InaccessiblePaths=/run/dbus
  -p ProtectSystem=strict -p ReadOnlyPaths=/srv/seo-gate -p NoNewPrivileges=yes
  /bin/bash /srv/seo-gate/tests/run-suite.sh` — verified inside: `systemctl start` fails with
  "Transport endpoint is not connected", DNS does not resolve, the state dir is read-only.
  **Never hide `/run/systemd` itself** — the unit dies `status=226/NAMESPACE` before exec because
  systemd needs that tree to build the namespace; hide only the manager socket.
- **A PATH stub cannot shadow an absolute path.** The wrapper calls the alert script as
  `/srv/seo-gate/bin/seo-gate-alert.sh`, so every locally-green scenario ran the REAL alerter as
  root. The harness must rewrite absolute paths (not just binary names) to stubs, and the stub
  must be reachable BOTH ways the wrapper invokes the gate: a bash stub records nothing when the
  path is `python3 "$BIN"`, which is how `wrapper_failure` deliberately invokes it.
- **A whole-second cut-off against a fractional timestamp silently drops a run's own trigger.**
  The hook stamps `received_epoch` with `time.time()` while the wrapper passed `date +%s`:
  a delivery at 100.3s faced a cut-off of 100, was excluded from its own run, and the run read
  that as "the deploy never landed" and skipped the site GREEN. Pass `date +%s.%N`; test BOTH
  sides of the boundary (`100.3` vs cut-offs `100.0` and `100.9`) with timestamps inside the
  current second, since an old epoch is dropped as stale by the max-age filter first.
- **A wrapper that exits non-zero without writing state pages the wrong thing.** Exiting 2 with
  no state file made the alert report `state-unreadable:FileNotFoundError` off a stale (often
  green) state instead of the real reason. Write the `WRAPPER-FAILED` state before exiting, but
  only for a site the config knows (an unknown name is a bad trigger, not a broken site) — and
  still for an UNREADABLE config, where the site cannot be ruled out.
- **Carry the WHY into the payload, and into the key.** `headline=WRAPPER-FAILED failed=wrapper`
  with no reason sends the user to ssh. Put the state's reason in the payload as `detail`, and in
  the dedupe key too — two different wrapper failures otherwise share headline+failed and dedupe
  into one another's silence. Keep volatile strings (an exception's text) OUT of the key or the
  site pages on every run.
- **Exit the LAST attempt's rc, not the worst.** worst-rc propagation plus a per-attempt recovery
  notice contradict each other: the green retry clears the ALERT marker as "recovered", then
  `OnFailure` pages with that same green state (`headline=OK failed=none`). A re-run only happens
  when a NEW deploy arrived, so the last attempt is the verdict on the newest deploy; log the
  earlier rc instead. Bound the re-runs (attempts=2) so `LOCK_WAIT + 2 x (wait + chain)` stays
  inside `TimeoutStartSec`, and let deferred redelivery handle a third arrival.
- **A stray site name must not be able to notify anyone.** Refuse in the alert itself when the
  site is not `deploy_gate` in `sites.json` (log, exit 0, contact no channel). An unreadable
  config must NOT block delivery — that would swallow real alerts.
- **Never prove an alert by letting it fire.** Make the conf path overridable
  (`SEO_GATE_ALERT_CONF`), point the alert at a throwaway conf whose `ALERT_WEBHOOK_URL` is a
  localhost recorder, redirect `ROOT` in copies of both scripts, and read the exact payload the
  channel would have received — that is both the proof and the message review.
- **Time-box the proof set.** Prove the mechanism once, in the shape it will actually run: the
  payload body (above), and the fake-site chain end-to-end on the real units (gate exit 2 ->
  real alert -> refusal logged, alert unit exit 0, no marker written). A hand-built "integration"
  run that re-implements the trigger path proves the proof, not the product.
