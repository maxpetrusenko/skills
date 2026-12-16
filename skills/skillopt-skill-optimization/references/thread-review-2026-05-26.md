# SkillOpt thread review — 2026-05-26

Sources reviewed:

- Garry Tan: https://x.com/garrytan/status/2059144022778896392
- Muratcan Koylan: https://x.com/koylanai/status/2059113412278227328
- Microsoft project page: https://microsoft.github.io/SkillOpt/
- Repo: https://github.com/microsoft/SkillOpt
- Paper: https://arxiv.org/abs/2605.23904
- AlphaSignal breakdown: https://alphasignalai.substack.com/p/the-third-way-to-adapt-a-frontier

## Garry's instruction

Garry's root tweet says agents can implement the SkillOpt idea in OpenClaw/Hermes Agent trivially by using `skillify` from GBrain with a link to the tweet.

Operational interpretation for Max's fleet:

1. Install the SkillOpt repo/tooling in an isolated host-local venv.
2. Add a Hermes skill that makes agents route SkillOpt/self-improving-skill requests to the right workflow.
3. Do not blindly run optimization without splits/verifiers; use GBrain `skillify` first to make the skill measurable/reachable/tested.

## Muratcan thread highlights

- Validation gate matters most: held-out set, strict improvement, ties rejected.
- Useful final skills often have only 1-4 accepted edits.
- Bounded edits are better than full rewrites; 4-8 edits per step is the practical range.
- Compact final skills win; median reported final skill was around 920 tokens.
- Skills transfer across harnesses; a Codex-trained skill transferred strongly into Claude Code on SpreadsheetBench.
- Frozen model + trained context is a practical, inspectable adaptation path.
- Verification is the bottleneck; open-ended work needs credible verifiers before SkillOpt is meaningful.
- Description/body mismatch matters in skill systems: router sees description; active agent sees body.
- Protected slow-state sections matter: fast edits must not overwrite slow lessons/voice/rules.

## AlphaSignal / repo caveats

- SkillOpt is research code, not a turnkey product.
- The repo is MIT-licensed Python 3.10+, version 0.1.0, no public releases at review time.
- The repo does not include benchmark datasets.
- Training requires train/selection/test splits and model credentials.
- Offline training can be token-expensive; deployment is cheap because only `best_skill.md` ships.
- Deployment target for Hermes-style agents is a skill-folder entry.

## Install decision

Installed on current reachable mini/maxiclaw host:

- Source: `~/.hermes/src/SkillOpt`
- Venv: `~/.hermes/venvs/skillopt`
- Wrappers: `~/.local/bin/skillopt-train`, `~/.local/bin/skillopt-eval`
- Hermes skill: `~/.hermes/skills/mlops-evaluation/skillopt-skill-optimization/SKILL.md`

Blocked fleet hosts at review time:

- `uniclaw`: SSH permission denied.
- `contabo` alias unresolved; `contabo-vmi3203669` reachable by DNS/known_hosts but SSH permission denied for tried users.
