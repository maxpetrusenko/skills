# Presentation Discipline + Image Policy (Max corrections 2026-08-19)

First-class corrections from Max during the 2026-08-19 batch. These are durable rules for
EVERY article review cycle, not session-specific notes.

## 1. Never present an article for review until EVERY item is fixed and verified live

Max verbatim: "dont present me article if its not ready to review. you do it every step right now."

Presenting an article as "ready" because structure checks pass is the exact failure he kept
catching. An article is ONLY ready when ALL of these are verified live:

- Hero image has a VISIBLE text overlay (2-6 word hook rendered on the image)
- ALL images are real YouTube frames from the source video — NO generic stock (Wikimedia
  datacenter photos, Unsplash abstracts). Max: "why you choose generic image that dont
  interract well with reader" — body images too, not just the hero.
- 0 banned patterns / negations / antitheses (incl. comma-form "not X, it is Y")
- List formatting correct (real numbered lists render as <ol>/<li>, not inline "1. 2. 3." in one <p>)
- Sources embedded inline at claims, not only in a Sources section
- Live HTTP 200 with article-specific body fragments (no 404 shell)

## 2. Every review reply must contain clickable article links

Max: "in you reply i dont see article link i can click and review"

Format per article:
- Title
- Plain URL: `https://www.maxpetrusenko.com/medium/<slug>/`
- Tags (from workflow.json approvedTopics)

Nothing else — no status narrative mixed in. When an article is mid-fix: say it is NOT ready
and list exactly what is missing; add it to the reply ONLY when verified live.

## 3. Honesty when unverifiable

If you cannot verify a claim (e.g. hero overlay actually rendered, image content), say so
honestly and keep the article OUT of the ready list. Do not mark ready on unverified claims.

## 4. Root cause of the 2026-08-19 overlay misses

The overlay worker composited hooks ("THE WAR LOOKS LIKE AN OUTAGE", "IGNORE THE SPOON") but
never deployed because the structure gate failed on unrelated prose violations, and other
articles' overlays were never started. The articles were still presented as ready. Lesson:
structure-gate PASS is necessary but NOT sufficient; the deploy + live overlay verification
is the actual ready gate.

## 5. Gate regex covers comma-form negation

`medium-structure-gate.py` NEG_ANTITHESIS now also matches `not X, it is Y` / `not X — it is Y`
(no "but" required), e.g. "The result is not science fiction, it is a selection process".
Test before trusting a clean scan: run the gate on a fixture containing a comma-form negation
and confirm it FAILs.
