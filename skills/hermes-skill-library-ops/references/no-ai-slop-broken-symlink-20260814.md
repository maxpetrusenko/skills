# no-ai-slop broken symlink — 2026-08-14

## Symptom
- `no-ai-slop` listed in the available-skills index with description "Edit drafts into sharper, more human writing ... or detect AI-slop patterns without rewriting".
- `skill_view(name='no-ai-slop')` returned `{"success": false, "error": "Skill 'no-ai-slop' not found."}` with an `available_skills` array containing unrelated gstack skills only.

## Root cause
```bash
ls -la ~/.hermes/skills/ | grep -i slop
# lrwxrwxrwx  1 maxpetrusenko  staff  50 Jul 22 20:09 no-ai-slop -> /Users/maxsmacmini/Desktop/Projects/oss/no-ai-slop
```
The symlink target `/Users/maxsmacmini/...` is a path on the **remote Mac mini** (host `maxsmacmini`), which does not exist on the MacBook. `ls` on the link fails; skill_view treats it as missing.

## Resolution
```bash
find ~/.hermes/skills ~/Desktop/Projects -maxdepth 4 -iname "*ai-slop*" 2>/dev/null | head
# /Users/maxpetrusenko/Desktop/Projects/skills/skills/no-ai-slop   <- canonical local copy
```
Loaded `/Users/maxpetrusenko/Desktop/Projects/skills/skills/no-ai-slop/SKILL.md` directly. Companion files in the canonical dir:
- `SKILL.md` (10,544 bytes) — two jobs: Edit (default) and **Detect** (name each pattern, quote the line, give a short fix; do not rewrite, score, or claim AI authorship).
- `eval.md` (3,077 bytes) — post-edit checklist; for detect requests, answer pass/fail per pattern and name each pattern found with a quoted line.
- Also `README.md`, `LICENSE`, `agents/`, `.git` (it is a git repo).

## Lesson
A "Skill not found" from skill_view on this machine is a location problem until proven otherwise: check for stale symlinks in `~/.hermes/skills/` whose targets start with a remote host name (`maxsmacmini`, `maxiclaw`, `uniclaw`, `contabo`), then load the canonical copy from `~/Desktop/Projects/skills/skills/<name>/` or `~/Desktop/Projects/oss/<name>/`.
