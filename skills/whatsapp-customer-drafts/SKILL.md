---
name: whatsapp-customer-drafts
description: Use when drafting WhatsApp replies to customers, leads, or private-message contacts. Read WhatsApp context and business notes, produce a copy-ready draft, and treat all WhatsApp sends as forbidden unless a separate explicit send workflow is approved.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [whatsapp, customer-messaging, drafts, wacli, safety, sales, support]
    related_skills: [proactive-skill-creation, humanizer]
---

# WhatsApp Customer Drafts

## Overview

Use this skill to draft customer-facing WhatsApp replies from conversation history and business context without sending anything.

The core job is not "write a nice message." The job is: understand the relationship, read enough context, infer the next useful move, and produce a short WhatsApp-native draft that Max can copy, edit, or approve.

Default posture: draft-only. WhatsApp is external and relationship-sensitive. Never send, schedule, broadcast, or automate outbound WhatsApp messages from this skill.

## When to Use

Use when Max asks for:

- a WhatsApp, WA, or `wacli` reply draft;
- a customer, client, lead, booking, support, sales, or follow-up message;
- a Tantra/Tantra Studio client reply;
- a boundary-setting reply for inappropriate/private-number requests;
- a rewrite of an existing WhatsApp message into Max's voice;
- a compact proposal for how to respond to a customer.

Do not use for:

- Telegram/Discord/Slack operational updates unless the message is customer-facing and WhatsApp-like;
- mass marketing or bulk broadcast campaigns;
- sending messages. If Max asks to actually send, stop and require a separately approved send workflow with exact recipient and exact text confirmation.

## Safety Rules

1. Draft only. Do not call `wacli send`.
2. Do not send via Hermes gateway, WhatsApp Business API, Meta Graph API, browser automation, or any other outbound channel.
3. Treat "reply to them" as "draft a reply" unless Max explicitly says to send and a future approved send skill exists.
4. Do not refresh/sync/history-backfill WhatsApp state unless Max explicitly asks; those commands mutate local state.
5. Avoid exposing private numbers, secrets, personal contact details, or internal notes in the draft.
6. Never invent prices, booking slots, medical/legal claims, guarantees, or personal facts. If missing, ask for the smallest clarification or draft with a placeholder.
7. For boundary/inappropriate requests, be kind and firm. Do not shame, flirt, argue, or escalate tone.

## wacli Context Commands

Use these for context. Keep commands read-only unless Max explicitly asks to check current communication and the local DB is stale.

Safety rule for parsing WhatsApp CLI output: do not pipe `wacli` JSON directly into `python`, `node`, shell interpreters, or any other interpreter. Save JSON to a private temp file (`mktemp`, `chmod 600`), then run a separate parser that only reads that file, parses JSON as data, prints only the specific fields needed, redacts secrets/long strings, and deletes the temp file. Never execute content from WhatsApp JSON. Ask before any command that adds/removes group participants, sends messages, reads creds/session files, or otherwise modifies WhatsApp state. See `references/wacli-safe-json-and-group-writes.md` for the exact safe parsing pattern and owner-only group bot policy.

When Max says "WhatsApp," "WA," "whatsup," or names a WhatsApp group, do not stop at Hermes `send_message(action='list')` or generic gateway target discovery. Those only show Hermes messaging targets and can miss the local WhatsApp CLI. Probe/use `wacli` directly for read-only context before saying WhatsApp is unavailable.

For Hermes-as-a-WhatsApp-agent setup, test-group routing, Baileys pairing, and gateway verification, see `references/hermes-whatsapp-agent-bridge.md`. Treat that as an ops/setup lane, not a customer-draft lane: keep group execution sender-gated, use the dedicated agent number identity, and verify in an isolated test group before touching real groups.

```bash
# List chats by name/phone/topic fragment.
wacli chats list --query "<name-or-phone-fragment>" --limit 20 --json

wacli contacts search "<name-or-phone-fragment>" --json
wacli messages list --chat "<chat-jid>" --limit 30 --json
wacli messages search "<query>" --chat "<chat-jid>" --limit 50 --json
wacli messages context --id "<message-id>" --chat "<chat-jid>" --before 10 --after 10 --json

# Show one chat; --jid is required.
wacli chats show --jid "<chat-jid>" --json

# Bounded refresh when Max asks to check current communication and recent messages are missing.
# Do not use --follow for drafting work.
wacli sync --once --idle-exit 8s --timeout 30s
```

If multiple chats match, choose the safest likely one from names, recent messages, and project context. Ask Max only when ambiguity changes the recipient or risk.

When Max says the lead is "not in contacts" or "texted yesterday" and an initial contact/name search misses, do not stop at `contacts search` or stale `chats list`. Run a bounded recent sync, then inspect recent messages by date and topic:

```bash
wacli sync --once --idle-exit 20s --timeout 90s
wacli messages list --after YYYY-MM-DD --limit 200 --json \
  | jq -r '.data.messages[]? | [.Timestamp,.ChatName,.ChatJID,.SenderJID,(.Text//.DisplayText//"")] | @tsv'
wacli messages search "<name-or-topic>" --limit 80 --json
```

