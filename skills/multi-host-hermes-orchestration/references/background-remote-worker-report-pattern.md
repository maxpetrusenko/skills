# Background Remote Worker Report Pattern

Session lesson from 2026-05-02: Max explicitly corrected a foreground, tool-by-tool investigation in Telegram. Long digs should run as background/remote agent jobs with one self-contained prompt and a report file, so the parent Telegram thread remains usable.

## When to use

Use this pattern for:

- provider-safety/cyber-policy audits
- web research with X/Reddit/GitHub/browser sources
- fleet or cron investigation
- model/provider routing checks
- multi-step debugging that may take more than a couple of tool calls
- any task where Max says the foreground work is blocking chat

Do **not** use for tiny local checks where one command answers the question.

## Control-plane behavior

The parent Hermes session should:

1. Load relevant skills and formulate a complete worker prompt.
2. Start a background remote Hermes process on the correct host (usually mini) using a non-blocking tracked terminal process.
3. Give the worker exact permissions, mutation boundaries, verification requirements, and report path.
4. Return immediately with the process/session id and report path.
5. When the background process completes, fetch/read the report and synthesize the answer.

Do not keep Telegram blocked with foreground SSH commands and fragile quote-heavy one-liners when a worker can do the same investigation off-chat.

## Prompt contract

A good worker prompt includes:

- host-local context and paths
- exact goal and stop condition
- allowed and forbidden mutations
- provider/model preference if relevant, e.g. MiniMax instead of OpenAI Codex
- whether public/user-visible actions are forbidden
- where to write a report under `~/.hermes/reports/`
- required report sections
- instruction not to print secrets

## Launch pattern

When shell quoting is complex, write the prompt and a tiny runner script locally, copy them to the remote, then start the runner as a tracked background process.

```bash
cat > /tmp/worker_prompt.txt <<'EOF'
You are Hermes running on mini. Goal: ...
Allowed: read-only ...
Write report to /Users/maxsmacmini/.hermes/reports/<name>.md
EOF

cat > /tmp/run_worker.py <<'PY'
import pathlib, subprocess, sys
prompt = pathlib.Path('/tmp/worker_prompt.txt').read_text()
cmd = ['hermes','chat','-q',prompt,'-Q','--provider','minimax','-m','MiniMax-M2.7','--toolsets','terminal,file,browser,web,search,skills,session_search']
raise SystemExit(subprocess.call(cmd))
PY

scp /tmp/worker_prompt.txt /tmp/run_worker.py mini:/tmp/
# In Hermes, run this via terminal(background=true), not shell-level nohup/disown:
ssh -o BatchMode=yes -o ConnectTimeout=8 mini 'zsh -lc "python3 /tmp/run_worker.py"'
```

Hermes terminal tool may reject `nohup`/`disown`/shell-level background wrappers. Use the tool's native `background=true` tracking and poll or wait for completion.

## Parallel workers

For independent lanes, start multiple remote workers under one parent-tracked background process or separate background processes. Example: one worker patches a cron route while another researches Cursor SDK / agent-team routing. Require separate report files so one failure does not erase the other result.

## Verification

- Poll the tracked background process id, not Telegram chat state.
- Copy/read the report from the remote after completion.
- If the report is missing, read the worker log and summarize the failure.
- Update skills/references if the worker discovered a reusable pattern.

## Pitfalls

- Foreground SSH diagnostics with nested quotes are fragile and block the chat.
- A remote worker does not inherit parent conversation; pass all required context in the prompt.
- Do not let a worker perform public actions unless explicitly authorized; for X jobs, config/routing verification should not run the posting cron.
- Do not route long tool-heavy social/browser jobs through OpenAI Codex if MiniMax or another non-Codex provider is available and smoke-tested.
