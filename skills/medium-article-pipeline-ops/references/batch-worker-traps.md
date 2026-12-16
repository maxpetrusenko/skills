# Batch generation worker traps (2026-08-19, five-video batch)

From the 5-video playlist batch (2+2+1 dispatch, all leaf workers, gpt-5.6-luna). Four
distinct worker failures; each is a prompt-contract item for future generation workers.

## 1. `hermes` is NOT installed on the mini — never run it there

The time-disappears worker tried `hermes` on the mini, got `command not found`, and blocked
BEFORE package creation (failed the whole task in 98s). The pipeline runs from the MAIN Mac;
ssh to mini only for `/usr/local/bin/claude` (Opus gate), `/usr/local/bin/node` (exporter),
and package file ops. State this explicitly in every from-scratch worker prompt; a retry
prompt MUST include "the previous worker failed by running `hermes` on the mini — the correct
pipeline does not need hermes on the mini at all".

## 2. `gh run watch` can hang a worker past its 1800s delegation budget mid-deploy

The microplastics worker was killed at the timeout while watching a pending deploy run — and
the deploy still landed afterwards (content was 100% complete; only the live verification +
state write were lost, leaving status at ready_for_preview instead of
preview_deployed_waiting_max_schedule_approval). Instruct workers to poll with bounded sleeps
+ `gh api .../actions/runs/<id>`, or trigger the workflow and verify LIVE regardless of the
badge. Never `gh run watch --exit-status` inside a worker. Orchestrator recovery: when a
worker dies mid-deploy, check `gh run list` for the pending run; if it succeeds, just verify
live + finish the state write — no re-export/re-commit needed.

## 3. Parallel-race on one slug: finishing pass vs dispatched worker

A mini-claude finishing pass and the dispatched worker built the same package concurrently.
Only ONE actor may commit/push/deploy per slug. Continuation/finishing workers must check
git log + state.json first; if another pass already committed+pushed, verify the live
end-state instead of duplicating the push. (The microplastics finishing pass did exactly
this and it worked cleanly — no race, no duplicate commits.)

## 4. Transparent `--allow-low-rating` is the right call in async contexts

The ai-world-war worker scored 8.9 (below the 9.5 canonical gate), used `--allow-low-rating`
(structure/anti-slop voice gate still enforced; output stays `noindex`), left Medium
untouched, and FLAGGED the below-bar rating prominently in the report so Max makes the
ship/revise call. This refines the "only when user explicitly prioritizes shipping" rule for
autonomous runs where the worker cannot ask: flag + noindex + no-Medium-mutation is the
acceptable pattern. Also note: an Opus 8.9 can still be a good article — the call is Max's,
never bury it.

## 5. Post-batch verification is the orchestrator's job, always

One worker claimed success but its preview 404'd (never exported/deployed); another timed
out mid-`gh run watch`. Worker summaries are self-reports: after each batch lands, the
orchestrator must curl each claimed live URL (200 + body fragment + images, not 200+title
alone — the 404 shell carries title metadata) and re-dispatch a completion worker for any
404/stale-status slug rather than trusting the summary.

## 6. Dispatch mechanics at max_concurrent_children=2

## 7. Mass transcript download trips YouTube's 429 rate-limiter — STAGE transcripts first

A build worker that runs yt-dlp on 10 videos back-to-back hits HTTP 429 on ~the 5th download and the WHOLE batch fails 0/10 (worker reports "missing durable transcript" / "captions blocked"). Transcripts DO download fine individually on the main Mac — the failure is pure rate-limiting from rapid sequential fetches, not missing data.

Fix: the ORCHESTRATOR pre-stages all transcripts WITH PACING before dispatching build workers. Reliable pattern:
```bash
for id in <id1> <id2> ...; do
  yt-dlp --skip-download --write-auto-sub --write-sub --sub-langs "en.*" \
         "https://www.youtube.com/watch?v=$id" >/dev/null 2>&1
  cp *.vtt "<pkg>/sources/youtube/$id.en-orig.vtt" 2>/dev/null
  rm -f *.vtt
  sleep 4            # pacing — the 429 comes from NO delay between fetches
 done
```
Then build workers READ the staged `<slug>/sources/youtube/<ID>.en-orig.vtt` (convert via vtt2md.py) and MUST NOT re-fetch. Put "transcripts already staged — do NOT re-download with yt-dlp (that caused 429s)" at the TOP of every build-worker prompt; a worker that re-fetches a batch re-trips the rate limit.