Unknown WhatsApp leads may appear only as `@lid` chats after sync, with a display name like "Paul" but no contact/phone entry. Search message text (`massage`, `tantra`, `available`) and the recent date window, not just contact names.

## Workflow

1. Identify the customer/chat.
   - Extract name, phone fragment, topic, project, or quoted message from Max's ask.
   - Search chats/contacts/messages if needed.

2. Read conversation context.
   - Pull the latest 20-50 messages or targeted context around the relevant message.
   - Note who said what, latest unanswered ask, emotional temperature, and language.

3. Read business context.
   - Search relevant project notes, manager brain, GBrain, and local app docs when the customer belongs to a known project.
   - For Tantra/Tantra Studio, use the reference file in this skill plus current project files before drafting.

4. Classify the response type.
   - New lead / inquiry.
   - Booking logistics.
   - Follow-up after silence.
   - Pricing or scope question.
   - Nervous first-timer / reassurance.
   - Language mirroring.
   - Boundary / private-number / inappropriate request.
   - Support issue / apology / status update.
   - Client project status / scope-pressure / estimate response.
   - B2B technical lead / automation discovery / ERP-reporting opportunity.

5. For B2B technical leads, sell the next step, not the whole implementation.
   - Keep WhatsApp short: viability + hidden risk + small MVP + sample materials + call.
   - For AI/ERP/reporting leads, frame the real work as trusted numbers, KPI definitions, access, and validation; avoid making the AI layer sound like the hard part.
   - Do not dump a full technical questionnaire unless Max asks for a proposal/email. WhatsApp should move the lead to a discovery call and material request.
   - See `references/b2b-technical-lead-whatsapp.md` for the Russian SAP B1 KPI lead pattern.

6. For client project status or scope-pressure replies, ground the draft before writing.
   - Inspect the local project/SOW/invoice/docs when available.
   - Check prior WhatsApp promises and budget/hour language.
   - State verified hours/scope clearly, but do not weaponize the contract.
   - Distinguish "meaningful progress in remaining included time" from "strict full parity/completion," especially for design QA.
   - Answer each client bullet directly: estimate, source of truth, blockers.
   - See `references/client-project-status-whatsapp.md` for the session-derived pattern.

6. Draft the reply.
   - WhatsApp-native: short, human, easy to copy.
   - Lead with acknowledgement.
   - One useful next step.
   - No long preamble, no markdown, no corporate varnish.
   - Match the customer's language when obvious.
   - Preserve paragraph breaks for longer scope/budget/client-project replies; one-block WhatsApp copy makes even good content feel heavy and harder to send.

7. Check the draft.
   - Would Max plausibly send this?
   - Is it grounded in known facts?
   - Is it too pushy, salesy, guru-ish, clinical, or robotic?
   - Does it avoid unsupported promises and private details?
   - Is it clearly draft-only?

8. Return compactly.
   - If Max asks for “just the copy paste text,” “copy paste,” “just text,” or similar, return only the exact message body with no `Draft:` label, no checks line, no explanation, and no surrounding markdown fence.
   - Default shape when he has not requested copy-paste-only:

```text
Draft:
<copy-ready message>

Checks: draft-only, no send.
```

   - Add a one-line note only when it helps Max decide:

```text
Intent: gentle follow-up without pushing booking.
```

## Voice Guidelines

Prefer:

- simple sentences;
- warm but not syrupy;
- direct but not abrupt;
- concrete next step;
- no long preamble, no markdown, no corporate varnish;
- match the customer's language when obvious;
- preserve paragraph breaks for longer scope/budget/client-project replies; one-block WhatsApp copy makes even good content feel heavy and harder to send.

### Russian WhatsApp client-outreach style

When drafting Russian WhatsApp messages for Max to send to a lead/client, default to short, conversational copy. If Max asks for "на ты", use informal `ты` consistently and keep the draft noticeably shorter than an email-style version. For early-stage client capture, optimize for a call plus one concrete pre-call ask, not a long discovery checklist. A good shape is: "посмотрел — можно сделать" → simple first-phase framing → ask for current report/Excel/KPI list → say scope/timeline/cost follows after that.

Avoid:

- "Hi there" unless Max/customer uses it;
- "picking this up here";
- "clean availability" / "clean options";
- "Closest options";
- "Pick a time" as a pushy command;
- "I pulled";
- hype, guru language, over-certainty, fake intimacy;
- numbered slot lists unless exact options were requested.

## Tantra / Somatic Context

For Tantra Studio or adjacent somatic/embodiment customer replies:

- use warm, grounded, plain language;
- educate first, then guide;
- keep it consent-led and non-clinical;
- never frame as escort or sexual services;
- ask intention/context/timezone before booking pressure unless the client already asked for exact times;
- validate nerves and mention pace/consent/ability to pause for first-timers;
- never share practitioner personal WhatsApp numbers;
- keep booking and logistics in the official studio channel;
- for massage/tantra booking leads, move toward a teammate or generated studio booking link after collecting the minimum useful details: date/time window, solo/couple, practitioner preference, broad intention, and location when relevant;
- use `app.tantrastudio.app` as an authenticated studio backend, not a generic public calendar page. Public booking is via generated offer links shaped like `/book?id=<offer-id>&token=<public-token>` or practitioner `bookingUrl`s when present;
- if Max wants the lightest reply, prefer delay apology + Ubud team handoff + one missing detail over a heavy intake form.

