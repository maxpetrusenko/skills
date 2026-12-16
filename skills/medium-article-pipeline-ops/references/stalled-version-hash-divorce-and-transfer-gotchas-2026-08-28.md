# Stalled-package diagnosis + hash-divorce recipe (2026-08-28, life-nonlife)

## Symptom
Max points at an article and its tag line reads `Biology | Physics | Philosophy — no status file (stalled)`, or workflow.json
says `preview_deployed_waiting_max_schedule_approval` but the article is stuck because of nothing a single worker "forgot to
do." The real root cause is usually a VERSION-HASH DIVORCE: the state files disagree on which version/hash is the
shippable one.

## The invariant to check first
Compute the SHA-256 of the ACTUAL on-disk files and compare against every state file's claimed hash:

```bash
ssh mini 'cd ~/Desktop/Projects/social-poster/data/article-workspace/articles/<slug>/ && sha256sum article-vN.md article-medium.md'
ssh mini 'cd .../<slug>/ && diff -q article-v8.md article-medium.md'   # empty output => export source frozen at v8
```

Then read three keys:
- `version.json` → `version`, `articleFile`, `articleHash` / `articleSha256`
- `workflow.json` → `articleFile`, `articleSha256`
- `article-medium.md` (≠ `article-vN.md`) → the EXPORT SOURCE the gates (`medium-structure-gate.py`, exporter) run on

## The divorce pattern that was wrong (worked example)
| Source | Claimed hash | What it actually was |
|---|---|---|
| version.json | version 9, articleFile article-v9.md, articleHash 6b675551 | correct — that IS the on-disk v9 |
| workflow.json | articleSha256 62748e55 | an OLD Jul-23 hash, matches no current file |
| article-medium.md | f1524591 | === article-v8.md content (v8, never advanced to v9) |
| version.json previewDeployed | f1524591 | the v8 export that was deployed |
| live page meta | 6b675551 | current v9 |

So the 9.5 rating was carried across a hash change (stale, unbacked), and `article-medium.md` never advanced to v9 —
meaning ANY re-export would push v8. The live page can serve the newest vN meta hash while the export source is still old.

## Consequences to state in the report
- The "passed_adversarial_gate" / 9.5 rating in version.json is UNBACKED if `evals/rating-vN.json` references a hash
  that is neither the current article-vN.md nor article-medium.md. Check the `articleHash` field inside the eval JSON.
- The adversarial gate (`medium-adversarial-gate.py`) FAILS with "no GPT-5.6 high scorecard found" if no
  `evals/gpt56-rating-vN.json` exists for the exact file. A claude/Opus `rating-vN.json` is NOT an adversarial pass.
- Gate on the EXPORT SOURCE (`article-medium.md`), but review the LATEST `article-vN.md`. When they diverge, the gate
  result for the "reviewed" file ≠ the gate result for the file that would actually ship.
- Fix path: sync `article-medium.md` to the final `article-vN.md` (`cp article-vN.md article-medium.md`), then re-run
  structure + craft + face gates on THAT file, produce a real GPT-5.6 scorecard for the exact hash, then re-export.

## Transfer / verify gotchas that bit during the diagnosis
1. **scp remote brace expansion FAILS.** `scp mini:'~/.../{a,b,c}'` → "No such file or directory" (the remote shell doesn't
   expand braces in the scp v1 remote path). Use tar-over-ssh instead:
   ```bash
   ssh mini 'cd <dir> && tar czf - article-vN.md article-medium.md evals/rating-vN.json' | tar xzf - -C /tmp/<local>/
   ```
2. **facecount.swift takes a DIRECTORY, not a single file.** Running `/tmp/facecount assets/hero-overlay.jpg` prints
   NOTHING (it does `contentsOfDirectory` on the arg and exits 1). It prints `<filename>\t<faceCount>` per jpg in a dir.
   To check a single image, copy it into a temp dir: `mkdir -p /tmp/fch && cp assets/hero-overlay.jpg /tmp/fch/ && /tmp/facecount /tmp/fch/`.
   Build it first: `swiftc -O <skill>/scripts/facecount.swift -o /tmp/facecount`.
3. **Hero referenced by site-absolute path breaks the face gate.** If the article references the hero as
   `/medium/<slug>/hero-overlay.jpg` (site-absolute) instead of `assets/hero-overlay.jpg`, `medium-image-face-gate.py`
   FAILs with "referenced image file missing" even though every actual image is face-free (0 faces). Reference the hero
   as `assets/hero-overlay.jpg` so the gate can resolve it against the package dir. (All-0-face here was real — verified
   via facecount on every frame + hero, not eyeballed.)

## Where everything lives
The package + assets can exist ONLY on the mini. `find /path -maxdepth 6 -iname "*slug*"` on the mini locates it;
hosted preview at `maxpetrusenko.com/nextjs/public/medium/<slug>/` on the mini.
