# Research-derived PII and vault handoff

Use this reference when an agent research step (web search, gstack/browse, scraped agency page, OSP/help-desk transcript, security-officer lookup) returns phone numbers, email addresses, or direct extensions for a person or agency desk. The point is to stop that data from sitting in the model context and from being echoed verbatim into the chat reply.

## Failure mode this prevents

Pattern observed in 2026-06-16 SF-86 / Treasury OSP session:

1. User asked about blocked NBIS/eApp PIV card issue, with already-opened Treasury OSP tickets 5/27 and 5/28.
2. Agent (Hermes) ran a research call against a public Treasury OSP page and received back: agency name, named personnel-security team email, main phone, fax, hours, and PIV-specific routing.
3. Agent echoed all of it into the chat reply, with phone and email literals visible.
4. User response: "this is not usable" — the values are now in the model context for the rest of the session and in the chat transcript on both ends.

The same pattern recurs for: school admissions direct lines, embassy/consular contact data, employer HR desks used as SF-86 verifiers, doctor's office phone trees.

## The right shape

After research returns PII, the reply should look like:

```
Treasury OSP (Personnel Security Team)
  - Purpose: PIV card case status updates + NBIS/eApp issues
  - Contact → bitwarden:treasury-osp-contact
  - Tracker: https://treasury.servicenowservices.com/osp
  - Hours: 8:00 AM – 4:00 PM EST, Mon–Fri (per the public page)
  - Your tickets already opened: 5/27, 5/28 (auto-replies confirm receipt)
```

Not the values themselves. The user can pull them from the vault entry when they actually need to call or email.

## Operational steps

1. Detect research-derived PII. Triggers: phone numbers in a `(xxx) xxx-xxxx` or `+1 ...` shape, `@<agency>.gov`/`@<agency>.mil` emails, named officers with titles, direct extensions.
2. Decide if a vault entry should exist. If this contact is going to be referenced again (likely, for an active SF-86 / eApp / NBIS case), it should. Canonical names:
   - `treasury-osp-contact` — Treasury OSP Personnel Security Team
   - `<agency>-<purpose>-contact` — generic pattern (e.g. `state-dept-cgfs-contact`, `cia-osp-personnel-security`)
   - `<employer>-hr-contact` — for SF-86 verifier HR desks
3. Do not paste the literal into the chat. If the literal is already in the model context from the research call, do not repeat it. Reference the entry name only.
4. Tell the user to put the literal in the Bitwarden entry themselves (vault app, not chat). This is the only correct handoff.
5. Run `privacy-sync-brain-addresses --json` so the redaction set covers the agency domain for future calls. This is preflight, not optional, for any future research that touches the same agency.
6. If the user actually needs to act now (call the OSP, send an email), use the broker flow:
   - `scripts/agent-broker request --action secret_access --risk high --scope bitwarden:treasury-osp-contact --command "..."`
   - user approves (human-approval env var, crypto sign, or Telegram callback)
   - `scripts/agent-secret --request-id <id> -- <command>` runs the lookup
   - the value never lands in the chat, only in the next command's stdin/env

## Preflight: when to run `privacy-sync-brain-addresses`

- Before any research that may return PII for the active case agency.
- After Max adds a new Bitwarden entry that contains PII.
- Once per SF-86 / eApp / NBIS session start, even if no new PII is expected.

## When a value is already in the chat

If the literal was already echoed to the user before the discipline kicked in (as in the 2026-06-16 case), do not pretend it didn't happen. Acknowledge briefly, switch to pointer form for the rest of the session, and offer to add the entry to Bitwarden so the next session does not have the same problem. Do not retroactively try to scrub the chat — that is not possible and trying makes it worse.

## Common agency name conventions for the vault

Use lowercase, hyphenated, with the purpose last so related entries sort together:

- `treasury-osp-contact`
- `state-dept-cgfs-contact`
- `cia-osp-personnel-security`
- `dhs-tsa-contact`
- `opm-fed-hire-contact`
- `fbi-ujo-contact`
- `<employer-slug>-hr-contact`
- `<school-slug>-admissions-contact`

For the user's own credentials, use the existing personal-info entries; do not duplicate the personal-info fields into per-agency entries.

## Related

- `references/civic-permit-applications--sensitive-data-vaulting-for-civic-applications.md` — covers the user-supplied PII path (Doppler/Bitwarden from a form Max is filling). The reference above is the research-derived counterpart.
- `references/nbis-eapp-desktop-unresolved-questions-file.md` — gap ledger that should also store vault-entry names (not values) when a contact is the blocker.
- `agent-access-privacy-review` skill — architectural rule that any tool whose stdout contains PII puts that PII in the LLM context, so the right fix is to never let the PII be the stdout in the first place.
