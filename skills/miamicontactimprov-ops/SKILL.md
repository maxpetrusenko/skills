---
name: miamicontactimprov-ops
description: Use when working on Max's Contact Improv teaching business.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [contact-improv, outreach, luma, whatsapp, venue-onboarding, miami]
    category: client-projects
    related_skills: [miamicontactimprov-site, whatsapp-gateway-operations, docx, practitioner-invite-onboarding]
---

# Miami Contact Improv — teaching business ops

## Overview

Max teaches Contact Improv in South Florida: a weekly jam, a Fundamentals series, and classes hosted at partner venues. This skill is the operational side of that business — the outreach sender and its ledger, the numbers behind "how many invites, how many signed up", what promo assets actually exist, and the onboarding pack a venue asks for when it hosts him. The public website itself is `miamicontactimprov-site`.

## When to use

- counting invites sent or registrations, per day or per wave;
- running, resuming, pausing, or unblocking the CI sender;
- a venue, studio, or partner asks for a bio, a class description, photos or video;
- questions about terms: guarantee, split, minimum participants, cancellation notice;
- checking which promo assets exist and are usable;
- "what did <dancer/venue/partner> last say, and are they still on for it?" — see
  `references/inbound-dm-queries.md`;
- rewriting a Luma event description or the site's class copy for an upcoming series.

## Orientation

- `~/Desktop/CI/` is the working root. It is NOT a git repo and it holds real contact data: never push it, never copy it off the machine, never paste contacts into a message.
- Numbered workstream folders (`01-plan`, `03-messages`, `05-crm`, `10-creatives`) plus one folder per venue/partner holding the onboarding pack.
- Sends: `03-messages/ledger/sent-<YYYY-MM-DD>.jsonl`, one row per attempt with a `lane` (`new`, `wave`, `reinvite`, `followup`, `thankyou`, `group`), recipient, and `ok`. `sent-log.md` is a human summary and can lag the JSONL — the JSONL is the truth.
- Sender state: `scripts/sender/state/state-<date>.json`. `counts` is the real send total. `done` also records SKIPS, so `len(done)` overstates sends — read `counts`.
- `STOP` at the CI root halts the sender before its next send. It is kill evidence: record its timestamp before removing it, and remove it only after the transport is verified live and the trigger is fixed.
- Luma: `scripts/luma` (`events`, `check`, `coupons`, `guests`) drives Max's own browser login from the Keychain; no Luma Plus needed.
- The sender itself runs on the **main Mac** (`~/Desktop/CI/scripts/sender/`) from the WhatsApp account in that host's `~/.wacli`; the mini's `~/.wacli*` stores belong to the Tantra/9666 side. When asked whether the invites are running "on pro" or why WA looks logged out, check `wacli auth status` on the host that owns the lane instead of reasoning from the last failure you saw.
- Copy that already exists, reuse it instead of writing new: `~/Desktop/Projects/miamicontactimprov/site/about.html` (bio), `site/fundamentals/index.html` (class description), `site/assets/` (logo, og image).
- Inbound conversation, commitments, and "what did they say" live in `~/.wacli/wacli.db` on the lane's host. The ledger only records outbound sends; the 0-byte `messages.db` / `store.db` beside it are decoys. Query recipe: `references/inbound-dm-queries.md`.
- Upcoming events, with slugs: `python3 scripts/luma events` from the CI root (prints `start_utc, slug, event_id, name`). Resolve the next date from that list before quoting one.

## Promo copy: what the class actually sells

Every class is **90 minutes of guided instruction plus a 30-minute facilitated jam**, and the jam
is the honest hook — that is where experienced dancers show up. Write promo around "you will dance
with people who know what they are doing", not around memories of a particular evening.

- **Never invent attendance evidence.** "Strong dancers showed up at the end" as a remembered
  one-off reads as a fluke and is unfalsifiable; "the class ends in an open jam with experienced
  dancers" is the same draw and is structurally true every week.
- **A guest's role is a fact you take, not one you infer.** "Demo guest" and "guest teacher" are
  different claims with different copy: a demo is a peer showing material inside Max's class, a
  guest teacher leads the session. Never upgrade a collaborator to faculty on your own, and never
  demote one Max has promoted — when Max says someone is leading, write the class around them,
  including how Max appears in the room (dancing alongside, not co-teaching). The dancers Max works
  with are collaborators; the role changes per event, so ask or take it from Max's message.
- **A guest's stated focus is a scheduling decision before it is a copy edit.** When a partner says
  the *next* class will lean floorwork/levels, raise it against the series' existing material
  rather than silently renaming a numbered class — then, once Max confirms the role and the theme,
  rewrite the whole session framing (title, opening paragraph, topics, bring-list) instead of
  editing the noun and leaving demo language around a class that is now taught.
- **The scheduled broadcast is the real deadline, and it is a third artefact.** Event copy lives
  in three places that ship independently: the ticketing platform, the site, and the sender's
  message template. The sender fires on its own cron window (the group lane caps at 5 groups plus
  25 new per day), so a copy change that lands after the morning window replays the old text for
  another full day. Check the next send window and the current template body before promising
  anything, and report which of the three are still staged.
- Keep the practical sections (what to bring, consent guidelines, price, venue, times) intact when
  rewriting; change the "About" narrative only.

## Counting invites vs registrations