Other yt-dlp notes:
- `--print "%(title)s"` alone short-circuits (no subtitle write); for a title-only probe use `--skip-download --print "%(title)s"`.
- "The extractor specified to use impersonation ... no impersonate target is available" is a benign WARNING, not a failure.
- A tiny VTT (<~15KB) = thin/partial captions on that video. Flag the coverage for Max rather than assuming a full transcript.

---

## 7. Mass transcript download trips YouTube's 429 rate-limiter — STAGE transcripts first

- delegate_task REJECTS one call with >2 tasks ("Too many tasks: 5 provided"). Split 2+2+1.
- When the pool is at capacity, a single-task delegate_task call runs SYNCHRONOUSLY and its
  result returns in the dispatch response — that blocks the session, so keep batches ≤2 and
  let them land before the next dispatch.
- The 3rd dispatch (fusion) ran sync and finished in 169s — it stalled at export on the node
  PATH trap and left a complete draft + package. Continuation workers (not re-dispatch-from-
  scratch) are the fix; the continuation prompt MUST start with "check package state first,
  do NOT redo the transcript/draft".

## 8. Worker treats "no article file exists" as a blocker — the chicken-and-egg false-negative

Build workers read the contract, see the package dir has only `transcript.md` (no
`article-medium.md`), and refuse to gate, reporting "research/draft/package absent → all
gates blocked → FAIL". That is backwards: producing the article file IS the job. Every
from-scratch build-worker prompt MUST state up front: **"Your JOB is to CREATE the article
and its gate pass — do NOT wait for any article file to already exist. The transcript is
ready; read it directly."** A worker that blocks on the not-yet-created artifact is reporting
a contract-inversion, not missing data.

## 9. Leading-dash filename glob trap (silently "missing" file)

Files whose name starts with `-` (a video id like `-Gnrp_caPvo.en-orig.vtt`) get treated as a
CLI flag by any shell glob / `*.vtt` expansion, so the worker's `ls *.vtt` finds nothing and
it reports the transcript "missing" even though the file is right there. This is a REAL trap
that produced a false 0/10 two runs in a row.

Fix: never glob a directory that can contain `-`-prefixed VTTs. Convert every staged VTT to a
stable, non-dash path (`<slug>/transcript.md`) BEFORE dispatching, and have workers read that
literal path — never `*.vtt`. When orchestrator pre-stages, copy each staged VTT to
`<slug>/transcript.md` (or a dedicated `sources/transcript.md`) as part of staging, not left to
the worker's own globbing.

## 10. Lean-read contract — heavy skill loading stalls before drafting

Workers that `skill_view` 3 heavy skills + read AGENTS/CLAUDE/FRAMEWORK + run `npm test` + list
files before drafting burn their TPM budget on setup and never reach content. On the shared
gpt-5.6 model, this is a common cause of "0 articles built, all FAIL setup". Keep each build
worker's read-list MINIMAL: one gate-contract reference (`canonical-article-rules-2026-09-04.md`)
plus the one transcript. Skip `npm test` and the framework read hunt when the engine's
contract is already known. Cadence: ≤2 workers at a time (a single 10-article batch, or a
worker that tries to run 10 sequentially, hits the TPM cap and fails 0/10).

## 11. Post-batch GATE-ENUMERATION verification — not curl, not self-reports

