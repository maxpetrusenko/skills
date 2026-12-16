# Medium Schedule-Instead-of-Publish Flow (verified 2026-08-14)

When Max says "next article, do the same thing but don't post, schedule for next week",
run the SAME paste pipeline as the publish flow, but PASS F schedules instead of
publishing. Everything before that is identical: clean-HTML copy-source → worker on
mini → new-story paste → format verify → tags → canonical.

## Schedule UI specifics (Medium editor)

1. Click the **Publish** button (top right). A panel opens.
2. In the panel find the **Schedule** option (calendar/time control). Do NOT click the
   immediate Publish/Confirm button.
3. Set date + time. Timezone is the account's local time (US Eastern for Max).
4. Confirm via the panel's Schedule/Confirm-schedule button. The panel should show the
   chosen date/time.
5. Report the visible scheduled date/time + editor URL as proof.

The panel also contains:
- **Tags**: "Add more topics..." field — type tag + Return per chip.
- **Canonical**: under More settings / Advanced settings → "Customize Canonical Link" →
  checkbox "This story was originally published elsewhere" → "Edit canonical link" →
  paste URL → save. The checkbox must be CHECKED for the canonical to apply.

## Worker prompt shape (split passes, one task each)

PASS A copy source → PASS B new-story paste → PASS C format verify (CRITICAL: stop if
NOT_FORMATTED) → PASS D tags → PASS E canonical → PASS F schedule (NOT publish).

Keep each pass small. The 60-iteration tool cap WILL hit multi-pass prompts; on
interruption, write a continuation prompt that states exactly what already completed
(the Chrome state persists even though the worker session ended) and continue from the
first unfinished pass.

## Proven 3-pass structure (google-interface + hermes-analyst, 2026-08-14)

Expect the cap to hit TWICE, not once. The pattern that completed both articles:

1. **Initial prompt** (PASS 1-5: account, copy source, paste, format verify, tags,
   canonical) → hits cap mid-flow; usually leaves the draft created + title/subtitle/
   images verified, tags partial, canonical NOT set.
2. **Continuation prompt** (preamble: "A prior worker already completed ... do NOT
   redo" + remaining tags + canonical + bottom verify) → hits cap again after tags;
   canonical and/or bottom verify left.
3. **Final minimal prompt** — EXACTLY TWO tasks (e.g. canonical + bottom verify),
   nothing else. This is the pass that completes under the cap.

Rules that made the 3-pass flow work:
- Every continuation MUST open with a "what already completed (do NOT redo)" block or
  the worker wastes iterations re-verifying/re-doing finished steps.
- State the draft ID and editor URL in the continuation (recover via Chrome history
  DB — see medium-article-from-source skill) so the worker doesn't guess the tab.
- Keep the final prompt to ≤2 tasks; a 2-task final pass completes reliably, a 4-task
  one caps out again.
- The account-settings page is the slowest surface (tags + canonical live there);
  splitting tags from canonical across two passes is normal, not a failure.

## Verification rules

- Worker self-reports like "likely published" are NOT proof. After any mutation, run a
  read-only verification worker against /me/stories?tab=posts-published (or -scheduled)
  and the live story URL; check headings, images, bio/read-next, tags (bottom topic
  chips), canonical field in the editor.
- Direct editor URL for a published story: https://medium.com/p/<story-id>/edit
  (skips the /me/stories navigation that burns iterations).
- Tags that were added before an iteration cap are often present on the live page even
  when the worker could not verify them — check the live page before declaring missing.
- Medium RSS (https://medium.com/feed/@max.petrusenko) is the authoritative published
  set; direct article URLs 403 to curl.
- Canonical is not visible to curl (403) — verify it via a worker reading the editor's
  canonical field, or accept the publish-panel checkbox + saved URL as proof.

## Deployment of the copy-source (wrangler preview)

```bash
cd /Users/maxpetrusenko/Desktop/Projects/maxpetrusenko.com/nextjs
wrangler pages deploy /tmp/<copy-dir> --project-name maxpetrusenko-nextjs --branch want-mgmt-previews
```

The alias https://want-mgmt-previews.maxpetrusenko-nextjs.pages.dev/<path>/ takes a few
seconds to propagate after deploy (returns empty 200 briefly); verify against the raw
deployment URL (printed by wrangler) if the alias looks empty.

## This article's example (2026-08-14)

- Article: "AI Agent Loops Are Expensive Guess Machines Without a Score"
  (youtube-ai-agent-loops-human-loop-7clj8ih784q). Source package was never kept
  locally — the maxpetrusenko.com mirror HTML was the content source (build copy-source
  from the mirror; the pipeline-ops state-map listed it as ready_for_review).
- Read-next target: "Hermes Agent: Learn to Brake Before You Learn to Drive"
  (the-41-tool-agent-stack-starts-with-the-brake-ab59794c8e70) — agent-control rails
  pair thematically.
- Tags: Artificial Intelligence, AI Agents, Software Development, Coding, Technology.
- Canonical: https://www.maxpetrusenko.com/medium/youtube-ai-agent-loops-human-loop-7clj8ih784q/
- Scheduled: Thu Aug 20, 2026 11:00 AM EDT (Max-picked slot).
