---
name: imessage-orca-route
description: Route task requests from Max on iMessage (BlueBubbles) through claude -p prompt refinement and an Orca worker on the chosen model (default Antigravity gemini-4-neon on pro; falls back to claude on mini). Use for any iMessage asking to build, fix, research, run, check or change something. Not for chit-chat or status questions.
---

# iMessage to Orca route

When Max sends a task request on iMessage:

1. Run with his raw message as the single argument (quote it):
   `~/.hermes/scripts/imessage_orca_route.sh "<raw message>"`
2. The script reads the chat's model (`/model`, default neon), refines the message with `claude -p`, starts an Orca worker (Antigravity gemini-4-<x> over ssh on pro; claude or codex on the mini), replies on iMessage with the run id, and later sends the worker_done result itself. If pro is unreachable it runs claude on the mini and prefixes replies with "pro offline -> claude".
3. `/model` shows the current model and options; `/model neon|carbon|hydrogen|claude|codex` sets it: `~/.hermes/scripts/imessage_orca_route.sh --model-cmd "/model carbon"`.
4. Do not do the work yourself, do not rewrite the prompt, do not poll. Reply with one line: run id and that the result will follow.
5. Non-zero exit: tell Max what failed. Details in `~/.agent-fleet/state/imessage-orca-route/runs/<id>/`.

Answer directly (no route): greetings, chit-chat, status questions.
