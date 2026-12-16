# Evidence, not alarms

Five false alarms in one session (2026-09-16), all from the same move: run a grep, get a
hit, announce a finding. Every one collapsed on reading the line around the hit. The alarms
cost the user confidence and cost me the time I was trying to save.

## The five

| Alarm | What a grep showed | What reading it showed |
|---|---|---|
| "the 404 control proves registration" | unregistered path → 404 | In production the auth gate runs BEFORE routing, so *every* `/api/admin/*` path returns 403 — no control exists. A 404 only appears when auth is configured, i.e. never for an anonymous probe. |
| "UI-only fixes never deploy" | the deploy workflow's `paths:` omits `components/**` | That workflow's `deploy` job is **manual-dispatch only by design**; push deploys run through `build-push-image.yml`, which *does* watch `components/`, `lib/`, `app/`, `public/`, `next.config.ts`. |
| "removing the allowlist entry will flip a 404 to a 302" | (a prediction) | A path with no route returns 404 whether or not it is allowlisted. The probe could never have discriminated; it read 404 both before and after. |
| "the lane's acceptance test never runs" | `testIgnore: ["browser/session-refresh-gate.spec.ts"]` | The explanation is **the next line**: that suite needs the app booted against its own stub provider, which a dedicated config supplies via `pnpm test:browser:session-refresh`. |
| "something still imports the retired palette" | `members/theme` appears in a chunk and in `course-player.tsx` | The only occurrence is a **tombstone comment** explaining the removal. No import line; `C.` references: 0. |

## The rule

**Never announce a finding from a string match. Read the line, then decide.** Concretely:

1. Grep to LOCATE, never to CONCLUDE. A hit means "look here".
2. Before saying "X is broken/imported/unregistered", read the surrounding lines, or the
   config block, or the file's own comment. The explanation is frequently one line away.
3. Prefer a probe that can actually DISCRIMINATE. Ask: "if my hypothesis were true, what
   would differ?" If the answer is "nothing observable", the probe is not evidence.
   - On this app: `/api/admin/*` returns 403 for registered and unregistered alike; a path
     with no route returns 404 either way. Status codes often cannot discriminate here.
   - What DOES: container image tag == commit, `sha256` byte-parity of the deployed file,
     presence of a built route/dir in the container, and the string appearing in the
     deployed artifact's *context*.
4. State the negative too. "I checked X and found nothing" is a finding; "X is fine"
   without a check is a guess.

## The tell that you're about to be wrong

If the alarm is still standing after one grep and no context read, it is probably wrong. In
this session every alarm that survived a second look was one where the full path was read
end to end (the signed-out sign-in outage, the console/metadata mismatch) — and every alarm
raised from a single match was wrong.

## Corollary for greps of code you did not write

A comment quoting the old thing looks identical to an import of the old thing. Grep for the
CONSTRUCT, not the noun: `from "@/path/to/theme"` and `C\.` distinguish a live import from a
memorial. Counting usages is usually the fastest discriminator (0 usages = dead).
