# Site delivery, nav, and gate lessons (tantraStudio)

Hard-won rules for shipping changes to the tantraStudio marketing site. Each rule
came from a real failure; the failure is named so the rule is not re-litigated.

## 1. Untracked files never deploy. Ever.

The site ships via CI on push to `main`. A page that exists only in the working
tree returns **404 in production indefinitely** — with no error anywhere.

`/sessions/shibari` and `/sessions/shibari-guide` sat at 404 for hours because
another agent built them and never committed. It looked like a broken deploy; it
was an uncommitted file.

Rule: before claiming any page is live, `git ls-files <path>` must return it, and
a live HTTP check must return 200. "The file exists on disk" is not evidence.

## 2. The nav is hardcoded into ~99 HTML files

There is no nav partial. A menu change is a scripted rewrite across
`site/**/*.html`, plus a count to prove it landed (files changed, replacements
made, leftover occurrences = 0).

**Pages carrying a variant nav will silently not match a string replace.** Adding
"Shibari teachings" updated 90 files; `sessions/shibari.html` had a different nav
variant and quietly kept 7 links pointing at `/sessions/*` routes that all 404'd.

Rule: after a nav rewrite, grep for the *link targets* you expect, and separately
check pages that were not touched. An untouched page is a suspect, not a pass.

## 3. validate-site.py checks the working tree; CI checks the committed tree

These differ whenever other agents have uncommitted files. Untracked
`site/onboarding/*` made the local gate fail on a chat-script check that CI would
never have seen.

Rule: run the gates inside a clean worktree based on `origin/main`, not in the
shared working tree. A local gate failure may be someone else's uncommitted work.

## 4. Commit via a clean worktree, never by staging the shared tree

This repo routinely carries dozens of uncommitted files from concurrent sessions.

Rule: `git worktree add --detach <tmp> origin/main`, then copy in only your files,
or re-run your own edit script against the clean tree. That keeps other agents'
work out of your commit and out of the deploy.

## 5. A full disk truncates ffmpeg output silently

An encode can "succeed" into a corrupt file. A disk-full vp9 run left
`prim.webm` at exactly 7,340,032 bytes, `duration=N/A`, and
"File ended prematurely" — while `ls -lh` showed a plausible-looking 7.0M.

Rule: verify every encoded asset with a decode pass, not existence or size:

```sh
ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 FILE
ffmpeg  -v error -i FILE -f null -     # silent = clean
```

Check free space before encoding; heavy media belongs on the 4TB mini, not the
control-plane Mac.

## 6. Local preview: no clean-URL rewriting

`python3 -m http.server` does not resolve `/sessions/shibari` to
`sessions/shibari.html`. Request the `.html` path or you get the server's own 404.

## 7. Screenshots when the browser helper fails

When the `browser_exec` helper will not initialize, the CLI still works from the
terminal and is the way to verify CSS/render changes you cannot otherwise see:

```sh
browser-use --session sbv open "http://127.0.0.1:8099/path.html"
browser-use --session sbv eval "(() => { const v=document.getElementById('video'); return JSON.stringify({readyState:v.readyState, paused:v.paused}); })()"
browser-use --session sbv screenshot /tmp/shot.png
```

A still cannot prove a video is playing. Check `readyState` and `paused` on the
element, and `currentSrc` to confirm which source actually loaded.

## 8. Verify delegated workers' output yourself

Worker self-reports are confident and sometimes wrong. Children produced alt text
describing a macramé wall hanging as "coiled rope" and shipped the same hero image
across six articles.

Rule: on return, check the artifacts — parse the JSON-LD, count the `<h1>`s, check
hero-image uniqueness, and confirm image URLs return 200. Fix inaccuracies before
wiring anything into the live site.

## 9. Dark practice pages = dark-article.css

Practice/session pages (`lingam-healing`, `yoni-healing`, `tantra-for-women`,
`shibari`) load `assets/dark-article.css`, which owns `#bgwrap` / `#video` /
`#scrim` / `#grain` and the dark tokens. They do **not** load `site.css`, and
`dark-article.css` defines no layout classes (`.wrap`, `.btn`, `.section`).

To darken a page built on `site.css`, load both (dark last) and add an override
block redefining the light tokens (`--ink-2`, `--card`, `--muted-dark`,
`--line-dark`, `--shadow-lg`) plus `.btn` styles copied from a real dark page.
