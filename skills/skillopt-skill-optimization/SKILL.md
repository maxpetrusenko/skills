---
name: skillopt-skill-optimization
description: |
  Use when optimizing Hermes/OpenClaw/Codex/Claude Code skill files using Microsoft SkillOpt-style text-space optimization: measured task splits, bounded edits, strict validation gates, protected slow-state, and deployable best_skill.md artifacts.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [skillopt, skills, evaluation, agent-skills, optimization, gbrain]
    related_skills: [skillify, hermes-agent-skill-authoring, test-driven-development]
---

# SkillOpt Skill Optimization

## Trigger

Use this when Max asks to install/use SkillOpt, train/optimize a `SKILL.md`, make skills self-improving, run gradient-descent-like optimization over markdown skills, or apply the Garry Tan / Muratcan Koylan thread about SkillOpt.

Primary sources:
- Garry Tan tweet: `https://x.com/garrytan/status/2059144022778896392`
- Muratcan Koylan thread: `https://x.com/koylanai/status/2059113412278227328`
- Paper: `https://arxiv.org/abs/2605.23904`
- Repo: `https://github.com/microsoft/SkillOpt`
- Project page: `https://microsoft.github.io/SkillOpt/`

## Core takeaways from the thread/paper

1. **Validation gate is the product.** Only accept a candidate skill if it strictly improves a held-out selection score. Reject ties. If most proposed edits are accepted, the loop is probably shipping slop.
2. **Bounded edits beat rewrites.** Treat diff size as the textual learning rate. Start around 4 edits per step, allow 4-8 only with evidence, and decay toward smaller patches.
3. **Compactness wins.** The useful deployed artifact is usually short/high-signal, roughly hundreds to low-thousands of tokens. Long skills should justify every section.
4. **Skills transfer across harnesses.** A trained markdown procedure can move between Hermes, OpenClaw, Codex/AGENTS.md, and Claude Code/CLAUDE.md if the skill is procedural rather than harness-specific.
5. **Frozen model + trained context is practical adaptation.** The model stays fixed; the optimized skill carries domain procedure at zero inference-time optimizer cost.
6. **Verifier quality is the bottleneck.** SkillOpt works when tasks can be scored: exact match, executable tests, checkers, or trusted graders. Open-ended writing/design/strategy need a separate verifier before optimization is meaningful.
7. **Router description and body are separate surfaces.** In Hermes, the description controls whether the skill loads; the body controls behavior after load. E2E routing tests catch disagreement.
8. **Protect slow state.** Keep durable principles/voice/safety invariants in protected sections that fast optimization patches cannot overwrite. Fast logs/results belong elsewhere.

## Installed local paths

On Max's current mini/maxiclaw host, SkillOpt is installed in an isolated venv, not inside the Hermes runtime:

```bash
SRC="$HOME/.hermes/src/SkillOpt"
VENV="$HOME/.hermes/venvs/skillopt"
~/.local/bin/skillopt-train --help
~/.local/bin/skillopt-eval --help
```

Wrapper scripts:

```bash
~/.hermes/scripts/skillopt_train.sh
~/.hermes/scripts/skillopt_eval.sh
```

Do not put API keys in skill files, manager docs, or prompts. Use host-local env/secrets only.

## When to run real SkillOpt training

Run only when all of these exist:

1. A task family worth optimizing.
2. `train/`, `val/`, and `test/` splits with enough examples.
3. A deterministic or trusted verifier/grader.
4. Baseline skill + baseline score.
5. A clear target harness: Hermes, OpenClaw, Codex, Claude Code, or generic AGENTS/CLAUDE.md.
6. Token/cost budget for offline training.

If any item is missing, do **skillify first**: create/repair the skill contract, deterministic scripts, tests, evals, resolver/routing checks, and `gbrain check-resolvable` coverage before spending tokens on optimization.

## Standard workflow

1. **Audit the target skill.** Load/read its current `SKILL.md`; check description/body consistency; identify slow-state sections that must not be auto-edited.
2. **Define the measurable task family.** Convert recurring failures into scored cases. Prefer executable tests, exact match, or rubric-graders with spot-checks.
3. **Create splits.** Use `train/items.json`, `val/items.json`, `test/items.json`. Never tune on the final test split.
4. **Run baseline.** Save current score and artifacts before edits.
5. **Run SkillOpt offline.** Use bounded edit budgets and strict validation gates. Keep accepted/rejected edit history.
6. **Review `best_skill.md`.** Merge only procedural, source-backed improvements into the production skill. Preserve YAML/frontmatter and Hermes trigger quality.
7. **Verify in the target runtime.** Run Hermes skill load/routing smoke tests and any project tests/evals.
8. **Deploy across agents.** For Hermes fleet, put the final skill under `~/.hermes/skills/` and let fleet skill sync propagate; verify readback on each reachable host.

## Example commands

```bash
# Install/update source + venv on a host
mkdir -p ~/.hermes/src ~/.hermes/venvs
git clone https://github.com/microsoft/SkillOpt.git ~/.hermes/src/SkillOpt || \
  git -C ~/.hermes/src/SkillOpt pull --ff-only
~/.hermes/hermes-agent/venv/bin/python -m venv ~/.hermes/venvs/skillopt
~/.hermes/venvs/skillopt/bin/python -m pip install -U pip setuptools wheel
~/.hermes/venvs/skillopt/bin/python -m pip install -e ~/.hermes/src/SkillOpt
~/.hermes/venvs/skillopt/bin/skillopt-train --help

# Minimal training shape; requires your own data split and credentials
skillopt-train \
  --config ~/.hermes/src/SkillOpt/configs/searchqa/default.yaml \
  --split_dir /path/to/searchqa_split \
  --optimizer_model gpt-5.5 \
  --target_model gpt-5.5 \
  --out_root /path/to/outputs

# Evaluate a deployable best skill
skillopt-eval \
  --config ~/.hermes/src/SkillOpt/configs/searchqa/default.yaml \
  --skill /path/to/outputs/my_run/best_skill.md \
  --split valid_unseen \
  --split_dir /path/to/searchqa_split
```

## Pitfalls

- The public repo does **not** ship datasets. Installation success is not training readiness.
- Do not run optional `[alfworld]`, `[qwen]`, or `[webui]` extras unless needed; they add heavier dependencies.
- Do not auto-overwrite production `SKILL.md` from `best_skill.md`. Review/merge; Hermes frontmatter, description, and trigger behavior matter.
- Do not optimize without a held-out gate. That is just expensive prompt churn.
- Do not let fast optimization edit identity, secrets policy, safety rules, or user preferences. Put those in protected slow-state sections and enforce with diff guards.
- Do not copy model credentials across hosts to “finish install.” Report which hosts lack credentials/access and ask for least-privilege permission if training must run there.

## Output format for future runs

Report:

- Target skill/path
- Data split path and verifier
- Baseline score
- Accepted edits vs rejected edits
- Validation/test deltas
- `best_skill.md` path
- Production merge diff
- Reachable hosts verified
- Blocked hosts/access caveats
