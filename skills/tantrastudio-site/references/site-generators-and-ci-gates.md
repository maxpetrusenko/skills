# Site generators and the CI gates that deploy them

Two rules that cost real time on this repo, both generalizable to any generator-driven site.

## A generator is a second copy of the site, and it drifts

Templates duplicate markup that also lives in shipped pages (nav, footer, copy blocks, cache-bust
query strings). Drift is normal, and a generator run is a **write over live content**. So:

1. `--check --diff` before `--write`, always. Read the diff as "what am I about to revert".
2. A generator that hardcodes a cache-busting token undoes the asset-version bump: the version gate
   rewrites pages but not templates, so the next run reverts `?v=<new>` to the old token and
   returning visitors keep the previous file. Generators must read the version from the asset lock,
   and the same transformation must apply in the `--check` path as in the write path — otherwise the
   two disagree and the proof test fails for the wrong reason.
3. If the diff **removes live content** (nav links, a policy section, a footer column another lane
   shipped), teach the template what shipped. Never accept the deletion, and never fix only the
   pages, because the next run takes it back out.
4. Anything that must hold on every generated page — analytics SDK initialisation, the tracking
   snippet, canonical host — belongs in the template. Hand-pasting it into pages guarantees the next
   regeneration drops it, and a page that loads the event helper without the SDK loses every event
   silently (no error, no request, nothing in the store).
5. The generator's own idempotency/proof test is the tripwire for all of the above.

## A red gate stops every deploy downstream of it

When the default branch stops deploying, "the queue is stuck" is almost always wrong: one
pre-existing failing gate means every later run dies before the deploy step, however healthy the
runners are.

1. Read the newest run's **per-job conclusions**, find the first failing step, then read that
   gate's own output — it usually names the exact drift.
2. Read the workflow file from `origin/main`, never from the working tree. A stale checkout shows a
   different runner label, gate list and concurrency setting, and diagnosing from it produces
   confident nonsense (e.g. a "hosted minutes exhausted" theory against jobs that actually run on a
   self-hosted runner).
3. Separate pre-existing failures from ones your branch introduced by running the same gate on a
   pristine detached worktree at the remote ref. "Already red before me" is a finding; "my branch
   broke it" is a different one.
4. Fix the drift even when another lane owns it — a red gate blocks your deploy too. If the fix
   belongs to them, name the file both lanes collide on rather than silently editing it.

## Merging

Do not merge while checks are pending, do not admin-merge around them, and do not hand-deploy to
"unblock" while the queue drains. The gate catches defects that are invisible locally — a missing
cache-bust bump, a stale generator, an unwired page. If a gate genuinely cannot run, run the same
commands locally and say plainly in the handoff that the unenforced path was used and why.
