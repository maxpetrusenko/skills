---
name: personal-archive-research
description: "Use when mining the user's own archives about a person or org."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [personal, research, imessage, notion, contacts, osint]
---

# Personal archive research

For asks shaped like "use my messages and notes to find anything about <person> — what do they want, what already happened, what did I miss". The answer is normally split across three stores with different reliability, and the failure mode is confidently reporting "nothing found" from a broken query.

## Source order

1. **Structured notes first.** The user's own note/DB store (Notion, brain, wiki) holds the durable facts: dates, sizes, preferences, what was already bought, what was already planned. This is where the answer usually is.
2. **Message archive second, for intent and mentions.** Chat history records what was said and when, not what the user keeps as truth. Use it to date a wish, catch a stated favourite, and reconstruct what happened last time.
3. **Contacts DB to resolve identities.** Every anonymous handle becomes a person here before you reason about it.
4. **Images last, and actually look at them.** Screenshots and product photos attached to list items carry the concrete answer (exact model, exact set) that the text does not.

Reconcile across stores and attribute each claim to the store it came from. When a note and a message disagree, say so rather than picking one silently.

## Org and engagement reviews

Same skill, different subject: "review my work with <company>", "where do I
stand with these applications", "what do I still owe them". The stores are
mail, local agent transcripts, and the brain/notes — not a chat DB.

1. **Fan the lanes out, then close the holes.** Mail (both accounts),
   local agent transcripts (`~/.claude/projects/**/*.jsonl`, `history.jsonl`),
   brain/notes, and browser local storage are independent reads. Dispatch
   them in parallel when the user asks for speed, but treat an interrupted or
   stopped lane as *missing data, not a result* — finish it inline before
   reporting.
2. **The inline mail sweep is a short script, not a chat with the CLI.**
   Collect message ids across several query terms, dedupe, fetch
   `format=metadata` per id, then print one date-sorted
   `date | from | subject | snippet` table. Counts from a single CLI call are
   not trustworthy — enumerate and print.
3. **Match opportunities by id, never by subject line.** One accepted offer
   can appear under two different brands in two emails (the project name and
   the recruiting product name) while carrying the same job id. Report it once
   and say so, or the user thinks they have a second decision to make.
4. **Turn the money into a ceiling.** Hourly rate alone is not the answer:
   rate × weekly hour cap is what the engagement can pay, and that comparison
   is usually why the user asked.
5. **Verify each delegated claim against the primary store.** Subagent
   summaries are self-reports; a lane that ran on a stale identity, a
   TCC-blocked path, or a wrongly-parsed cache can return a confident wrong
   answer ("no record of X" when the offer was accepted that morning). Quote
   the mail before you assert status.
6. **Answer shape.** Contract/status in three lines → open loops ranked by
   what it costs to ignore them (unsubmitted interest forms, expiring offers,
   unstarted onboarding steps) → money/ceiling → what is blocked and who owns
   the unblock.

## Rules

- **Prove a zero before reporting absence.** A surprise empty result is usually a broken query. Re-run with a probe string you know exists and with a per-month histogram, then distinguish "never mentioned, ever" from "not mentioned in this window" in the answer. These are different findings and the user needs to know which one you have.
- **Search every archive before concluding.** The same account can sync to several machines with different completeness. If one store returns nothing, query the other before writing it up.
- **Resolve the handle, do not guess from content.** Rank threads by volume and look the identifiers up in the contacts DB. An unnamed thread with tens of thousands of messages is almost always the partner or closest person, not a group. Never infer a relationship when the contacts record names it.
- **The subject's own list beats your reading of the messages.** A list the user maintains about the person (wishes, sizes, dislikes, running notes) is the highest-signal artifact in the whole archive — lead with it, then use messages to date and rank it.
- **Recency is a signal, not noise.** Note stores usually expose when each item was created and last edited. A cluster of additions shortly before a date is the user signalling intent; a long silence since the last addition is itself reportable.
- **An empty section is a finding.** An unfilled plan section, a toggle with no children, or a template that was never answered means the user never did that step. Confirm it with a direct fetch of that node, then report it as a gap.
- **Flag inferred conventions instead of asserting them.** Marks like `+` or `✅` on the user's list items usually mean done/acquired, but if the convention is not written down anywhere, say which items carry the mark and that the meaning is inferred. Getting this backwards turns "not yet bought" into "already bought".
- **Tapbacks are not speech.** Reaction rows inside a message dump record that someone reacted, not what they said. Never quote one as a statement.
- **Read-only on personal databases always.** Open message databases read-only and never mutate them. Writes back into the user's note store are separate, user-approved actions.
- **Privacy in the reply.** Identifiers, phone numbers and document numbers stay out of the terminal answer unless the user needs them; partial numbers and names are enough to be useful.

## Answer shape

The user is asking because they have to act on it. Lead with the finding, not the search log:

1. **Where the information lives**, one line per source, including which sources held nothing.
2. **The answer** — what they want, what is already acquired, whatever the question really was, ranked so the strongest signal is first.
3. **What came from messages**, with dates, so the user can see the evidence and its age.
4. **What was missed** — stale sections, asks that were never followed up, items that have sat untouched for years, and any ambiguity you could not resolve. This section is usually the reason the user asked.

Quote the user's own words only where the quote carries the answer; summarise the rest.

## Support files

- `references/imessage-chatdb.md` — read-only `chat.db` queries: attributedBody decoding, safe date filters, keyword scans, contacts lookup, multi-machine verification.
- `references/notion-page-tree.md` — recursive page walker for personal note stores: child pages, toggles, per-item timestamps, embedded images.
