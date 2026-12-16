# Story-first lanes + preview deploy (2026-08-13)

Session context: Max rejected the generated "Modern Life Has No Empty Moments"
article because it read like an axiom-stacked video review ("it talks about
modern wisdom like we review the video"), with an explanation title and one
formatting style. He asked for 5 versions in different lanes, hook titles, and
links he can read. This file captures the working recipe.

## The lane system

When Max asks for "different versions" / "different lanes" / "why is everything
one style", draft the SAME source story through 3-5 distinct lanes. Each lane
needs a different opening move, different typography/rhythm, and a hook title
that never states the thesis. Proven lanes (all from one Arthur Brooks /
Modern Wisdom source):

1. Character-driven narrative — anchor on one person from the source (e.g.
   great-grandfather behind the mule). Serif magazine look, drop cap, long
   flowing paragraphs, `###`-free. Title: "He Never Had a Panic Attack Behind
   the Mule".
2. First-person experiment — writer lives the designed day and reports it.
   Timestamped scene blocks (6:42 am / 9:00 am), sans-serif, short scenes,
   explicit turn at the end. Title: "I Built the Perfect Meaningless Day".
3. Data-driven short form — open with a big number (205), receipts, a
   counter-number. Bold editorial look, stat callouts. Title: "205 Times a Day
   You Check Your Phone".
4. Inherited-history essay — same character story with lineage framing, softer
   voice. Serif, pull-quote line. Title: "My Great-Grandfather Never Texted
   His Wife".
5. Cultural diagnosis — direct answer block, the designed day, the meaning
   model, exit ramp. Essay serif with section heads. Title: "You Are Being
   Kept Too Entertained to Notice".

All five stay 800-1400 words, use no em dashes (hard AGENTS.md rule), and
decenter the source: no repeated "the video says", "Brooks argues", "in the
conversation". The protagonist is the idea, day, or person, never the video.

## Pipeline requirement — lanes are outputs, not a shortcut

Max's explicit correction (2026-08-14): "the goal is to create article from
transcript, when not enough info we websearch to find claims and use medium
generation article skill.. none of that was used."

First-round failure mode: I wrote 5 essays around the video's IDEAS from
memory of the transcript (invented framing like "slot machine", "mule test",
generic meaning-crisis rhetoric) and skipped research entirely. Max: "those
are really weird... not related to transcript like at all."

Second round was closer (4 and 5) but still had direct-answer blocks and short
punch lines. The correction: even a multi-version batch must run the canonical
pipeline:

1. Source capture: yt-dlp auto subs -> dedupe -> save under
   `medium-automation/articles/<slug>/sources/source-001-*.txt`.
2. Read the FULL transcript before drafting. Extract the real moments: exact
   quotes, named anecdotes, specific numbers, the designed-day instructions.
   The story engine is the wife's text, the finance icon who said "she
   didn't", the fitness influencer who showered in the dark, Leroy Brooks
   behind the mule, the gravel crunch. If a moment is not in the transcript
   and not verified by research, it does not belong.
3. Web research to verify claims when the transcript alone is not enough
   (phone-check stats, depression/anxiety trends, porn % by gender, couples
   meeting online, McGilchrist hemispheric claims, Steger/Martela meaning
   model, Arthur Brooks identity, counter-thesis sources). Dispatch parallel
   research lanes -> claim ledger -> strategy -> draft -> no-ai-slop ->
   adversarial review -> hosted preview.
4. Hook titles only; explanation lives in the story. No "Direct answer:"
   opener blocks in story lanes, no standalone aphorism paragraphs, no
   corrective-negation cadence.

Verified hosting pattern below applies to the review links regardless of lane.

## Hook-title rule

Title = curiosity hook only. The explanation lives in the story. If the title
could be a thesis statement ("That's Why It Feels Empty", "And Why You Need
One" is borderline), it violates Max's preference. Compare:
- bad: "Modern Life Has No Empty Moments. That's Why It Feels Empty."
- good: "He Never Had a Panic Attack Behind the Mule"

## Preview deploy workflow (Cloudflare Pages branch alias)

New static previews under `maxpetrusenko.com/nextjs/public/medium/<slug>/`
will 404 on the live site until deployed. Do NOT run the full `npm run deploy`
for a review batch — it ships the whole repo including unrelated uncommitted
changes. Instead deploy only the preview directory to a branch alias:

```bash
mkdir -p /tmp/<batch-name>/medium
cp -R maxpetrusenko.com/nextjs/public/medium/<slug> /tmp/<batch-name>/medium/
cd maxpetrusenko.com/nextjs
wrangler pages deploy /tmp/<batch-name> --project-name maxpetrusenko-nextjs --branch <batch-name>
```

Each preview gets: `https://<batch-name>.maxpetrusenko-nextjs.pages.dev/medium/<slug>/`
Verify each returns 200 with curl before reporting. Wrangler OAuth is
authenticated as max.petrusenko@gmail.com (no token needed interactively).
The branch alias URL pattern matches the older `medium-google-interface-v3`
previews, so this is the established preview surface, not a new one.

## Source capture

Before drafting, save the real transcript under
`medium-automation/articles/<slug>/sources/source-001-*.txt` via
`yt-dlp --write-auto-sub --skip-download --sub-langs en`, then dedupe the VTT
and extract story beats (concrete scenes, quotes, numbers) — the story engine
lives in the transcript, not in the previous generated article.
