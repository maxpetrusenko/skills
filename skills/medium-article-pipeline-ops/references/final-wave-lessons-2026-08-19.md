# Final-Wave Lessons (2026-08-19 evening): verification discipline, canonical ending, overlay bugs

Session-end hardening for the 7-article batch. These are the corrections Max made AFTER the
earlier 2026-08-19 references were written — read this alongside `canonical-ending-format.md`
and `presentation-discipline-and-image-policy-2026-08-19.md`.

## 1. Worker self-reports are NOT proof — vision-verify every hero yourself

- A visual-fix worker reported "face check passed / people-in-frame replaced" while the LIVE
  hero images were byte-identical to the pre-fix versions (fusion still showed the presenter's
  face pointing at the stellarator; microplastics still showed beach-cleanup volunteers).
- Detection: fetch the live hero asset and compare md5 to the pre-fix fetch (`md5` differs only
  after a REAL re-composite). `file -b <asset>` returning `HTML document text` = the referenced
  path 404s (stale path or wrong dir — assets/ vs images/).
- Rule: before presenting ANY article to Max, the orchestrator runs `vision_analyze` on each
  live hero image asking: (a) is the hook text single or doubled? (b) centered? (c) any human
  face or people? Never trust worker prose, `evals/` manifests, or gate PASS output for visual
  claims. Max caught this twice in one session ("are you sure?" / "why nothing new to fix?").

## 2. Canonical ending — FINAL shape (Max rejected the intermediate version)

The first canonical-ending pass shipped plain-text sources, a non-italic bio, and no separators.
Max rejected all three. The binding ending:

```
Sources: [NPR](url) | [Reuters](url) | [CNBC](url)     <- names are LINKS

Keywords: comma, separated, keywords

--                                                      <- separator before bio

*[Max Petrusenko](http://maxpetrusenko.com/links) works remotely ... [Cryptobase](...) ...
[Medium](...), [Twitter](...), and [Substack](...).*   <- ITALIC with links, verbatim from
                                                          ~/Desktop/Projects/medium-automation/bio.md

---                                                      <- separator between bio and Read next

**Read next →** [Title](live-url)                        <- bold label + arrow + live link
```

Gate checks (medium-structure-gate.py, final): linked `Sources:.*\[..\]\(https?://`,
`^Keywords:`, `^\s*--\s*$`, italic linked bio regex
(`\*\[Max Petrusenko\].*\[Cryptobase\].*\[Medium\].*\[Twitter\].*\[Substack\].*\*`),
`^\s*---\s*$`, `**Read next →` / `Read next →`.

## 3. TLDR sits UNDER the hero image

Opening order is title -> subtitle -> hero -> TLDR blockquote (40-60 words) -> body. The gate
checks the blockquote in the 12 lines AFTER the first image ref. Max: "TLDR block goes under
the image for every article."

## 4. Hero hook text: rated, CENTERED, SINGLE instance

- 10+ candidates per article, rated like titles, winner composited CENTERED (horizontal AND
  vertical center) — version.json `heroOverlay.position: "center"` is REQUIRED by the gate.
- The 2026-08-19 batch shipped DOUBLED hooks ("THE WAR LOOKS LIKE AN OUTAGE" stacked twice)
  from a shadow/outline-stack duplication bug. Draw the text ONCE: white bold sans-serif +
  black stroke, no second pass. Vision-verify single-instance on the live asset.
- Record candidates + winner in `evals/hook-vN.json`.

## 5. Deploy concurrency — one clean deploy after ALL workers commit

- Concurrent `Cloudflare Pages Fallback Deploy` runs CANCEL each other (concurrency group);
  a run can sit `in_progress` 15-20 min while the live pages keep serving stale assets.
- Sequence: (1) `gh run list` before triggering — wait for in-progress; (2) let all workers
  commit FIRST, then trigger ONE deploy carrying everything; (3) if stuck > ~15 min, cancel and
  re-trigger once after the last commit; (4) ground truth = live page (asset md5 + curl
  markers), never the workflow badge — a "success" run can have checked out main before your
  commit landed; (5) asset path moves (assets/ -> images/) leave the live page serving the old
  path (often 404-as-HTML) until Cloudflare publishes.

## 6. Opus rating loop hang on the mini

`claude -p` (Opus) rating on the mini can hang 18+ min on a single call; a worker that waits
180s repeatedly on the same background command burns its whole budget. If the voice/rewrite
pass does not change facts, SKIP the per-article Opus re-rate (keep existing honest ratings in
evals/) and move to gate -> export -> commit -> deploy. Kill the stuck process first
(`ssh mini 'pkill -f "claude -p"'`).

## 7. Body prose: Denning voice + closer-to-transcript is a REQUIRED pass, not a nice-to-have

Max: "articles must be closer to transcript and our fav writer styles." The voice/transcript
rewrite is a separate pass with its own worker: pull 2-3 concrete scenes/details/quotes from
the video that the draft missed, tighten to Denning rhythm (short punchy sentences, direct
address), Manson bluntness. Run the structure gate after (the rewrite is where not-X-but-Y
sneaks back in). Then export + commit + ONE deploy.

## 8. Robots + mobile for review readiness

Previews emit `index,follow` (patched 2026-08-19) so AI crawlers can review; viewport is
mobile-ready. Verify `robots content="index,follow"` in the live head — the regex must be
applied to the raw HTML (my earlier check grepped the truncated head and falsely reported NONE).