After a build batch lands, curl-200 + worker self-report is NOT enough to call articles
passing (the 404 shell carries title metadata, and a worker's "PASS" is a self-report). The
orchestrator must run the ACTUAL gate scripts across every built package and report the honest
full-pass set. This session: 25 packages curl-200, workers claimed passes, but running
structure + image-face + adversarial (with the per-field thresholds) showed only 1/25 truly
passed. Many were "deployed but live ≠ passing": 8 had no GPT-5.6 adversarial scorecard, 6
failed image-face because body images were REMOTE imgur URLs (canonical rules require LOCAL
source frames).

Technique — build the authoritative pass table from the real gates:
```bash
for slug in $(ls -d articles/youtube-*); do
  # pick the final article file: article-medium.md, else highest article-vN.md
  # run medium-structure-gate.py, medium-image-face-gate.py (from INSIDE pkg — path res), medium-adversarial-gate.py --scorecard <evals/gpt56*.json>
  # record returncode; 0 = PASS; adversarial needs the scorecard else NA
 done
```
Correct selection of the article file matters: prefer `article-medium.md`, else the highest
`article-vN.md`. Run image-face from INSIDE the package dir (it resolves image paths
relative to cwd) or it false-FAILs with "no local images could be screened".

Key callouts to report honestly to Max:
- `structure+image+adversarial all 0` = the ONLY true full-pass set. Everything else is
truthfully "deployed but not gate-pass" (live≠pass). Group the list by pass vs blocked, not by
deployed.
- Image-face fails almost always mean the body uses remote image URLs (`![](...imgur...)`)
instead of local source frames — the fix is wiring real local frames, not a cosmetic tweak.
- Adversarial NA/FAIL on an otherwise-passing article means it just needs one GPT-5.6
scorecard (`--scorecard`), not a rewrite.

The adversarial gate enforces per-field mins (Title/Subtitle/Image/TitleClaimMatch) in addition
to verdict/overall/evidence — a scorecard that only has overall/evidence will FAIL. Align the
producer's emit keys with the gate's read keys before expecting a pass.

## 12. Never gild a partial list — deliver the complete table, then work

When Max asks for the full article list / table ("give me all", "links and names table view"),
the operative preference is: **hand over the COMPLETE table of titles+links immediately, in one
reply, grouped by live-vs-pending.** Do NOT withhold it pending gate-pass, do NOT gate-block a
list request, do NOT ask "which subset first?" before producing it. This session I kept gating
instead of delivering and Max had to correct twice ("i said give me all. thats not done yet",
"omg you have all the details", "go work!"). The table is a deliverable the moment the URLs are
known — gate/work proceeds after, in the background, on the user's cadence.

Response shape for a list ask: a markdown table (Title | Link), grouped Published / Deployed
preview / Not-deployed-with-source-id-to-build. Verify each URL once (curl 200) then present;
no gate narrative in the table reply. Work (builds, gates, fixes) runs as background subagents
and is reported separately when it lands.

## 13. LLM gates falsely FAIL when MEDIUM_LLM_* env vars are unset — THE root cause of "gates random-fail"

CRITICAL (found 2026-09-04): `medium-claim-verification-gate.py` and
`medium-adversarial-gate.py` require `MEDIUM_LLM_BASE_URL` + `MEDIUM_LLM_KEY` (or
`MEDIUM_LLM_API_KEY`) + `MEDIUM_LLM_MODEL` to do a REAL LLM verification pass. When those
env vars are unset, the scripts run a **deterministic/heuristic-only** path and report
`BLOCKED_LLM` / FAIL — on every article, with different wording, so it LOOKS like varied
content problems when it is ONE root cause. Nothing about the article is wrong; the gate just
can't do its actual job. This wasted an entire session chasing fixes that were never needed.

FIX — set the env before running ANY gate or dispatch:
```bash
KEY=$(doppler secrets get OPENAI_API_KEY -p api_keys -c dev --plain | tr -d '\r\n')
export MEDIUM_LLM_BASE_URL="https://api.openai.com/v1"
export MEDIUM_LLM_MODEL="gpt-4o"
export MEDIUM_LLM_KEY="$KEY"
export OPENAI_API_KEY="$KEY"
# verify it took:
echo $MEDIUM_LLM_KEY | wc -c   # ~164, NOT empty
```
The key is retrievable with Doppler (the API keys project/config that owns `OPENAI_API_KEY`);
the gate scripts ALSO fall back to `OPENAI_API_KEY` then `_doppler_secret("OPENAI_API_KEY")`, so
exporting either works. For subagents, write a sourceable file once and have every worker
`source` it at the TOP of its run, then verify `wc -c` ~164 before gating:
```bash
cat > /tmp/llm-env.sh <<'EOF'
export MEDIUM_LLM_BASE_URL="https://api.openai.com/v1"
export MEDIUM_LLM_MODEL="gpt-4o"
export MEDIUM_LLM_KEY="<key>"
export OPENAI_API_KEY="<key>"
EOF
chmod 600 /tmp/llm-env.sh
```
Put "FIRST source /tmp/llm-env.sh and verify `echo $MEDIUM_LLM_KEY | wc -c` is ~164" in EVERY
worker prompt that runs gates. Without it, the claim-verification gate may also pass a
scorecard-hash-mismatch through as a false adversarial FAIL (the exact-hash requirement then
needs a freshly generated GPT-5.6 scorecard per final article hash).

Truth-check before reporting: with LLM env sourced, the gates do their real job and flag GENUINE
issues (claims whose inline URL doesn't precisely support the adjacent claim; an ending that
isn't an "earned" payoff). Those need real editorial fixes (swap/soften the citation, sharpen
the ending), not a re-dispatch.

## 14. vtt2md.py needs TWO positional args and lives in the skill, NOT ~/.hermes/scripts

`vtt2md.py` (the VTT→transcript converter) takes `input.vtt output.md` — TWO positional args. It
is NOT a stdout-pipe converter: redirecting stdout (`python3 vtt2md.py x.vtt > out.md`) silently
yields an EMPTY transcript.md (or argparse exit 2).

Correct invocation and location:
```bash
CONV="/Users/maxpetrusenko/.hermes/skills/medium-article-from-source/scripts/vtt2md.py"
python3 "$CONV" "$dir/foo.en.vtt" "$dir/transcript.md"
```
It is at `~/.hermes/skills/medium-article-from-source/scripts/vtt2md.py` (and a
`vtt2md_live.py` alongside), NOT `~/.hermes/scripts/vtt2md.py` (that path does not exist).
Pick the non-orig `en` vtt (`*.en.vtt` excluding `.orig`) when present — it's the clean track;
fall back to any vtt. The converter prints `cues_in=… kept=… paragraphs=… words=…` and a
"SANITY CHECK" line — the first ~200 chars should match the video's topic, not a different
video (cross-contamination happened on an early run).

When orchestrator pre-stages, ALWAYS do the conversion yourself and hand workers the final
`<pkg>/transcript.md` literal path; never leave workers to glob and convert (ties into trap #9's
leading-dash glob).

## 15. Reconcile playlist→packages by NORMALIZED video ID, not slug substring

Matching the YouTube playlist against built package dirs is error-prone if you match on the
slug substring or do a naive hyphen/case string compare. IDs contain hyphens and mixed case
(e.g. `iy-uw2gmnvi` vs slug `...iyuw2gmnvi`; `9XlOaVItUgI` vs `...9xloavituvi`), so
substring/hyphen matching under- and over-counts — it produced false gaps (things clearly
already built reported as "unbuilt").

Reliable technique — normalize BOTH sides, then check containment:
```python
def norm(s): return re.sub(r'[^A-Za-z0-9]','',s).lower()   # strip hyphens/underscores, lowercase
# matched if norm(slug_id) == norm(video_id) or norm(video_id) in norm(slug)
```
Match on the normalized video ID, and cross-check the handful of ambiguous ones (the ones near
the end of the list that look built) by directly `ls`-ing the package dir rather than trusting
the matcher. Then reconcile against what's actually published/scheduled on Medium (the feed)
before declaring the gap — some "unbuilt" items were already done under the same video. Only
dispatch the genuinely-unbuilt set.

BOUNDARY ON NORMALIZATION (capture vs matching): the lowercase `norm()` is for
COMPARISON/matching ONLY. Never feed a normalized (lowercased/hyphen-stripped) ID to yt-dlp
for source capture, into the Notion `youTubeID`/`youTubeLink`, or into the watch URL — those
take the EXACT-case ID. YouTube IDs are case-sensitive; a wrong-case ID makes yt-dlp return
`ERROR: This video is unavailable`, which reads as a dead/private video but is a FALSE
source-block on a perfectly available video, costing a full regeneration pass per video.
Keep the exact ID (from `--print "%(id)s"` or the source URL) verbatim end to end; normalize
only when comparing/match-checking for gaps. Also fetch the FULL playlist with
`yt-dlp --flat-playlist --print "%(playlist_index)s|||%(id)s|||%(title)s"` so you get the exact
index + id + title to disambiguate near-duplicate titles.

## 16. curl-200 alone is not "live, verified" — re-check after the deploy run lands

A worker checking its own URL mid-deploy sees 404 (Pages build still running) and reports
"not deployed / 404" even though the commit is pushed and the workflow will succeed seconds
later. Conversely `gh run watch` can hang past the delegation budget. Instead: after the batch
lands, the orchestrator re-curls each claimed URL (200 + body fragment + hero-overlay present,
NOT 200+title alone — the 404 shell carries title metadata) and checks `gh run list` for the
specific runs. A deploy that landed after the worker's check is a SUCCESS, not a failure —
record it as live, don't re-dispatch. Boundary: if a fix commit lands AFTER the workflow was
triggered, the deployed build may be stale vs the article — re-trigger and re-verify.
