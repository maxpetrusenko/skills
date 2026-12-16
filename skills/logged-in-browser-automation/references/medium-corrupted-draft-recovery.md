# Medium corrupted-draft recovery + foreground paste (verified 2026-08-14)

Session: "The Body Knows Things You Don't" (medicine-is-learning-to-listen) deploy.
Full sequence of failure -> recovery, so future sessions skip the two wasted repair rounds.

## Failure chain that corrupted the draft

1. Worker A did paste + format verify + 3 tags fine (draft c3e63db7ac9a, title "The Body Knows Before You Do").
2. User approved retitle + bio swap + science-sentence fix + schedule.
3. Worker B (retitle/bio/sentence/schedule in ONE prompt) hit the 60-iteration cap, and while
   editing the science sentence its background selection landed in the TITLE field:
   title became "the hippocampus was showing surprisingly sophisticated responses to
   linguistic structure, on material it Your Body Knows…". Nothing published, nothing scheduled.
4. Worker C (repair prompt: fix title first, then sentence, bio, canonical, schedule) hit the cap
   again; Medium showed "Something is wrong and we cannot save your story" banner; title field
   repaired to the correct value but the save error persisted; body never reached.
5. User manually refreshed the page (out-of-band message: "continue. i refreshed the page").
   Diagnostic worker after refresh: banner gone, but title field = DUPLICATED
   ("Your Body Knows Things You Don'tYour Body Knows Things You Don'") — refresh does NOT
   fully clean a focus-corrupted editor.
6. Attempted fresh paste of the v1 copy-source under BACKGROUND delivery: copy verified
   ("Copied!"), but Cmd+V twice left the new-story editor EMPTY (`background/unverifiable`).
7. Recovery: rebuilt copy-source v2 with ALL fixes baked in (new title, AI bio, fixed science
   sentence), deployed, and a worker with EXPLICIT foreground-paste permission landed the content
   on the first foreground Cmd+V. New draft acb3024e8d8a verified clean. Tags+canonical+schedule
   then completed in one follow-up worker.

## The deterministic recovery recipe

1. STOP repairing the corrupted draft after one failed repair round. Do not run 2+ repair workers.
2. Rebuild the copy-source from the corrected article md (new title/bio/sentence all baked in),
   deploy to the pages preview, verify 200 + structure.
3. Dispatch a paste worker whose prompt EXPLICITLY ALLOWS foreground delivery for the Cmd+V
   keystroke only (state that the user is present / approved a brief focus raise). Background for
   everything else. This is the rung that actually lands the paste.
4. Verify the fresh draft (title, opening, science sentence, bio, images) via worker capture.
5. Tags + canonical + schedule in a follow-up worker.
6. Only AFTER the fresh draft is confirmed scheduled/published, delete the corrupted old draft
   (from /me/stories/drafts, row with the OLD title).

## Ground rules that made recovery possible

- Never trust a worker-reported draft ID/URL; resolve from the drafts list by row title, or from
  the Chrome History SQLite DB (`~/Library/Application Support/Google/Chrome/Profile 3/History`,
  copy to /tmp first; query `urls` for `medium.com/p/%` with title — pairs "Editing <title> – Medium"
  with the real `medium.com/p/<id>/edit`).
- A typed-and-visible canonical value is NOT a saved canonical (background Save click can be
  refused with `element_outside_target_window`); verify by re-reading the field.
- One worker prompt = one small task family. Paste+verify in one, tags+canonical+schedule in the
  next. The 60-iteration cap kills any prompt that chains >3 tasks.
