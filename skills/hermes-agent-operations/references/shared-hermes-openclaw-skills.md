# Shared Hermes/OpenClaw skills on Max's machine

Session-derived field note from installing the `captcha-defensive-research` skill for both Hermes and OpenClaw.

## Canonical shared source

Use a real directory under:

```bash
/Users/maxpetrusenko/.agents/skills/<skill-name>/SKILL.md
```

Do not make `/Users/maxpetrusenko/.openclaw/skills/<skill-name>` the canonical source. On this machine, `/Users/maxpetrusenko/.openclaw/skills` is a symlink farm pointing at `../../.agents/skills/<name>`, and many existing targets are broken. OpenClaw separately scans `/Users/maxpetrusenko/.agents/skills` directly, so a real directory there is the clean shared source.

## Hermes visibility

Hermes can load the shared source by adding the external skill root:

```yaml
skills:
  external_dirs:
    - /Users/maxpetrusenko/.agents/skills
```

On this machine, also adding a compatibility symlink under Hermes' normal skill tree made current tooling discovery more reliable:

```bash
mkdir -p /Users/maxpetrusenko/.hermes/skills/security
ln -s /Users/maxpetrusenko/.agents/skills/<skill-name> \
  /Users/maxpetrusenko/.hermes/skills/security/<skill-name>
```

Verification options:

```bash
hermes skills list | grep -i '<skill-name-or-prefix>'
python3 - <<'PY'
import os
p='/Users/maxpetrusenko/.hermes/skills/security/<skill-name>'
print(os.path.realpath(p))
PY
```

Caveat: `hermes skills inspect <local-external-skill>` may fail to resolve even when `skills list` shows the skill enabled and `skill_view` can load it. Treat `skills list`, `skill_view`, and actual session reload behavior as better verification for local/external skills.

## OpenClaw visibility

OpenClaw directly sees `/Users/maxpetrusenko/.agents/skills`.

Verify with:

```bash
openclaw --no-color skills info <skill-name>
```

Expected shape:

```text
<emoji> <skill-name> ✓ Ready
Path: ~/.agents/skills/<skill-name>/SKILL.md
```

## Compatible SKILL.md shape

Minimum frontmatter that works for both:

```yaml
---
name: <skill-name>
description: Use when <trigger>. <short behavior summary>.
version: 1.0.0
author: Max / Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [tag-one, tag-two]
    related_skills: []
  openclaw:
    emoji: "🛠️"
---
```

Then use a class-level body: overview, triggers, workflow/procedure, verification, pitfalls, and references/scripts as needed.

## Safety lesson from awesome-captcha

Some repositories are reference indexes, not installable tools. Inspect first:

```bash
git clone --depth 1 <repo> "$tmp/repo"
find "$tmp/repo" -maxdepth 3 -name SKILL.md -o -name install.sh -o -name README.md -o -name package.json
```

For dual-use/security-adjacent indexes, do not blindly ingest every section as action guidance. Build a defensive skill, filter unsafe links into references, and state refusal boundaries in the SKILL.md.
