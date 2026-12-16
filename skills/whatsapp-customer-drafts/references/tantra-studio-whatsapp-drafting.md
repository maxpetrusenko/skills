# Tantra Studio WhatsApp Drafting Notes

Captured from the 2026-05-01 skill-library review after a proposal-only WhatsApp customer-drafting task.

## Local context checked

Relevant files found during the session:

- `/Users/maxpetrusenko/Desktop/Projects/tantraStudio/src/agent.js`
- `/Users/maxpetrusenko/Desktop/Projects/tantraStudio/src/seed.js`
- `/Users/maxpetrusenko/Desktop/Projects/Tantra/Clients/`
- `/Users/maxpetrusenko/Desktop/Projects/Tantra/tantra-client-leads-summary.md`
- `/Users/maxpetrusenko/Desktop/Projects/manager/catalog/secrets.yml` for non-secret metadata naming only
- `/Users/maxpetrusenko/.hermes/manager/tools/TOOLS.md`, which notes `WhatsApp: wacli`

GBrain search for `WhatsApp customer drafting Tantra wacli` returned no results during the session.

## wacli discovery

`wacli` was installed at `/opt/homebrew/bin/wacli` on the checked machine.

Useful read-only context commands from `wacli --help`:

```bash
wacli chats list --query "<name-or-phone>" --json
wacli contacts search "<name-or-phone>" --json
wacli messages list --chat "<jid>" --limit 30 --json
wacli messages search "<query>" --chat "<jid>" --limit 50 --json
wacli messages context --id "<message-id>" --chat "<jid>" --before 10 --after 10 --json
```

Avoid by default:

- `wacli send` — outbound/user-visible.
- `wacli sync` / `wacli history` — mutate local state; only run with explicit scope.

## Source rules found in TantraStudio

From `src/agent.js` and `src/seed.js`:

- "You draft WhatsApp replies for Tantra Studio. The owner must confirm before sending."
- "Never send automatically. Drafts require confirmation."
- "Never reveal practitioner personal WhatsApp numbers."
- "Therapeutic, somatic, consent-led framing. Not escort."
- "Mirror language when obvious."
- "Do not push booking before intention, context, and timezone are clear."
- "Offer at most three booking options only when exact options are useful."
- Max site voice: short paragraphs, plain language, warm but not salesy, educate first then guide, no hype, no guru language, no certainty theater.
- Booking flow: ask intention/context/timezone before pushing booking unless the client already asked for exact times.
- Avoid bot phrases: "Hi there", "picking this up here", "clean availability", "clean options", "Closest options", "Pick a time", "I pulled".
- Do not number a list of slots unless the client explicitly asked for exact options.

## Style IDs observed

- `max-grounded`: warm, direct, plain, never salesy. Acknowledge first; ask intention/context before booking pressure; one clear next step.
- `soft-nervous`: validate nerves; mention consent, pace, and option to pause; calm/humble/spacious.
- `firm-boundary`: clear refusal without shame; do not share private numbers; state studio boundary and offer official path.
- `es-warm`: natural Spanish, warm, brief, grounded, no pressure.

## Fallback patterns worth preserving

General inquiry:

```text
Thanks for reaching out. I can help keep this simple. Tell me what you are looking for, your time zone, and any hard timing limits, and I will suggest the clearest next step.
```

Nervous first-timer:

```text
That makes sense. We can go slowly, talk first, and keep consent very clear. If you want, tell me what would help you feel safe for a first step.
```

Boundary/private number:

```text
I need to keep practitioner numbers private and keep booking in the studio thread. If you want, I can help find the official next step here.
```

Spanish warm:

```text
Claro, gracias por escribir. Lo podemos mantener simple por aquí: dime qué buscas, tu zona horaria y cualquier límite importante, y te digo el siguiente paso más claro.
```

## Recommended manager note from the session

If updating manager docs later, patch `/Users/maxpetrusenko/.hermes/manager/tools/TOOLS.md` under Messaging or the WhatsApp CLI bullet:

```text
WhatsApp customer replies are draft-only by default. Use `whatsapp-customer-drafts` before drafting customer/lead replies. Use `wacli` only for read-only context/style lookup: chats list, contacts search, messages list/search/context. Do not run `wacli send`, WhatsApp gateway sends, sync, or history refresh unless Max explicitly asks and confirms the scope. For Tantra leads, check TantraStudio/Tantra context before drafting.
```
