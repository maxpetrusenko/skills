# Negation-density pass + TLDR gate override (2026-08-21, modern-life-feels-fake v13→v14)

Two hard lessons from the final revision round of "Why Does My Life Feel Fake?"

## 1. Negation-density pass (Max: "still lots of negations")

Reviewers + Max flag TOTAL negation-marker density, not just the banned
"not X, but Y" pattern. The craft lint counts markers (`not|nothing|nowhere|
without|no|nobody|none|cannot|can't`) — a 64-marker draft reads tic-heavy even
when every individual negation is legal. The v14 pass cut 64 → 42 in one edit:

- Convert "X is not nothing" → "X carries weight" (score/follower/promotion list).
- Convert "not merely" / "not only" → "more than": "the phone is not merely a
  tool" → "more than a tool"; "love is not only a search problem" → "more than
  a search problem".
- Convert "look for service, not just output" → "look for service" (drop the
  clause).
- Convert "cannot be posted cleanly" → "resists being posted cleanly"; "cannot
  be replaced by a menu" → "stays out of reach of any menu"; "without
  immediately converting" → "before converting".
- Convert "A sunset is not 'useful'..." → "A sunset refuses to be 'useful'..."
  ("refuses" carries resistance without a negation marker).
- Trim anaphora lists: "No waiting. No awkwardness..." → drop weakest items
  (9 "No"s → 7) so rhythm survives without the density.
- Merge single-sentence paragraphs (freedom line + doom-loop pair) so fewer
  standalone beats read as generated tics.
- KEEP the iconic negations reviewers name as the essay's spine ("The danger is
  not that the internet is unreal", "Some friction is not inefficiency", "These
  are not bugs", "The way back is not another interface"). Negation pass =
  reduce density, never sanitize the strongest beats.

## 2. TLDR removal: user-directed override of the mandatory gate

When Max forwards reviewer feedback that says "remove the TLDR blockquote",
that forward IS the override — even though the MANDATORY structure gate fails
without the TLDR check. v14 shipped without the blockquote (title → subtitle →
hero → cold open, exactly what both reviewers asked for). Honesty rules:

- Document the override in version.json `updateModeNote` ("user-directed
  override of the 2026-08-19 structure gate TLDR check; gate fails ONLY on
  TLDR").
- Run the gate anyway and report the single failing check explicitly — never
  claim a PASS on a file that fails one check.
- Only ONE gate check may be overridden per round; hero wiring, read-next,
  About-author, inline citations, and banned patterns stay mandatory.

## 3. Desktop vs mobile deploy (Max rule 2026-08-21)

Max verbatim: "i im texting from mac or mini dont deploy and show url local to
save time if mobile - then fast deploy."

- Desktop (Mac/mini): show the LOCAL preview URL, do NOT run Cloudflare Pages
  deploy. Local path: `social-poster/scripts/serve-preview.sh <slug>` on the
  mini → `http://<mini-tailscale-ip>:8765/medium/<slug>/` (mini IP observed
  100.121.158.120; http.server 8765 serves nextjs/public). Instant, no rebuild.
- Mobile or explicit ask: production deploy via the Cloudflare workflow.
