# Absorbed skill: codebase-inspection

Use the GitHub Operations umbrella for repository inspection requests as well as GitHub API actions. The original narrow skill focused on measuring repository size and language composition with `pygount`.

## Trigger

Use when the user asks for LOC, language breakdown, code-vs-comment ratios, repository size/composition, or "how big is this repo?".

## Preferred pygount workflow

```bash
cd /path/to/repo
pygount --format=summary \
  --folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,.eggs,*.egg-info" \
  .
```

Always exclude dependency/build directories; otherwise `pygount` can crawl vendored trees and appear to hang.

Common exclusion presets:

```bash
# Python
--folders-to-skip=".git,venv,.venv,__pycache__,.cache,dist,build,.tox,.eggs,.mypy_cache"

# JS/TS
--folders-to-skip=".git,node_modules,dist,build,.next,.cache,.turbo,coverage"
```

## Notes

- Markdown generally appears as comments, not code.
- JSON code counts may be conservative; use `wc -l` for exact raw line counts when needed.
- For large monorepos, use `--suffix=py,ts,tsx` or other targeted suffixes.
