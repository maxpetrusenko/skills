# Client Project Status / Scope-Pressure WhatsApp Replies

Session-derived pattern from SoundVista / Adrian Romero design-parity discussion.

## Trigger

Use when a client asks for progress, estimates, blockers, remaining time, design parity, or scope/budget status inside WhatsApp.

## What to gather before drafting

1. WhatsApp context:
   - Find the chat and recent thread.
   - Search for the client/project terms and the quoted complaint.
   - If Max asks to check current communication and local DB is stale, a bounded `wacli sync --once --idle-exit 8s --timeout 30s` is acceptable; do not use follow mode or send.

2. Local project evidence:
   - Locate likely project by recent folders, client name, company name, or SOW/invoice docs.
   - Check SOW/pilot hours/milestone language.
   - Check current route/file/design evidence, git status/log, and QA/parity notes.
   - Separate verified facts from estimates.

3. Relationship context:
   - What did Max already promise?
   - What is the emotional temperature?
   - Does the client need accountability, a plan, or a budget boundary?

## Reply structure

Keep the draft WhatsApp-native. No corporate essay, but answer every direct question.

1. Acknowledge the issue without defensiveness.
2. Answer remaining-time estimate with budget context.
3. State source-of-truth / workflow honestly.
4. Name real blockers/risks without sounding like excuses.
5. Give one immediate next action and priority.
6. Avoid overpromising full parity inside remaining pilot hours if evidence says otherwise.

## Useful wording

- "I agree the inconsistencies need to be tightened, and I don’t want to be defensive about it."
- "I’m around X hours into the Y-hour pilot scope, so there are roughly Z included hours left."
- "In that remaining time, I can focus on the highest-impact gaps."
- "If the goal is strict full visual parity across all screens/components/states, I don’t want to claim that can be fully completed inside the remaining pilot hours."
- "The latest Figma should be treated as the source of truth."
- "The main blocker is visual parity QA itself: making sure every route is compared against the correct latest Figma source, including spacing, states, responsive behavior, and screenshot proof."

## Pitfalls

- Do not hide behind vague "I’ll check" if local evidence can produce a grounded answer.
- Do not claim strict Figma/component/state parity unless verified route-by-route.
- Do not mention internal file paths in the client-facing draft unless the client asked for technical detail.
- Do not expose secrets found in chat history, e.g. shared passwords or credentials.
- Avoid a defensive contract argument. Scope/budget boundaries should be calm and factual.
