# De-centering Revision Recipe (drop source author / transcript attribution)

Applies when Max's review says the article should NOT mention the source author
(e.g. "Arthur Brooks"), the transcript, or "the source interview" — the essay must
stand alone. Worked example: youtube-modern-life-feels-fake-iy-uw2gmnvi v12 (2026-08-21).

## What to remove (reader-facing body)

- The author's NAME everywhere, including subtitle: `*Arthur Brooks starts with the Matrix...*` → rewrite the subtitle to carry the thesis without attribution.
- "Transcript" links (e.g. Singju Post transcript) and "Source interview" anchors — drop or re-anchor to the original video neutrally.
- `**Direct answer:**` label — the mandatory structure gate REQUIRES a `>` TLDR blockquote 40-60 words UNDER the hero image; convert the Direct-answer paragraph into that blockquote rather than deleting it (gate fails without it).
- Attribution verbs: "Brooks's useful distinction", "Brooks leans on", "Brooks compares", "Brooks mentions", "Brooks borrows", "Brooks's point" → either pure essay prose OR direct attribution to the underlying scholar (McGilchrist, Steger, William James) with a link to THAT person's work.

## Pattern that worked (v12)

- Subtitle: "The most meaningful parts of life are being replaced by simulations that imitate them just well enough to feel plausible."
- McGilchrist: "Iain McGilchrist's hemisphere framework is contested, but useful as a metaphor for the difference between execution and meaning." + channelmcgilchrist.com link.
- Steger: "Meaning researchers often break meaning into coherence, purpose, and significance... Psychologist Michael Steger's work gives that structure its name." + michaelfsteger.com link (NOT arthurbrooks.com).
- William James: "William James drew the distinction between the 'me' self and the 'I' self." + Wikipedia link.
- Aphorism trim: fold ~40% of one-line aphorisms back into paragraphs; keep the strongest two-beat lines ("The danger is that it is almost real", "The point is contact").
- Sources are INLINE hyperlinks (NO `## Sources` section, 2026-09-04) — read-next before `## About the author`, About-author after the body.

## Verification

- `grep -c -i "arthur brooks\|transcript\|source interview" article-v12.md` → 0 in the body (asset FILENAMES like `01-arthur-brooks-source-frame.jpg` are allowed — they are not reader-facing).
- Structure gate PASS on the exact exported file; craft lint informational flags OK.
- Live check after deploy: `grep -c -i "arthur brooks\|transcript\|source interview\|direct answer" index.html` → 0, plus TLDR blockquote, read-next, About-author present.
