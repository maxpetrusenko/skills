# Skill name-collision & "is it actually wired" (2026-08-24)

Two skill-library lessons from a session that created and repaired a gate-controller skill,
plus the distribution-owned variant of the collision.

## Ambiguous skill name (name-collision)

`skill_view('<name>')` returning "Ambiguous skill name: N skills match across your local skills dir and external_dirs. Refusing to guess" means the SAME name exists at TWO paths. Seen with `no-ai-slop`:

- `~/.hermes/skills/content-publishing/no-ai-slop/SKILL.md` (a physical file I created under a category)
- `~/.agents/skills/no-ai-slop/SKILL.md` (a pre-existing symlink → the OSS copy)

They were different inodes. `skill_manage action=patch` also refuses to write to the ambiguous name. Resolve:

1. Confirm which copy is canonical. In the `no-ai-slop` case the three `no-ai-slop` entries were symlinks to ONE upstream OSS repo (`~/Desktop/Projects/oss/no-ai-slop`), so the OSS copy was canonical and my physical `content-publishing/no-ai-slop` was the duplicate.
2. Delete the physical duplicate: `rm -rf ~/.hermes/skills/content-publishing/no-ai-slop`.
3. If a flat symlink was broken (targeted a remote-host path like `/Users/maxsmacmini/...`), repoint it to the local canonical: `rm -f ~/.hermes/skills/no-ai-slop && ln -s ~/Desktop/Projects/oss/no-ai-slop ~/.hermes/skills/no-ai-slop`.
4. Re-run `skill_view('<name>')` to confirm only ONE resolves.

## Distribution-owned duplicates — both copies are legitimate

A collision can also be shipped that way: Hermes carries the same skill under two
categories (e.g. an optional security skill present as both
`~/.hermes/skills/security/<name>/SKILL.md` and
`~/.hermes/skills/red-teaming/<name>/SKILL.md`, mirroring
`hermes-agent/optional-skills/<category>/<name>`). Nothing is stale, so the delete
step above is WRONG here — removing one breaks the next distribution update and
buys nothing.

Handle it load-side, every time:

- `skill_view('<name>')` → refuses (ambiguous). Load `skill_view('<category>/<name>')`.
- If even the categorized load is refused, `read_file` the absolute
  `~/.hermes/skills/<category>/<name>/SKILL.md` — the content is what you need and
  the collision does not block reading.
- Same rule for `skill_manage`: address the target by categorized path, or pick a
  name that resolves uniquely.
- Touching a bundled/optional skill is off-limits anyway; report the collision in
  the reply rather than "fixing" the library.

## A rule documented in a skill that no agent can load is NOT wired

The `no-ai-slop` name was referenced by every skill in the pipeline ("the installed `no-ai-slop` skill") but pointed at a dead path (`~/.codex/skills/no-ai-slop`, or a flat `~/.hermes/skills/no-ai-slop -> ` remote-host symlink). So the gate was documented everywhere and enforced nowhere — the drafting agent's "load the gate" silently resolved to nothing.

When asked to "make sure X is wired" (Max's phrasing), do NOT trust that the reference strings exist anywhere. LOAD the skill (`skill_view`) and confirm it resolves (not "Skill not found", not "Ambiguous"). If it doesn't resolve, the durable fix is to create a real skill with that name that dispatches to the actual checks, and point the pipeline references at it. A rule only exists if an agent can load it.
