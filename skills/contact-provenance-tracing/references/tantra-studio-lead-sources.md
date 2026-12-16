# Tantra Studio — where a lead's provenance actually lives

Instance map for `contact-provenance-tracing`. Everything here is read-only triage.

## Stores

| What | Where | Notes |
|---|---|---|
| Business WhatsApp store | `ssh mini` → `~/.wacli/wacli.db` (+ `session.db`, `store.db`) | Holds client AND practitioner threads |
| Non-business stores | main Mac `~/.wacli`, `~/.wacli-tantra` | Separate stores, often unauthenticated — check, don't assume |
| Agent logs | mini `~/.hermes/logs/wa-cli-loop.log`, `wa-cli-loop-pending.log`, `session-complete-reports.txt` | Per-message decision trail: INBOUND / INTENT / PENDING-OWNER / ESCALATE / LLM-REPLY sent |
| Lane state | mini `~/.hermes/evals/tantra-whatsapp/` | `cli-seen-v2.txt` (chat, msg id, status), `cli-failed-v2.txt`, `cli-routed-v1.txt`, `terminal-handoffs-v1.txt`, `archived-chats.txt`, `last-replies/<jid>` |
| Workflow state | mini `~/.hermes/evals/tantra-whatsapp/workflow-state/*.json` | One packet per handoff: client identity, city, timing, service, practitioner preference, stage, `current_practitioner_id`, `consented_practitioner_id` |
| Alerts | mini `~/.hermes/evals/tantra-whatsapp/operator-alerts/alerts.jsonl` | Transport/handoff failures that block a match |
| Roster | mini `~/.hermes/scripts/tantra-roster.json` | Practitioner id, name, gender, `jid`, `location`, `services`, `active`, plus `routing_policy` overrides and `ping_timeout_minutes` |
| Lane switch | mini `~/.hermes/wa-cli-loop.env` → `TANTRA_WORKFLOW_ADAPTER` | Empty/absent = live handoff lane off; client replies remain scripted text |
| App/CRM DB | prod host, `docker exec supabase-db psql -U postgres -d postgres`, schema `public` | `tantra_leads`, `tantra_clients`, `tantra_sessions`, `tantra_practitioners`, `tantra_threads`, `tantra_state`. Rows can be sparse or stale seeded data — an empty hit is a signal, not a bug |

## The ping pattern (what a real handoff looks like)

The router asks first, then sends details only on YES:

- `New lead 🙏 — are you available for a session? Reply YES or NO and I'll share the details.`
- on YES: `New lead for you 🙏 / Structured facts: … / Bounded transcript: …`
- client side gets the promise: “I'll match you with a practitioner”, “someone will reach out shortly”, “shared your contact info with the practitioner”

So the searchable handoff artifact is the practitioner-side ping in `wacli.db`; the client-side promise is not evidence. Find each practitioner's `jid` in `tantra-roster.json`, then query `messages where chat_jid like '<jid>%'`.

## Known break modes

- **Lane off, replies on.** Scripted/LLM client replies keep flowing while no practitioner ping is ever emitted — the client is told someone will reach out and nobody is pinged.
- **Roster capability gap.** Entries carry `services` such as `tantra_massage`, `solo`, `couples`, `lingam`, `online`. A request for a female practitioner for a couples session is unmatchable when every active female entry is tagged solo-only and the only couples-flagged entries are male or inactive. Report the gap and the unblock options instead of letting the agent promise a match.
- **Transport failures.** `operator-alerts/alerts.jsonl` carries `wacli_disconnected` / `wacli_doctor_failed` entries; a match can stall purely because the transport was down.

## Reporting

Answer in this order: who received it (or that nobody did) → the artifacts and their timestamps → the mechanical blocker → the one decision Max needs to make. Then the drafts, labeled by recipient, marked unsent.
