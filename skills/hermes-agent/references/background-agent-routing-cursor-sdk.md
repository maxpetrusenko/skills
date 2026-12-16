# Background Agent Routing and Cursor SDK Notes

Session lesson from 2026-05-02: Max strongly prefers long investigations and implementation passes to run as background/remote agents with one self-contained prompt and a report file, keeping Telegram responsive. Foreground tool-by-tool work in the chat is a failure mode for this class of task.

## Trigger

Use this pattern when a task has any of:

- 5+ likely tool calls, live web research, SSH/remote inspection, or config edits plus verification.
- Work that can safely run on mini/workers instead of the Telegram parent session.
- User asks to “check how people do it”, “websearch approaches”, “do whatever you recommended”, or complains that the parent chat is blocked.
- Provider-safety or model-routing risk where background workers can use a safer provider than the parent session.

## Preferred pattern

1. Write a complete worker prompt to `/tmp/<task>_prompt.txt`.
2. The prompt must include:
   - goal and context;
   - allowed/not allowed actions;
   - exact report path under `~/.hermes/reports/`;
   - verification steps;
   - concise report schema.
3. Spawn with a tracked background process, preferably remote mini:

```bash
scp -q /tmp/<task>_prompt.txt mini:/tmp/<task>_prompt.txt
ssh -o BatchMode=yes -o ConnectTimeout=8 mini \
  'zsh -lc "hermes chat -q \"$(cat /tmp/<task>_prompt.txt)\" -Q --provider minimax -m MiniMax-M2.7 --toolsets terminal,file,browser,web,search,skills,session_search"'
```

If shell quoting is fragile, use a small Python runner copied to the remote host and start it with the terminal tool's `background=true` so Hermes tracks the process.

4. Parent Telegram turn should only return:
   - process/session id;
   - worker names;
   - report paths;
   - one-line scope/safety note.
5. Maintain a lightweight task board for concurrent threads so new prompts do not erase earlier asks. Each thread should have owner worker, report path, status, and next expected parent action.
6. On completion, fetch/read reports and synthesize per thread; do not re-do the worker’s whole inspection manually unless the report is missing or invalid.
7. If Max says “stop,” stop dispatching/executing immediately, list/poll tracked background processes, and wait for instruction instead of continuing the job yourself.

## Provider routing

- Prefer `--provider minimax -m MiniMax-M2.7` for Max's background research/X/social ops when it has smoke-tested on the host.
- Avoid `openai-codex/gpt-5.5` for long browser/social automation transcripts because of observed `cyber_policy` false positives.
- For codebase-heavy tasks, consider Claude Code/OpenCode/Cursor workers if installed and the repo task benefits from those tools.

## Cursor SDK / Cursor Agent findings

Cursor is a viable background-agent option for code work, not the default for X/social ops:

- `@cursor/sdk` is a TypeScript SDK with local, cloud, and self-hosted runtimes.
- Cursor Cloud Agents / former Background Agents run in isolated VMs, can survive caller disconnect, and can be dispatched via REST/API/SDK when repo access is GitHub/GitLab-backed.
- Cursor CLI supports `agent acp` (JSON-RPC over stdio) and headless `agent -p --force` style usage.
- Cloud agents need Cursor API key / team setup and cost controls; pin SDK version while public beta APIs shift.

Use Cursor SDK/cloud when:

- the task is repo/code-centric;
- work should survive caller disconnect;
- a PR/branch artifact is the output;
- the repo is available to Cursor Cloud or local runtime.

Do not default X/browser/social-public-write workflows to Cursor; keep those as Hermes background workers with deterministic executors and MiniMax drafting.

## Pitfalls

- Do not use `nohup`/manual shell background wrappers in a foreground terminal tool call; use tracked `background=true` or a remote runner so Hermes can poll and notify.
- Do not leave the parent turn blocked while a worker researches; the whole point is freeing the chat.
- Do not print secrets in worker reports. Check presence/length only.
- Do not let a worker run public-posting jobs as verification. Verify config with smoke tests and dry-runs.
