---
name: government-onboarding
description: Federal / state / local government employee or contractor onboarding — PIV badges, eApp/NBIS, AVD/VPN, security clearances, payroll, trainings, benefits. Use when Max is mid-onboarding, hits a "contact security" / "contact HR" / "who is my supervisor" / "where is my laptop" dead-end, or needs to find the right door inside a government org. Covers US federal default; the same shape applies to most state/local agencies and to contractors under those agencies.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [government, onboarding, PIV, security, eApp, NBIS, federal, treasury, federal-hr]
---

# Government Onboarding

Use this class-level skill when Max (or another user) is mid-onboarding into a government role and is hitting friction: PIV card, security clearance questions, equipment/laptop not arriving, training assignments, payroll/benefits forms, supervisor routing, or "the phone rep said to contact X" without explaining who X is.

## Core principle: ownership is split across 4–5 distinct offices

Government onboarding is not a single help desk. Each item has a different owner and the contact paths look superficially similar (everyone is on `agency.gov` and uses the same bad phone tree). Do not assume "IT" or "HR" owns everything — they usually don't.

The four doors, in priority order for new-hire blockers:

1. **Personnel Security (the "security" door)** — owns PIV card issuance, badge appointments, clearance adjudication, background-investigation status. They are NOT the IT help desk and they do NOT issue equipment. If the phone rep said "contact security," they mean this office. They usually have a separate email and a ticketing portal (e.g. ServiceNow OSP Tracker).
2. **IT / Common Services Center (CSC)** — owns the laptop, mobile device, AVD/VPN credentials, account provisioning, help-desk phone number. They are NOT security and cannot speed up PIV. They will hand you back to security if you ask.
3. **HR / New-Hire Processing** — owns USA Staffing / onboarding portal forms (SF-61, OF-306, I-9, SF-181, SF-256), benefits, payroll, EOD (Entry on Duty) approval, timekeeper assignment. They do NOT own equipment or PIV.
4. **Direct supervisor** — owns nothing operationally but is the only one who can file escalations, sign off on supervisor-required tickets (e.g. AVD reactivation), and pull levers 1–3 will not pull on their own. For supervisors of engineers, "everyday contact" is often a delegate, not the supervisor themselves.

A fifth door sometimes appears: **orientation host** (often a contractor or admin specialist). They are useful for general "where do I find X" questions but they do not own any of the above.

## First-move checklist for a new-hire blocker

Run these in order. Each one either resolves the issue or hands you to the right next door.

1. **Search the onboarding email corpus for the specific item.** Subject lines and CC fields almost always name the right owner (e.g. "Welcome to Treasury – Remote Access and Equipment Setup" → named IT contact). See `references/finding-the-right-email.md` for the canonical subject patterns and how to parse each one.
2. **Identify the official onboarding record.** A "P4P ENTRY NOTIFICATION" or equivalent provisioning email contains: position, GS grade, org, supervisor, timekeeper, address on file, employee ID, equipment list. This is the canonical source for "who is my supervisor" and "what's the official shipping address." See `references/finding-the-right-email.md` step 2.
3. **Map the user's blocker to one of the four doors.** PIV/security/badge → door 1. Mac/laptop/AVD/phone/account → door 2. Forms/payroll/benefits → door 3. Escalation → door 4.
4. **Find the right contact inside that door.** The provisioning email's CC list often includes office contacts, timekeeper, and supervisor. The orientation follow-up email names the HR contact. The "Welcome to Treasury"-style email names the IT contact. The "Thank you for contacting the Personnel Security Team" auto-reply names the security contact.
5. **Open an actual ticket / send an actual email with the right subject line.** Phone reps default to "submit a ticket." Do it; phone reps also default to wrong-door routing.
6. **Track open items in a per-agency file on Desktop.** Use a stable filename per agency (e.g. `treasury_onboarding_open_items.txt`) so it survives between sessions. Max has a standing rule: when blocked by missing data on a live government form, create an unresolved-questions file on Desktop.

## Pitfalls

- **"Contact security" from a phone rep almost always means the Personnel Security office, not the agency's security operations center (SOC).** SOC handles network/IR; Personnel Security handles PIV. Use the right one.
- **Equipment ships AFTER PIV on purpose.** PIV is required to bootstrap the laptop into the agency's MDM. If the laptop arrives first, do not unbox. The email from the IT contact will explicitly say this.
- **Onboarding emails land in spam regularly.** Peers in onboarding group chats (iMessage, Signal, Teams) regularly report "I found it in spam." Check Gmail and iCloud spam folders, not just the inbox.
- **A "Reply All" orientation blast is a real address book.** The CC list is the contact map. Pull it once and you have the supervisor, timekeeper, office contact, and HR contact without further searching.
- **USA Staffing deadlines are not flexible.** Onboarding forms (SF-61, OF-306 17B, I-9, SF-181, SF-256) are usually due by 3pm ET on orientation day. Missing them delays the first paycheck.
- **Help-desk phone numbers are not the same as the security office.** Treasury's "Help Desk" handles AVD Temporary Access Passes (8h). Treasury's "Personnel Security" handles PIV. Different phone numbers.
- **Do not draft and send federal email from a non-canonical account.** If drafting for the user, default to "user drafts in their official mailbox" — the agency's mail relay may strip DKIM/SPF on third-party sends and the recipient's spam filter will eat it.

## Verification checklist before reporting a follow-up plan

- [ ] Blocker mapped to one of the four doors (security / IT / HR / supervisor).
- [ ] Named contact + email + phone + hours located for that door.
- [ ] Official provisioning record found (P4P / equivalent) so the user's employee ID, supervisor, timekeeper, and address on file are correct.
- [ ] Concrete next-3-moves checklist in the user's voice (not "consider reaching out to").
- [ ] Open items file written to Desktop with the agency's name in the filename.
- [ ] PII (full address, phone, employee ID, SSN) redacted in the final chat reply; the Desktop file has the full version.

## When NOT to use

- The user is in private-sector onboarding — the four-door structure is mostly the same but the named doors and tooling differ. Ask before assuming.
- The user has an existing fully-provisioned account and is asking a single ad-hoc question (e.g. "how do I file a travel voucher") — that's not onboarding, route to the appropriate functional skill.
- The user wants to fight a bad onboarding decision (e.g. wrong GS grade, denied clearance) — that's a grievance/appeal workflow, not onboarding, and needs a different skill.

## Absorbed / related

- This skill is the durable home for the Treasury-specific contacts surfaced in Max's June 2026 onboarding: the named individuals, the OSP/security email, the CSC IT contact, the orientation host, the timekeeper, and the address-on-file. Those details are kept in the per-agency Desktop file, not duplicated here, because they change and the Desktop file is the canonical "current state" for the user.
