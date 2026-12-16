# Structure gate 2026-09-04 state + GPT title-premise ceiling

Observed 2026-09-04 while gate-running `youtube-simple-question-socialism-couldnt-answer-mMHyhneAxXY` ("Two Grocery Stores"). The live `medium-structure-gate.py` changed TODAY and the older SKILL.md wording was stale.

## 1. Ending format (Max 2026-09-04) — drop the `## About the author` H2, use `---`

Current canonical ending (no `## Sources`, no `## About the author` H2):

```md
... last body paragraph ...

---

**Read next:** [Title](verified-live-medium-url), a closer look at <theme>.

---

Max Petrusenko writes about <x>. Follow him on [Medium](https://medium.com/@max.petrusenko), [X](https://x.com/petrusenko_max), and [LinkedIn](https://www.linkedin.com/in/max-petrusenko-40574b4a).

*If this changed how you think about <x>, pass it on to someone who needs it.*
```

Gate behavior TODAY (run it, don't trust worker claims or this summary — the gate is the judge):
- `## About the author` H2 present -> the gate PRINTs a note ("Max's rule (2026-09-04) is to drop the H2 and use a '---' separator before the bio"), it is a soft NOTE, not a hard fail. But Max's rule is to drop it, so clean it.
- `## Sources` heading present -> NOTE ("inline sources only; remove it and keep the links at the claims"). Inline sources only is the 09-04 target.
- The old "BOTH formats pass (keep `## Sources` OR inline-only)" guidance in the SKILL.md is OUT OF DATE — the 09-04 standard is inline-only + `---` bio.

## 2. RE-SHARE CTA is a HARD blocking fail (re-enabled 2026-09-04)

Gate rule 12 FAILS (exit 1) if there is no re-share ask. The CTA must match this regex AND appear AFTER the bio line (the gate finds the bio line via `writes about|follow on`, then checks the lines after it):
```
\b(repost|re-share|re share|forward (?:this|it)|pass it on|pass this on|share it with|share this with|share (?:the|this) (?:piece|post|article)|send it to)\b
```
Canonical that passes: `*If this changed how you think about <x>, pass it on to someone who needs it.*`. Two failure modes: `ending missing RE-SHARE CTA` (none anywhere) vs `RE-SHARE CTA is not at the very end after the bio` (present but before the bio).

NOTE: a prior worker claimed "the gate no longer requires the repost CTA / it was cut 2026-08-28" — that was WRONG. Always re-run the actual gate, never trust a worker's claim about what the gate requires.

## 3. `heroOverlay` vs `hero` in version.json — lenient-pass trap

The gate reads `vj.get("heroOverlay")`. A version.json that declares `hero` (not `heroOverlay`) makes the hero-overlay block silently SKIPPED — the gate does not verify text/wiring/centered-position and prints "wired hero overlay" anyway (a lenient PASS). To get a TRUE pass on a video-source / overlay article, version.json must declare BOTH:
```json
"youtubeId": "<vid>",
"heroOverlay": { "asset": "assets/hero-overlay.jpg", "position": "center", "text": "Your Cart Is a Vote" }
```
The article hero ref must point at the overlay file (filename contains `overlay`) and the file must exist. `is_video_source` also picks up `source_url` containing `youtube.com/watch`, so body-image frame enforcement can be active even without `youtubeId` — declare it anyway.

## 4. GPT-5.6 title/subtitle factual-premise ceiling

A title + subtitle that assert a SPECIFIC unverified factual premise (named stores, a set distance, comparable measurement, same year) caps `scores.TitleClaimMatch` and `scores.Evidence discipline` at ~3.0 REGARDLESS of prose quality. This article scored Writing 7.4 / Structure 7.6 / Shareability 7.3 but TitleClaimMatch 3.0 / Evidence 3.0 / Overall 5.9 revise, purely because the body never sources the two-store / twenty-minutes-apart premise. This is harder than the general "no reporting" ceiling and it is FIXABLE by either (a) sourcing the premise precisely (names, address, date, methodology, archival/primary-source link) or (b) de-factualizing the title/subtitle so the thesis is comparative (candidates GPT offered: "How Fast Can an Economy Learn It Is Wrong?", "Two Berlins, Two Feedback Loops", "The Distance Between a Shortage and a Decision").

Rule of thumb: before re-rating after an edit, sanity-check that the title/subtitle do not stub a concrete unverified comparison the body does not back. A narrative edit pass will NOT raise TitleClaimMatch + Evidence discipline out of the 3.0 floor — only claim/source work or a title/subtitle retarget will.

## 5. Re-deploy on a gate-fix content edit

Editing `article-medium.md` (adding the CTA / converting the bio to `---` separators) changes the sha256, so the live preview must be re-exported + re-deployed (the re-export rule). Sequence used successfully: clean detached worktree at `origin/main`, export with `--allow-low-rating` (no evals), list-guard the export, scoped `git add`, commit `git push origin HEAD:main`, dispatch `Cloudflare Pages Fallback Deploy`, verify live 200 + CTA marker + `About the author` count 0 + 4 asset 200s. Then record `previewDeployed` + `hosted-preview-manifest.json` with the NEW hash + commit SHA.
