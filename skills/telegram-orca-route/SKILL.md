---
name: telegram-orca-route
description: Route task requests from Max on Telegram through claude -p prompt refinement and an Orca claude worker on the mini. Use for any Telegram message asking to build, fix, research, run, check or change something. Not for chit-chat or status questions.
---

# Telegram to Orca route

When Max sends a task request on Telegram:

1. Run, with his raw message as the single argument (quote it):
   `~/.hermes/scripts/telegram_orca_route.sh "<raw message>"`
2. The script refines the message with `claude -p` (Claude Max subscription, ANTHROPIC_API_KEY unset), starts an Orca claude worker, sends Max the short refined prompt plus the Orca run id on Telegram, and later sends the worker_done result itself (detached waiter).
3. Do not do the work yourself, do not rewrite the prompt, do not poll. Reply to Max with one line: run id and that the worker result will follow.
4. If the script exits non-zero, tell Max what failed (refine or worker start). Details in `~/.agent-fleet/state/telegram-orca-route/runs/<id>/`.

Answer directly (no route): greetings, chit-chat, status questions about Hermes or running jobs.

Rules: never put credentials in the message or spec; the script is read-only by default via the refiner prompt. Workers run in `~/Projects` (Orca folder project, Claude-trusted).
