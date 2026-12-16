# Finding the right email and the right contact inside a government onboarding thread

When Max asks "who do I follow up with for PIV / equipment / training / supervisor," the answer is almost always already in his email. This is the procedure for extracting it cleanly.

## Step 1: find the official welcome / equipment / provisioning email

Government agencies send a small set of canonical emails during onboarding, and the subjects are recognizable. Search the local Mail.app (see `apple/apple-macos-automation/references/mail-app-readonly-recipe.md` if you need the recipe).

Look for, in priority order:

| Subject pattern (typical) | Owner it names | What it contains |
|---|---|---|
| "Welcome to <Agency> – Remote Access and Equipment Setup" | IT / Common Services Center (CSC) | Named IT contact, help-desk number, AVD instructions, shipping-address ask |
| "P4P ENTRY NOTIFICATION: <request-id> – <name> – <org>" or "P4P Entry. Welcome to <Agency> from <Office>" | HR / provisioning | Position, GS grade, org, supervisor, timekeeper, address on file, employee ID, equipment list |
| "Follow-Up from New Employee Orientation Session – <date>" | HR specialist | List of required USA Staffing forms with due dates, HR help-desk contact |
| "Day 0: What to Know Before Your First Day" | Day-0 / pre-orientation POC | Zoom link, schedule, the actual day-of contact name |
| "Thank you for contacting the Personnel Security Team" | Personnel Security (OSP / Personnel Security) | Auto-reply with security contact, OSP tracker URL, NBIS helpline, hours |
| "Fingerprint enrollment for <name>" | Security | Indicates background-investigation / PIV enrollment is in flight |
| "Approval to EOD [<name>, …]" | HR | Final entry-on-duty approval — confirms start date is locked |

The first one in this list (equipment setup) is the highest-yield single email: it usually names the IT contact and includes the help-desk number. The second (P4P) is the highest-yield for "who is my supervisor" questions.

## Step 2: parse the P4P entry notification for the canonical record

P4P notifications are big and have a `text/plain` body (or HTML) with the structured personnel record. Pull these fields:

- **Name, Position Title, Pay Plan, Grade, Appointment Type** — confirm what was hired
- **Organization, Program Office, Sub-Office, Org Code** — the org chart path; useful when asking "who else is on my team"
- **Supervisor** — official supervisor name; do not trust iMessage chatter over this
- **Timekeeper** — needed for payroll questions, not for PIV/equipment
- **Office Contact / Other Contact** — often the day-to-day admin, may be the person to ask before the supervisor
- **Building Location, Floor, Room/Desk Number** — if it says `OFFSITE/REMOTE`, that explains the AVD-first workflow
- **Provisioning Required** — what equipment is on order; the comments field often says e.g. "Max will be provisioned a macbook and will require AVD access while awaiting shipment of the PIV and IT equipment"
- **Address** — the shipping address on file. **Always confirm with Reply All** before assuming it is current.
- **Employee ID** — include in every follow-up email; it speeds up lookups

## Step 3: read the equipment-setup email for the IT + help-desk contacts

This email is the single best source for IT routing. It will say:

- The named IT specialist handling your equipment (often a first-name / title / phone / email block at the bottom)
- The Treasury / agency help-desk phone number (for AVD Temporary Access Passes if you have no PIV yet)
- A line like "Reply All to confirm your shipping address"
- A line like "Once you have both your MacBook and PIV card in hand, please Reply All to schedule setup"
- A line about not unboxing early if the laptop arrives first

If the email's named IT contact doesn't reply within 2 business days, loop in the supervisor (named in step 2).

## Step 4: read the orientation follow-up for HR + the orientation host

The HR follow-up email from the orientation specialist lists the USA Staffing tasks (SF-61, OF-306 17B, I-9, SF-181, SF-256) and the due date. The signature block at the bottom is the named HR contact. They are the right path for:

- A missing form
- A rejected form (e.g. eApp corrections, SF-85P review)
- Benefits / health plan questions
- Paycheck / timecard questions

## Step 5: read the "Thank you for contacting the Personnel Security Team" auto-reply for security routing

The auto-reply is the canonical source for the Personnel Security office's contact info. It typically contains:

- The security email
- The security phone (with hours)
- The OSP tracker URL (a ServiceNow portal)
- A separate NBIS / eApp helpline for system issues
- A separate "Report Something" link for SEAD3 reportable activities

The auto-reply fires every time you email them. If you already have one in the inbox, you don't need to email again to ask for the contact — just read it.

## Pitfalls

- **The "P4P Entry. Welcome to <Agency> from <Office>!" email is from the FOIA office, not the security office.** The subject says "Welcome" but it's a compliance email. Don't confuse it with the security welcome.
- **Provisioning records are immutable once the EOD approval is sent.** If the address is wrong, you need to Reply All to the IT equipment email and ask for a correction; the P4P record won't update on its own.
- **Auto-replies from security come back FAST.** If you don't get one within an hour, your email didn't reach the team. Check the recipient address against the auto-reply you have on file.
- **Equipment setup emails often have a one-liner at the bottom like "AI-generated content may be incorrect"** — government orgs are using AI to draft these. The named contact at the bottom is still the real human to contact.
- **The "Day 0" pre-orientation email often has the wrong Zoom link** (peers report this regularly in onboarding group chats). If the link is dead, the actual answer is usually in the orientation follow-up, not in a re-sent Day 0 email.
- **The supervisor named in the P4P record is not necessarily the day-to-day contact.** Engineers often report to a manager who delegates to a tech lead. Ask the P4P-named supervisor directly: "Who should I treat as my everyday contact for [thing]?"
- **Do not echo PII (employee ID, full address, phone, SSN, DOB) back in the chat reply.** Truncate to last 4 where possible. The full version belongs in the per-agency Desktop file (e.g. `treasury_onboarding_open_items.txt`).

## Quick reference: subject → door

| Email subject contains | Door |
|---|---|
| PIV, badge, security, fingerprint, clearance | Door 1 — Personnel Security |
| Equipment Setup, Remote Access, AVD, TAP, MacBook, iPhone, LAN account | Door 2 — IT / CSC |
| USA Staffing, SF-61, OF-306, I-9, SF-181, SF-256, Benefits, EOD | Door 3 — HR |
| Supervisor name, escalation, ticket-required | Door 4 — Direct supervisor |
| Orientation, Day 0, follow-up, Q&A | Door 5 — Orientation host (or delegate to doors 1–4) |
