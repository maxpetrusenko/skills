# YouTube → Medium cron troubleshooting

Use this when a scheduled job must create exactly one YouTube-sourced Medium review package and stop at review.

## Selection gate

1. Read the runbook first if present, usually `docs/hermes/weekly-youtube-medium-article.md`.
2. Check the monitored playlist before any fallback source.
3. Extract YouTube IDs from existing article packages before selecting a source.
4. If every playlist item already has a package, do not regenerate it as a “new” article.
5. Only use liked videos as fallback when cron has a verified YouTube auth path.

## macOS Desktop/TCC read blocker

On max-mini style cron runs, macOS privacy controls can allow `stat`/`ls` and even new file writes under `~/Desktop/Projects/...` while blocking reads of existing files with `Operation not permitted`.

Probe pattern:

```bash
stat /Users/maxsmacmini/Desktop/Projects/social-poster/docs/hermes/weekly-youtube-medium-article.md
head -5 /Users/maxsmacmini/Desktop/Projects/social-poster/docs/hermes/weekly-youtube-medium-article.md
cp /Users/maxsmacmini/Desktop/Projects/social-poster/docs/hermes/weekly-youtube-medium-article.md /tmp/runbook.md
python3 - <<'PY'
from pathlib import Path
print(Path('/Users/maxsmacmini/Desktop/Projects/social-poster/docs/hermes/weekly-youtube-medium-article.md').read_text()[:200])
PY
```

If `stat` succeeds but reads fail, the fix is permissions, not article logic:

- grant Full Disk Access / Files and Folders to the Hermes cron/runtime process, or
- move/symlink the working repos to a path the runtime can read.

Write a blocker into the article workspace and stop. Do not invent the runbook contents.

## Liked videos fallback auth

`https://www.youtube.com/playlist?list=LL` requires usable YouTube auth. If `yt-dlp --cookies-from-browser chrome/brave` cannot decrypt browser cookies, report the auth blocker and stop unless the runbook names another allowed source.

Safe fix options:

- provide a dedicated cron-readable YouTube cookies file, or
- grant the runtime/keychain permissions needed for `yt-dlp --cookies-from-browser` to decrypt cookies.

Do not print cookie contents or secret values.
