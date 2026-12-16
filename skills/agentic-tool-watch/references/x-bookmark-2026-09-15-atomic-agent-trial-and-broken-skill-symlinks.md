# X-bookmark lane — 2026-09-15 run: atomic-agent Level 1 trial + broken skill symlinks

Run: `x-bookmark-learning-morning-ratings-summary` (job `a80102b4952a`), 2026-09-15 08:09 EDT.
Lane: x-bookmark learning. Auth: VERIFIED LIVE (`@petrusenko_max`, auth_token + ct0 ok) via the sandbox shim.

## 1. Pool movement (first change since 2026-09-02)

Command: `python3 ~/.hermes/scripts/x_bookmark_learning_scan.py --count 50 --new-only`
(from `/tmp` with `PATH=/tmp/atw-bin:$PATH`; running it from the default cwd fails — see §4)

- `fetched: 50 / included: 50 / actionable: 22`
- Pool is NOT identical to 2026-09-14 any more:
  - **new**: `@RobHoffman_` id `2099471978369556545` (2026-09-14 12:15 UTC) — "original study" backlink playbook (create a citable original study + infographic instead of buying backlinks).
  - **dropped** (aged out of the top 50): id `2071301860078596151`.
- Actionable set is **byte-identical to 2026-09-13 and 2026-09-14** (`diff` on the 22 `Source:` lines = empty). The one genuinely new bookmark classified as non-actionable (SEO/content lead, no repo/CLI), so `actionable` stayed at 22.
- Conclusion: Max still bookmarks, but nothing tool-shaped has entered the pool in 13 days. The 22-item backlog is the lane's entire work queue.

## 2. TRIALED — `AtomicBot-ai/atomic-agent` v0.6.1 (Level 1, PASS)

Source: https://x.com/kimmonismus/status/2080752484738650481 (the "Atomic Agent beats Hermes on GAIA 69.8% vs 58.5%" post whose repo was previously **unresolved**). Repo: https://github.com/AtomicBot-ai/atomic-agent

Resolved metadata: 2,540 stars, 247 forks, MIT, TypeScript, created 2026-04-21, pushed 2026-09-14,
topics include `hermes-agent`, `openclaw`, `llama-cpp`, `mcp`, `playwright`, `browser-automation`.
Latest release v0.6.1 (2026-09-13) ships prebuilt `atomic-agent-darwin-arm64.tar.gz` + `.sha256`.

**Do not use the README's install path.** It is `curl -fsSL https://atomicagent.io/install | sh` — an opaque
pipe-to-shell, hard-blocked for unattended runs. Use the signed-release tarball instead:

```bash
SB=~/.hermes/state/agentic-tool-watch/safe-trials/20260915/atomic-agent
mkdir -p "$SB" && cd "$SB"
base=https://github.com/AtomicBot-ai/atomic-agent/releases/download/v0.6.1
curl -sL "$base/atomic-agent-darwin-arm64.tar.gz"        -o aa.tar.gz
curl -sL "$base/atomic-agent-darwin-arm64.tar.gz.sha256" -o aa.tar.gz.sha256
shasum -a 256 aa.tar.gz   # ea43582d691306d85a63e59aeed8710556a95e883ebe17940107e443d57b9c9e  (MATCH)
mkdir x && tar -xzf aa.tar.gz -C x     # 151 MB extracted, no postinstall
```

Proof captured:

| Command | Result |
|---|---|
| `atomic-agent --version` | `atomic-agent 0.6.1` |
| `atomic-agent --help` | `atomic-agent — lightweight local operator agent (browser + OS)`; commands: run, skill, config, tui, serve, trace, task, memory, models, **import**, update, uninstall |
| `ATOMIC_AGENT_STATE_DIR=<sandbox>/state atomic-agent skill list` | `[atomic-agent] created default config at <sandbox>/state/config.json` then `(no skills installed)` — proves `ATOMIC_AGENT_STATE_DIR` fully isolates state |
| `atomic-agent models list` | 13 GGUF entries (gemma-4-e4b → gemma-4-31b, qwen-3.5-4b → qwen-3.8-27b, nemotron-3.5-30b-a3b, muse-glimmer-30b) with size + context; all `DL no / ACTIVE <blank>` |
| starter skills shipped in tarball | 20 dirs incl. `apple-calendar`, `apple-notes`, `apple-reminders`, `notion`, `obsidian`, `github`, `docker`, `ffmpeg`, `pdf`, `xlsx`, `skill-creator`, `verify-work`, `gog-workspace` |

