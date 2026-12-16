---
name: engineering-status-reports
description: "Use when reporting engineering work to Max."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [reporting, communication, style, status, handoff]
    related_skills: [messaging-delivery, merge-queue-operations, clean-checkout-ci-gate-debugging, release-verification-gates]
---

# Reporting engineering work to Max

Trigger: any status, progress, wrap-up, or handoff report about engineering work — a landed fix, a red gate, a verification result, a decision the work is blocked on — in the CLI, over Telegram, or as a brief for another agent.

## Always-on rules

1. **Write English, not shorthand.** "eng" from Max means ENGLISH — plain English, not more engineering depth, and not a longer version of the same text. Every sentence must survive being read by someone who does not know the file tree, the job names, or the branch. When a report is rejected as unreadable, rewrite it from scratch rather than adding explanation around the same scaffolding. Rejection can happen even with this rule loaded, because the drafting reflex is to keep the engineering scaffolding and tidy it up — the tell is a report whose sentences are mostly identifiers: a sha, a `path:line`, a job or workflow name as the grammatical subject. Re-read the draft as someone who knows none of those, and rewrite every sentence that only parses with the file tree in hand; do not annotate it.
2. **Hashes, paths, line numbers and job names are EVIDENCE, not narration.** Keep them out of the sentences that carry the story. Lead with the answer, then the mechanism in words, then the evidence — and place each identifier where he can act on it: the exact URL to open, the exact command, the exact variable name. A paragraph that opens with a commit sha and a file:line is a log, not a report.
3. **Name what moved and what did not, as separate statements.** A queued gate is not a passing gate, and a green run list is not proof of what is serving. "Done", "queued behind <what>", and "blocked on your decision" are three different sentences; one over-broad "all green" line costs him the ability to trust the rest of the report.
4. **Turn every finding into something actionable.** A finding he cannot click is half a finding: give the live URL, the click path, or the one-line change plus what it touches, before or instead of the mechanism. For a surface that needs a login, say exactly which account and which page.
5. **Report the rule you applied, not the incident.** "The gate asserted text had left the page without re-reading the page we ship" beats a narrative about one pull request; the rule is what he can reuse and what he checks you against.
6. **Never dress a hypothesis as the mechanism.** Label it unproven in the same sentence. An unmeasured mechanism stated confidently is worse than an open question, and a correction of your own earlier claim belongs in the FIRST sentence of the next message.
7. **End on the one decision only he can make, stated as a question he can answer in two words.** A production switch, a price, a policy, a payment: give your recommendation plus the exact change, then ask that one question plainly. Do not ask permission for work he already asked for.
8. **Keep the report short by structure, not by omission.** One line per item with a named owner/state beats three nested sections; he must be able to find the action item on a phone screen. For a *progress* report on a long autonomous run, leanness means measured facts only: one line per lane (what finished, its number, its verdict) plus the next decision — no restating the plan, no "currently doing", no list of what is still to come. He calls a plan recap "not lean" even when the run itself is fine, and saying it twice is a correction, not a hint: from then on the report is numbers and the next question.
9. **Never forward an external ID you have not re-fetched.** A receipt that names a created object (a broadcast id, a post id, a PR number, a Notion row) is a claim until the API returns that object. In the audit that produced this rule a report confidently cited a created draft whose id returned 404 — and the account had not gained anything. Fetch the id, or say the object is unverified. This applies to your own earlier report as much as to a subagent's.
10. **A scheduler's `ok` is a claim, not evidence.** Before repeating "it ran", read the newest output file and find the line that proves work (a count, an id, a URL, a state-file mtime). Then check one side effect. Jobs that print only a header or `silent (empty output)` cannot be distinguished from a no-op — call them unverifiable rather than healthy, and list them separately from verified work. The same test exposes monitors that exist to catch failures reporting silence while a job is failing.
11. **Story first, links for the rest.** Max asked for this explicitly: explain in a short narrative what happened and why, and attach links (file paths, Notion pages, PR URLs, live URLs) for anything visual or long instead of pasting it. A report that dumps excerpts he did not ask to read is the failure shape; a report he can skim and click is the target.

## Pitfalls

- Long is not thorough: a paragraph that restates the evidence you already listed above it reads as padding.
- Do not deliver the same news twice (an in-session report plus a scheduled job) — for the completion-watchdog shape see `messaging-delivery`.
- Do not report a fix as done while its landing gate is queued, and do not report a deploy as live from a run list — the checks for what is actually serving live in `merge-queue-operations` rules 18 and 22.
- A brief for another agent follows the same rules with one addition: state the acceptance evidence it must produce (which runs, how many, on what command) and what it must not change, because those become your review criteria.
- The register of a delegate's report is not yours to forward. A subagent's root-cause write-up arrives in job names, `file:line` references and mutation-check vocabulary — re-tell it in words before it reaches him, and keep only the identifiers he can act on.
- When recounting a fix a subagent claimed, separate three things: what the record says, what the output file shows, and what the downstream system confirms. A fix can be real while its receipt is wrong (a corrected run overwrote a failed status, so the day's failure vanished), and a receipt can be real while the artifact is missing.
- A verdict of "different and better per lane" is a legitimate answer. When he asserts one system is better at everything, report the axes where he is right, the axes where the opposite is true, and the measurement limits (sample size, deleted rows, no analytics table) — agreeing wholesale is how a bad conclusion gets locked into a pipeline.