1. Sends per day per lane from the ledger; report `ok:false` rows separately — a skip is not a send.
2. Registrations from Luma (`scripts/luma guests <event> --json`). Luma snapshots carry no per-registration timestamps, so attribute them to the fetch day and call the window a snapshot, not a per-day count.
3. Report conversion PER LANE. A wave that swaps a soft ask for a direct ticket link can move conversion by an order of magnitude, and any single fleet-wide ratio hides exactly that.
4. Before resuming cold outreach, run the volume/cold-contact audit inside the `whatsapp-gateway-operations` skill (its wa-loop-live-audit reference). Composition of the sends, not the gross count, is what kills the number.

## Venue delivery plumbing (verified 2026-10-14)

- Markdown to .docx with no pandoc: a small md-to-HTML pass, then
  `textutil -convert docx -inputencoding UTF-8 -output "<name>.docx" <file>.html`.
  Verify a docx is not empty with `unzip -p <name>.docx word/document.xml | sed -e 's/<[^>]*>//g'`.
- **Upload to a partner's Drive folder needs the vault CA or every call fails:**
  `export SSL_CERT_FILE="$HOME/.agent-vault/combined-ca.pem"` then
  `gws drive files create --params '{"fields":"id,name,webViewLink","supportsAllDrives":true}' \
    --json "{\"name\":\"<file name>\",\"parents\":[\"<folder-id>\"]}" \
    --upload "<local path>" --upload-content-type "application/vnd.openxmlformats-officedocument.wordprocessingml.document"`
  Read the folder back afterwards, and always resolve a pasted folder id with
  `gws drive files get` before writing into it.
- Known ids:
  - Venue parent folder "Supernatural Facilitators": `1YvXKK4SXrbBLVS_7_I6afkOIXZPeaELy`
  - Max's folder there, "Max- Contact Improv": `1gELECgji2MH7zNh94u-mQXGrRlLpFl6K`
  - `1VQgWzwQ23zCVpt-Kwz-nrpUhzPD8V9KZ` is ANOTHER facilitator's folder (Aldo's). Never upload there.
  - Notion hub page "Contact improvisation": `2d7272b5-6797-8075-b96b-eafd07cd8f71`; venue pages are child pages under it.
- Notion writes with the integration token fail under the vault proxy the same way: run the script with the proxy vars unset, or use `curl --cacert "$HOME/.agent-vault/combined-ca.pem"`.
- Brain home for a venue deal: `brain/shared/projects/<venue>-partnership-<YYYY-MM-DD>.md`, cross-linked from `south-florida-contact-improv`.

## Pitfalls

- The CI number is not the Tantra number. Never mix contacts, ledgers, or warm-up state between them, and keep cold 1:1 traffic on a number that does not also carry group posts and warm replies.
- Never resume sends while `STOP` exists, and never re-pair a linked session before the phone-side check (see the WhatsApp skill) — re-pairing an account-level restriction can extend it.
- Brand separation: CI promo never mentions Tantra or intimate work. Two audiences, two public personas.
- Do not ship generated ad creatives or site stock as "photos of the class" — check for camera metadata first (see the onboarding reference).
- Do not quote the markdown summary as the send count when the JSONL disagrees.
- **A watchdog that is not scheduled is not a watchdog.** `automations/wa_health.py` sat
  unrun from 2026-10-14 (its state file was the evidence) while its docstring promised a
  STOP on a stale heartbeat it never wrote for. Check `launchctl print` / the cron registry
  for the job, not just for the script on disk.
- **A repeated fatal alert is a design bug, not a status report.** One condition gets ONE page, then a single Hermes `-z` repair task (deduped by reason hash with a cooldown) does the diagnosis; re-alerting on every tick trains Max to ignore the channel and buries the one alert that mattered.
- **A logged-out WhatsApp store on one host says nothing about the other lanes.** The CI sender and the Tantra reply bot live on different machines and numbers; check `wacli auth status` on the owning host before declaring outreach blocked or reporting a number as dead.
- **Never invite groups to an event you have not proven is upcoming.** Pull the luma page and confirm a future ISO timestamp; a slug found on the site is often the previous class, and a stale date fanned out to many groups is worse than a delayed send.
- **A dead WhatsApp session is not a stuck sender, and re-pairing it is not a restart.** `401 logged out from another device` is a server-side revocation that needs Max's phone; the daemon wrapper + gate self-heal path and the evidence checklist live in `references/sender-operations.md`. Never "fix" it by respawning the daemon or deleting STOP.
- **Cloned Luma dates carry cloned copy.** All four future Fridays can read "Class 1" with an identical body; check each date separately before quoting or promoting one, and derive any class number by counting the Fridays from the series' stated start rather than trusting the label on the page.

## Support files

- `references/sender-operations.md` — how the sender is wired: which host and number own it, the two 10-minute gate jobs, where the caps and counts live, STOP semantics, the one-alert-plus-Hermes-escalation rule, and the pre-send checks for the group lane.
- `references/venue-and-partner-onboarding.md` — the pack a venue asks for (bio, class description, photos, video), the document shapes, the photo-reality check, the participant-consent rule, the terms to confirm before agreeing, and the markdown → .docx delivery path.
- `references/inbound-dm-queries.md` — reading the CI WhatsApp store: which `.db` holds the messages, chats-before-contacts search, DM thread queries, and how to surface an open commitment from a conversation.
