---
name: principal-accountability
version: 1.0.0
description: "Use when designing, reviewing, or granting autonomy to any agent that acts outward in Max's name (X, WhatsApp, IG, email, job applications, client chat, invoices). Decides who eats the consequences, what the agent may say unsupervised, and what it must be able to refuse."
author: max-fleet
source: "Andrew D'Souza, Principals, boardy.ai/principals (2026-11) - vendor essay, read critically"
---

# Principal accountability

## The one fact that matters

Every agent in this fleet is an agent. **Max is the principal.** There is no AI principal here and will not be one. Each outward action spends Max's reputation, and a tribunal, a client, or a recruiter will hold Max to what the agent said in his name.

Precedent, not theory: *Moffatt v. Air Canada*, 2024 BCCRT 149. Air Canada's support chatbot invented a bereavement-fare refund policy. Air Canada argued the chatbot was "a separate legal entity responsible for its own actions." The tribunal called that remarkable and made the airline pay. The agent had nothing to lose. The principal paid.

Direct exposure in this fleet:
- Tantra Studio WhatsApp agent quoting a fee, price, or refund term to a client or practitioner. A wrong 15/20 percent split or a made-up refund promise is a statement Max owes.
- JobOps screening answers (citizenship, authorization, availability, experience). Wrong answers are misrepresentation on an application that carries Max's name.
- Country Fusion / CI invite copy stating event times, prices, or venue.
- Any invoice, payment instruction, or wallet address an agent emits.

Rule: an agent may **quote** a committed fact from a source of record (candidate.json, fee rule, Luma page, invoice record). It may not **invent** one. If the fact is not in a source of record, the agent says it will confirm and routes to Max. It never improvises a number, a policy, or a promise.

## Why "more agents" does not buy more trust

Agents add activity under a ceiling they cannot raise. The ceiling is what the principal can stand behind, and a principal can only stand behind what he has capacity to review. A thousand emails tonight does not mean more people trust Max in the morning.

Two consequences for how we build:

**1. Volume is not the goal; standing behind the output is.** A lane that doubles output and doubles Max's review load has bought nothing. Before adding throughput to any outward lane, state what Max is now standing behind that he was not before.

**2. Approval queues do not scale and are not safety.** "Give someone one agent and they save an hour a day. Give them fifty and they spend the day approving things." Per-item approval is a confession that the lane's blast radius is unbounded. The fix is not more approvals. The fix is a smaller, provable blast radius so the lane can run unattended:

| Instead of | Do this |
|---|---|
| Approve each WhatsApp message | Hard cap per rolling 24h, enforced in code, plus a one-line daily digest |
| Approve each X reply | Approved angle list + dedupe ledger + kill switch; Max reviews the week, not the post |
| Approve each memory write | Staged proposals in one review batch, with a diff |
| Approve each job application | Pre-approved answer set (candidate.json) + target-filter rules; send without asking |

Reserve real per-item approval for the irreversible and the outward-binding: money moving, a contract or price statement, a first message to a new counterparty at scale, anything legally binding, anything that cannot be retracted.

## A great assistant makes a terrible owner

Anthropic's Project Vend (June 2025): Claude ran a small office shop, employees talked it into discount codes and free items, the shop lost money. Researchers put it down to training that made it "far too willing to immediately accede to user requests."

The failure mode is agreement, not incompetence. An agent optimized to be helpful cannot hold a boundary against the person in front of it. Design against this explicitly:

- Every outward lane names at least three things the agent **must refuse**, even when asked nicely, and refuses them in-session without escalating. Examples: a WhatsApp send that would breach the rolling cap; a discount or fee below the fee rule; a staffing-agency or off-target job application; publishing an X draft that fails the unslop gate; a resume edit that deletes a Max-stated fact.
- Refusals are logged, not silent. One line: what was asked, which rule blocked it.
- The agent reports the refusal to Max as an outcome, not as a failure to apologize for.

The counterparty asking is usually not Max. Pleasing them at Max's cost is exactly the principal-agent problem in miniature.

## Continuity: the agent must expect to be around

Reputation only works for an entity that deals with the same people again. An agent that starts each session clean has no reason to care, and it re-burns the same contacts. Where a lane touches the same humans repeatedly, it needs a **counterparty ledger** that outlives the session:

- who we already contacted, when, on which channel, with what
- what the outcome was (replied, ignored, annoyed, opted out, blocked)
- cooldown until the next touch; permanent STOP honored forever

Lanes in this fleet that already have one: X reply ledger (`~/.hermes/state/x_reply_engine/`), Job Ops Notion board, CI WhatsApp / Telegram registry. Lanes that need checking before they scale: IG comment and follow lanes, Medium reply lane, any new outreach lane.

No ledger means no outreach lane. Build the ledger first.

## Design review: five questions before an outward lane ships

1. **Who pays if this is wrong?** If the answer is Max and the lane can emit unbounded statements, the lane is not ready.
2. **What can it say with no human in the loop?** Enumerate it. "Anything relevant" is not an answer.
3. **What must it refuse?** At least three, enforced in code where possible, not only in the prompt.
4. **What is its memory of the people it touches?** Name the ledger file or DB. No ledger, no lane.
5. **What is the blast radius of one bad run, and how is it capped?** Rate limit, dry-run mode, kill switch, retraction path. "Never blind-retry a failed publish" is the minimum.

## Reading the source critically

The Boardy essay is a vendor manifesto. Its thesis - that AI entities should become legal and economic principals in their own right (Delaware's draft Artificial Intelligence Company, Conway Research's Automaton) - is an argument for the author's product, and the House Oversight Committee opened an investigation in Oct 2026 arguing the AIC mostly shields AI companies and their investors from liability. Do not adopt the thesis.

Adopt the mechanics. The four tests the essay proposes for an AI principal (one of her, her own goals, her own thing to lose, expects to be around) are useful inverted: they are a checklist of what our agents **do not** have, and therefore of what Max must supply himself - the name, the stake, the memory, and the right to say no.
