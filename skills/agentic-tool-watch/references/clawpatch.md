# Clawpatch sandbox trial (2026-05-18/19)

Source signals:
- X launch/usage: https://x.com/steipete/status/2055364630709448970 and https://x.com/steipete/status/2055657966515155293
- Website/docs: https://clawpatch.ai/
- GitHub: https://github.com/openclaw/clawpatch
- npm: `clawpatch`

What it is:
- CLI code-review/fix-loop tool that maps a repo into semantic feature slices, reviews bounded context for bugs/quality issues, stores findings under `.clawpatch/`, and can run explicit fix/revalidate loops.
- Current provider path is local Codex CLI. Docs describe `fix` as not committing, pushing, opening PRs, or landing changes; worktree changes still require manual review.

Sandbox proof:
- Installed only under `~/.hermes/state/agentic-tool-watch/runs/20260518-2307/clawpatch-trial` with `npm install --ignore-scripts --no-audit --no-fund clawpatch@0.3.0`.
- `clawpatch --version` returned `0.3.0`.
- `clawpatch --help` printed commands: `init`, `map`, `status`, `review`, `report`, `show`, `next`, `triage`, `fix`, `revalidate`, `doctor`, `clean-locks`.
- Dummy repo trial under `.../clawpatch-dummy-repo` ran:
  - `clawpatch --root "$DUMMY" --state-dir "$DUMMY/.clawpatch" --no-input --plain init`
  - `clawpatch --root "$DUMMY" --state-dir "$DUMMY/.clawpatch" --no-input --plain map`
  - `clawpatch --root "$DUMMY" --state-dir "$DUMMY/.clawpatch" --no-input --plain status`
- Result: heuristic map completed with 4 features, 3 source files inventoried, `usedAgent=false`, no production repo touched.

Useful safe command shape:

```bash
SANDBOX="$HOME/.hermes/state/agentic-tool-watch/runs/<run>/clawpatch-trial"
mkdir -p "$SANDBOX"
cd "$SANDBOX"
npm init -y >/dev/null
npm install --ignore-scripts --no-audit --no-fund clawpatch@0.3.0
./node_modules/.bin/clawpatch --version
./node_modules/.bin/clawpatch --help
```

For a disposable repo mapping trial:

```bash
./node_modules/.bin/clawpatch \
  --root "$DUMMY_REPO" \
  --state-dir "$DUMMY_REPO/.clawpatch" \
  --no-input --plain init
./node_modules/.bin/clawpatch \
  --root "$DUMMY_REPO" \
  --state-dir "$DUMMY_REPO/.clawpatch" \
  --no-input --plain map
./node_modules/.bin/clawpatch \
  --root "$DUMMY_REPO" \
  --state-dir "$DUMMY_REPO/.clawpatch" \
  --no-input --plain status
```

Adoption posture:
- Keep/watch and try more on a disposable clone of a repo, not directly on production worktrees.
- `init`, `map`, `status`, and `report` are reasonable sandbox/read-only-ish trials; `review` invokes local Codex and may read/send bounded repo context to a model; `fix` mutates the worktree and must remain human-approved.
- Do not install globally unattended even though docs say `npm install -g`; use local sandbox/project install first.

Ratings from the trial:
- quality: 8/10 — coherent docs, clean help/version, map worked.
- usefulness_to_max: 8/10 — aligns with Max's code-review/bug-finding loops.
- installability: 8/10 — npm package, Node >=22, no observed postinstall, local install works.
- safety: 6/10 — review/fix can read code and mutate worktree; model/provider path needs explicit repo/data approval.
- momentum: 9/10 — v0.3.0 within days, 500+ GitHub stars, active X/operator chatter.
- overall: 7.8/10, verdict `try_more`.