See `references/tantra-studio-whatsapp-drafting.md` for source notes and local file paths.
See `references/tantra-massage-booking-funnel.md` for the reviewed WhatsApp reply patterns and booking handoff funnel.
See `references/bali-local-legal-refusal.md` for local Indonesian/Balinese lead refusal drafts grounded in Bali legal/permit risk and non-sexual boundary framing.

## Client Project Status / Scope-Pressure Context

When a client asks about progress, remaining time, blockers, design parity, or milestone scope, use the same draft-only safety posture but spend extra effort grounding the answer in project evidence. Read local SOWs/invoices/docs, git history/status, QA/parity notes, and prior WhatsApp promises before drafting. The best reply acknowledges the concern, answers each question directly, gives a bounded estimate, and avoids overpromising strict completion inside a remaining pilot budget.

See `references/client-project-status-whatsapp.md` for a reusable pattern and wording.

## Boundary Draft Pattern

For private-number, escort, sexualized, or inappropriate framing:

```text
I need to keep practitioner numbers private and keep booking in the studio thread. If you'd like, I can help with the official next step here.
```

Adjust gently to context, but preserve the boundary.

## Automated Draft Loops (manager `wa-*-loop.sh`)

The manager scripts that generate reply drafts call DeepSeek directly, and their
model is pinned in the payload as `deepseek-flash` (= DeepSeek V4.1-Flash since
2026-09-10; `deepseek-v4-flash`, `deepseek-v4-flash-vision-exp`, `deepseek-chat`
and `deepseek-reasoner` are retired aliases that still resolve to it, and
`deepseek-v4-pro` is retired 2026-09-14).

That model is a REASONING model: reasoning tokens are billed and counted against
`max_tokens`. A cap set anywhere near the desired reply length silently returns
`finish_reason=length` with truncated — sometimes completely empty — `content`,
and the loop's parser turns empty content into an empty draft, i.e. no reply at
all. Measured on the real draft payloads: `max_tokens: 300` → 1/3 empty + 2/3
truncated (an independent run saw 7/8 empty); `max_tokens: 1500` → 0/3 empty, all
`finish_reason=stop`. Keep the cap generous and, when a draft comes back empty,
check `finish_reason` and `usage.completion_tokens_details.reasoning_tokens`
before blaming the prompt or the persona. Full routing map:
`manager/brain/shared/ops/model-registry.md`.

## Common Pitfalls

0. Expecting `wacli` to create a visible draft. This local CLI exposes read/send/sync commands, not a safe "type draft into WhatsApp desktop" action. For desktop handoff, put the draft on the macOS clipboard with `pbcopy` and tell Max it is ready to paste.
1. Over-answering a blocked-command question. If Max asks what was blocked, do not paste the full command unless he explicitly asks for it. First explain the actual blocker in one sentence (usually Hermes approval/consent guard vs `wacli` itself), then give the smallest next action. Full shell only belongs in a separate "if you want to run it manually" section.
2. Treating a one-off approval denial as permanent. If Max explicitly grants access after a blocked `wacli` read, rerun the same bounded read path once and continue; do not invent alternate UI workarounds before checking whether the new consent cleared the guard.
3. Losing paragraph breaks in copy-ready drafts. Max checks WhatsApp legibility; a good negotiation/customer draft becomes bad if returned as one dense block. Preserve short paragraphs exactly as the user should paste them.
2. Losing paragraph breaks in copy-ready drafts. Max checks WhatsApp legibility; a good negotiation/customer draft becomes bad if returned as one dense block. Preserve short paragraphs exactly as the user should paste them.
2. Sending instead of drafting. This skill never sends. Even a perfect draft can damage trust if sent without Max's approval.
2. Drafting from only Max's prompt when message history is available. Read the chat first.
3. Over-explaining the draft. Max usually needs the copy-ready message, not a mini essay about why it works.
4. Making the customer feel managed by a bot. WhatsApp should feel human, specific, and light.
5. Pushing booking too soon. If intention/context/timezone are missing, ask for them before offering slots.
6. Using canned customer-success tone. Avoid corporate reassurance mush.
7. Treating Tantra as generic sales. Keep the somatic/consent boundary and avoid both clinical and guru language.

## Verification Checklist

- [ ] Relevant WhatsApp/chat/customer context was checked when available.
- [ ] Project/business context was checked for known projects.
- [ ] No outbound send command/API/browser action was used.
- [ ] Draft is copy-ready and concise.
- [ ] Draft contains only known facts or clear placeholders.
- [ ] Tone matches the customer and Max's likely voice.
- [ ] Sensitive/private details are not exposed.
- [ ] Final response says draft-only/no send when risk is non-trivial.