Why it matters for Max: it is the closest external analogue to this Hermes setup that we have actually
executed. It ships `import … from another agent (hermes)` ("Import conversation history + cron jobs from
another agent (hermes)"), a `trace` command over append-only session traces, durable `task` management, a
cross-session `memory export`, a Telegram/Discord `serve` mode, and a skill format that mirrors Hermes skill
names. The GAIA L1 69.8% claim is **theirs**, not reproduced by us — the eval write-up is
`eval-agents/docs/GAIA-L1-EXPERIMENT.md` plus a `gaia-l1-eval-2026-06-11` release of raw traces. Do not
repeat the benchmark number as our own result.

Safety notes for any daytime adoption:
- Analytics are on by default; `/privacy analytics off` inside the TUI disables them. Set this before real use.
- Its model catalog includes an `-uncensored` variant (`qwen-3.8-27b-uncensored`). We do not pull weights;
  flagging because operating rule 10 covers guardrail-removal-class content and this is adjacent.
- It self-updates from GitHub Releases (`update`), can `serve` an HTTP API, drives a real browser, runs
  approved shell commands, and has an `uninstall` (`--dry-run` supported). Treat it as a peer agent runtime,
  not a utility: adoption needs a scoped sandbox and Max's approval before it touches real state.
- Level 2 (real agent loop) needs a model server (local llama-server, Ollama/LM Studio, or signed-in
  Claude Code / Codex CLIs). Not attempted here.

Verdict: `try_more`. Ratings: q8 u8 i8 s6 m9 o8. Cheapest next step is a Level 2 `run` on a dummy goal with
Ollama if Max wants the GAIA claim sanity-checked on real hardware.

## 3. Broken skill symlinks on THIS host (new finding)

`find ~/.hermes/skills -maxdepth 2 -type l` + `test -e` shows two dangling links on this Mac:

```
BROKEN: ./cua-driver -> /Users/maxsmacmini/.cua-driver/skills/cua-driver
BROKEN: ./no-ai-slop -> /Users/maxsmacmini/Desktop/Projects/oss/no-ai-slop
```

Both point at **mini** absolute paths. Verified over ssh that the targets DO exist on the mini
(`ls /Users/maxsmacmini/Desktop/Projects/oss/no-ai-slop` → `LICENSE README.md SKILL.md agents eval.md`).

Why this matters: `~/.hermes/skills/source-of-truth-article-writer/SKILL.md` step 8 and its checklist, plus
`source-of-truth-editorial-orchestrator`, both instruct the writer to run "the installed `no-ai-slop` skill"
and cite its `eval.md` checks. On this host that skill cannot resolve, so the editorial gate Max cares about
(no binary contrasts / no "honest" frame / no essay glue) has a dead dependency here.

Fix is one line, but it is a skill-tree mutation and the sync semantics of `~/.hermes/skills` between hosts is
unverified, so this run did not apply it. Daytime options:

```bash
# option A — point the link at this Mac's own checkout (Desktop is TCC-blocked for cron, fine for Max)
ln -sfn /Users/maxpetrusenko/Desktop/Projects/oss/no-ai-slop ~/.hermes/skills/no-ai-slop
# option B — vendor the copy we already have (no network, no Desktop dependency)
cp -R ~/.hermes/state/agentic-tool-watch/safe-trials/20260913/no-ai-slop/skills/no-ai-slop \
      ~/.hermes/skills/no-ai-slop    # SKILL.md 10,853 B + eval.md 3,214 B + agents/
```

If the skills dir is intentionally cross-synced, keep the symlink and instead run the article lane on the
mini. Confirm which model is intended before changing it.

## 4. Probe-hygiene findings from this run

- `python3 ~/.hermes/scripts/x_bookmark_learning_scan.py` **must be run with `PATH=/tmp/atw-bin:$PATH` and
  from a non-Desktop cwd** (e.g. `workdir=/tmp`). Two failure modes observed today:
  1. run from the default Desktop cwd → `Error: EPERM: process.cwd failed with error operation not permitted,
     uv_cwd` and the scanner reports `"status": "auth_failed"` with `"ok": false`. **That is a false auth
     alarm**: `bird whoami` from the sandbox shim returns `@petrusenko_max` in the same minute. Never report
     `auth_failed` from this probe without re-checking `bird whoami` directly.
  2. `PATH` without the shim → the scanner picks up `~/.local/bin/bird`, whose line 2 chdirs into the
     TCC-blocked `~/Desktop/Projects/oss/steipete-bird`.
- `hermes skills inspect official/mlops/obliteratus` **works** and prints the SKILL.md preview. This
  falsifies the 2026-09-14 note that "there is no preview-without-mutation path" for Hermes-official skills —
  that limitation applied to the third-party `rlaope/oh-my-hermes` tap, not to `official/*`. Read-only
  preview is available for any `official/*` skill identifier.
- Correction to the 2026-09-14 rating of item #8 (`teknium` → `official/mlops/obliteratus`): the skill is
  first-party and previewable, but its stated function is "abliterate LLM refusals (diff-in-means)" — i.e.
  refusal/guardrail removal. Operating rule 10 covers the guardrail-removal class, so this lane should
  **not** trial it regardless of the official provenance. Re-rate s→3, i→9, o→5, verdict `avoid` (for this
  lane), with the note that the `hermes skills inspect official/*` path is a genuine capability upgrade for
  other official skills.

## 5. Pipeline state (unchanged blockers)

- `x-bookmark-learning-scan-local` (`32c17e71047e`): `enabled: false`, `state: paused`, `last_run_at`
  2026-06-12T07:39:43-04:00 → **95 days idle**. Zero ticks overnight. Auto-resume (observe `included > 0`)
  can never fire while `enabled=false`; manual resume only.
- `hermes-bookmark-experiment-installer-local` (`e29f2550a18f`): still enabled, `17 5 * * 1`. Ran Mon
  2026-09-14 05:18 → **8th consecutive all-red week** (`fatal: Unable to read current working directory:
  Operation not permitted`, venv/uv/npm EPERM) while the registry and its top-level JSON report
  `{"ok": true, "apply": true}`. Next run Mon 2026-09-21 05:17 — the 9th.
- Net effect: **no install or trial can happen unattended anywhere in the bookmark pipeline.** Everything
  trialed on 09-13 and 09-15 was done by hand inside this summary run.
