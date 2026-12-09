#!/bin/bash
# Builds one base repo per task with branches condA/condB/condC (each a commit off the same base).
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"; R="$E/../repo"   # clone of the audit branch (has tag + HEAD)
TAG=pre-agent-text-audit-2026-12-07
mkdir -p "$E/base"
for T in humanizer explainer-visuals frontend-design; do
  B="$E/base/$T"; [ -d "$B/.git" ] && continue
  mkdir -p "$B" && cd "$B" && git init -q -b base
  git config user.email a@b.c; git config user.name audit
  cp "$E/AGENTS.eval.md" AGENTS.md
  [ -d "$E/fixtures/$T" ] && cp "$E/fixtures/$T"/* . 2>/dev/null || true
  git add -A && git commit -qm base
  # A: original skill from tag (full dir)
  git checkout -q -b condA base; mkdir -p .claude/skills
  git -C "$R" archive "$TAG" "skills/$T" | tar -x -C "$B" --strip-components=1 -C "$B" 2>/dev/null || true
  mkdir -p ".claude/skills/$T"; (cd "$R" && git archive "$TAG" "skills/$T") | tar -x -C .claude/skills --strip-components=1
  rm -rf "$B/$T" 2>/dev/null || true
  git add -A && git commit -qm "cond A: full original skill"
  # B: post-prune domain-only = SKILL.md only
  git checkout -q -b condB base; mkdir -p ".claude/skills/$T"
  (cd "$R" && git show "HEAD:skills/$T/SKILL.md") > ".claude/skills/$T/SKILL.md"
  git add -A && git commit -qm "cond B: SKILL.md only"
  # C: no skill
  git checkout -q -b condC base; git commit -q --allow-empty -m "cond C: no skill"
  git checkout -q base
done
