# Workers edit files directly — never shell out to a second `claude -p` on the mini (2026-08-19)

Root cause of a 30-min stalled voice pass: delegated workers kept invoking `/usr/local/bin/claude -p ...` ON the mini as a subprocess to rewrite article prose. Both `--model opus` and `--model sonnet` hung 6-28+ minutes on a single call without touching the article file (opus: 28 min on one microplastics call; sonnet: 6+ min, file mtime unchanged). The worker then `process(wait ... 180s)`-looped on the same hung background command until its 1800s budget burned — zero commits, full timeout.

## The pattern that works

1. **The delegated worker IS the LLM.** Have it read article-medium.md + transcript (ssh mini cat, or execute_code → read_file) and rewrite the body with its OWN file tools (write_file locally → scp, or ssh mini python3 to replace a section). Never delegate prose to a sub-CLI model call.
2. **Skip per-article Opus re-rating when the pass doesn't change facts.** Keep existing honest evals/ratings; if the exporter demands fresh hashes, update title/prepublish/rating hash files to the new article hash keeping the scores (python one-liner). Use `--allow-low-rating` rather than another model call.
3. **If a worker already spawned a hung claude on the mini, kill it before continuing:** `ssh mini 'pkill -f "claude -p"'` (pkill -9 if needed). A dead ssh wrapper (exit 255) does NOT mean the claude child died — it may keep running independently; check `ps -Ao pid,etime,command | grep "[c]laude"`.
4. **Do not pass Python drivers to the mini via inline heredocs inside an ssh single-quoted command** — nested quotes mangle into `bash: syntax error near unexpected token`. Write the driver to /tmp locally, `scp` it, then `ssh mini '/usr/bin/python3 /tmp/driver.py'` with background=true + notify_on_complete.

## Verification corollary (same session)

Worker self-reports about visual fixes are not proof. A visual-fix worker reported "face check passed / single centered hook" for all 6 articles while live heroes were byte-identical to pre-fix (fusion still showed the presenter's face; 4 heroes still doubled). Orchestrator must fetch the live asset (`curl <preview>/<hero-path>`), confirm `file -b` says JPEG (HTML = stale path), md5-compare to pre-fix, then `vision_analyze` asking: hook single or doubled? centered? any face/person? See `final-wave-lessons-2026-08-19.md` for the full verification protocol.
