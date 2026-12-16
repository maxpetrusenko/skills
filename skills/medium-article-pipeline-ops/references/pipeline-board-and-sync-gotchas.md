# Pipeline board + repo sync gotchas (social-poster article workspace)

Observed 2026-09-17 (max-mini cron lane).

## Board status keyword trap

`scripts/regenerate-pipeline-board.py` bucket-maps each package's status by substring:

- contains "ready", "approved", or "schedule" → READY_TO_SCHEDULE
- everything else → NEEDS_REVIEW

So a status like `text_ready_pending_packaging` renders as READY_TO_SCHEDULE even when packaging gates are unfinished. Choose status strings that stay true under substring matching (e.g. `text_frozen_packaging_pending`), or later runs will read the board as "ready to schedule".

Read precedence: package `state` field → version.json `status` / `consensusStatus` → workflow.json `status` / `consensusStatus`.

## Sync files with tar over the ssh lane

Per-file `cat f | ssh "cat > remote"` loops inside `find | while read` silently dropped most files (only the last item landed). Use:

`tar czf - <paths> | ssh -o BatchMode=yes localhost "cd <pkg> && tar xzf -"`

Then prove it: sorted sha256 lists on both sides must be equal (`find ... | sort | xargs shasum -a 256`). `ssh -o BatchMode=yes localhost` is the TCC bypass lane for ~/Desktop/Projects on max-mini; the cron context cannot read that tree directly.

## Claim-verification decimal split

The claim extractor splits sentences on `.`, so "2.6 million" can reach the judge as "6 million" and produce a bogus mismatch flag. Before editing article text to satisfy a claim-verification finding, check whether the "claim" is a decimal-point fragment.
