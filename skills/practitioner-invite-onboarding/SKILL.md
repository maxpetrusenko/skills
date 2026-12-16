---
name: practitioner-invite-onboarding
description: "Use when inviting a practitioner into a portal."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [tantra, practitioners, invites, onboarding, portal]
    related_skills: [tantrastudio-app, tantrastudio-whatsapp-agent, contact-provenance-tracing]
---

# Practitioner / organiser invite and onboarding

## When to Use

Use when Max says any of:

- "send <person> an invite" / "he needs an invite for his page";
- "does <name> have a login?" / "is he set up?" / "is he in the system?";
- "how can he submit <thing>?" (a surface that may not exist yet);
- "set him up with a page" / "onboard him as a practitioner".

The deliverable is the invite path (or the named blocker) plus a straight answer about what the
person can actually do once inside.

The Tantra Studio app skills are user-owned; this file carries the invite/onboarding facts so a
future session does not have to re-derive them from the repo. Verify against the code before
telling Max something changed -- treat everything here as the shape, and the named routes as the
places to re-read.

## ALWAYS-APPLY RULES

- **Never promise an invite without an email address in hand.** The invite is an
  email-authenticated flow: no address, no invite. A phone number is not a substitute, and an
  "I'll set him up" said to a practitioner before the address arrives is a promise you cannot
  keep. Ask for the address in the first contact message instead.
- **Never describe an unbuilt surface to a practitioner or a client as if it exists.** When the
  ask is "how can he submit <thing>?", the answer has two parts: what exists today, and what does
  not. Say the gap plainly to Max, and give the practitioner only phrasing that will still be
  true when the feature lands ("we're adding it, you would post and edit your own listings from
  your page"). Practitioners repeat what you tell them.
- **A missing app record means no login -- answer from the records, not from memory.** "Does he
  have a login?" is settled by the app's practitioner/team records plus the WA roster. A name with
  no email and no number anywhere (e.g. an unstructured bullet on a contacts page) means no invite
  was ever sent and no account exists. Check read-only and say which records were checked.
- **Land through the repo's ship path, not a raw push.** Any change on this lane follows the parent
  project's deploy lane (merge-queue label, deploy gate verified, live proof). See `tantrastudio-app`
  and `tantrastudio-project` for the current mechanism; a green run with a skipped build is the
  failure this rule exists for.

## The invite, step by step

1. **Collect the three fields the invite flow needs** in the first contact: name, email, and what
   they want to be listed as. Everything else is collected inside the portal.
2. **Create the invite** with `POST /api/team/invites` (`app/api/practitioners/invite` and
   `app/api/team/invite` re-export the same handler; `server.js` mirrors it -- MIRROR RULE).
   Authz: an admin, or an approved practitioner; that rule lives in
   `src/practitioner-invite-scope.js` so the route, its twins and the client button cannot drift.
   Page liveness is deliberately NOT the key -- hidden, private or paused pages keep invite scope.
3. **Read the response before telling anyone it worked.** Creation goes through
   `createTeamInviteResponse(store, body)` in `src/team-invites.js`; the response carries the
   `invited` record (admin-only fields stripped) and an invite token. If the address already has a
   login, Supabase refuses the auth invite and the response still carries a shareable invite link
   (`registeredUserInviteError`) -- hand that link over rather than reporting a failure.
4. **Tell the practitioner what to have ready**: name, email, languages, city, gender, phone
   (`INVITE_REQUIRED_PROFILE_FIELDS`). That is the checklist the accept page expects, and gender is
   mandatory -- it is part of how clients are matched, not decoration.
5. **Accept path**: `app/api/public/invites/[token]/accept`. Invites expire; re-inviting after
   expiry is a supported path, so an expired link is a resend, not a rebuild.
6. **After acceptance** they get a practitioner account and their own page: `/practitioners/self`
   for the profile, the page editor for the public copy, with the publication gate in front of
   anything public. Nothing goes live on their word alone.

## What does not exist (check before promising)

- **Practitioner jam/event submission is NOT built.** The jam surfaces that exist are visitor-side
  only: jam-interest capture (`src/jam-interest.js`, `POST /api/public/jam-interest`, the studio's
  jam catalogue) and the concierge's scripted jam answer. There is no practitioner "My jams" tab
  and no public submission form, so a practitioner cannot submit a jam today. If Max wants an
  organiser to self-serve listings, that is a build, not an invitation.
- **An organiser is not automatically a practitioner.** Someone who runs jams and is not offering
  bookable sessions through the studio cuts the listing surface, not the session/profile lane;
  resolve which one Max means before creating an account.

## Reporting shape

Separate the three verdicts Max actually asks for: (a) does the person have a login -- yes/no with
which records were checked; (b) was the message/invite sent -- with the artifact (thread row,
invite record, message id), never the intent; (c) what can they do next -- the built surface, the
gap, and the one action that unblocks it (usually: their email address, or a build).
