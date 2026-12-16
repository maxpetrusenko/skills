---
name: policy-pipeline-testing
description: Use for deterministic message or policy pipeline hardening.
---

# Policy Pipeline Testing

Use this skill for deterministic inbound-message, moderation, routing, or booking-policy logic where a small precedence mistake can cause an unsafe or incorrect response.

## Workflow

1. Inspect the policy function and its caller before changing behavior. Identify authoritative outcomes such as hard silence, block, redirect, allow, and scripted reply.
2. Establish a baseline. If the repository-wide suite is noisy or blocked by unrelated collection/setup problems, preserve that evidence and run the narrowest relevant target rather than fixing unrelated infrastructure.
3. Encode precedence explicitly: safety or hard-silence decisions must be evaluated before softer redirects, translations, or scripted responses.
4. Treat original and normalized/translated representations as separate inputs. Policy checks should not silently ignore a translation when the caller already supplies one.
5. Normalize external identifiers at the boundary. For phone numbers, cover international `+CC`, `00CC`, and local trunk-prefix forms while preserving malformed/empty-input behavior.
6. Add focused regression tests for each discovered failure mode plus at least one unaffected path. Prefer parameterization for equivalent input formats.
7. For a branch that can only run live (it sends to a real customer, a paid API, or an external channel), extract the branch body and drive it in a harness with stubbed collaborators that count calls. Assert the retry cap, that the recovery path sends once, and that the give-up path sends nothing. Do not "test" by running the live branch. The manager WhatsApp draft loops (`wa-*-loop.sh`) follow this contract: up to 3 draft attempts, `RETRY:` logged before each retry, `NO-REPLY: … after N attempts` on give-up — assert exactly those and never weaken the cap silently.
8. Run the focused tests, syntax checks, and diff checks after editing. Report targeted results separately from any pre-existing full-suite failure.
9. Commit only the intended module and tests with a conventional commit; never sweep unrelated working-tree changes into the commit.

## Policy-Test Matrix

At minimum cover:

- hard-silence identity + language marker vs. redirect marker (precedence)
- Indonesian or other localized intent visible only in translation
- booking intent visible only in translation
- common identifier formats (`+62`, `62`, `0062`, local `0...`)
- non-matching sender and language fallback
- empty or malformed values without exceptions

## Answer-first precedence (scripted state machine + a model lane)

A funnel that has BOTH a deterministic scripted branch and a model branch is the common shape here. Decide the precedence once, in one place, and encode it — never let "whichever branch happened to match" choose.

1. Explicit request for a person → hand off on that turn, never wait on the model.
2. A statement of feeling (nervous, unsure, scared, "can we go slow") → answer, ask **nothing further**, and attach a way forward. Cap it: after three reassurances hand over terminally so distress cannot loop.
3. A real question mid-flow → answer it AND append the pending scripted question on the next line, so the scripted state keeps its place instead of restarting.
4. Plain answers and action requests → scripted branch, no model call.

Why this is a rule and not a nicety: a scripted branch that owns every turn once intent is detected silently drops the user's questions, and the operator reads the result as "the bot is hardcoded / not replying" even though the model lane was never broken — it was bypassed.

**Field-value guards (the other half of the same bug class).** A question, an action/booking phrase, or a statement of feeling must never be stored as a field value, because that value is interpolated into customer-facing copy and handoff summaries as though the user had said it about themselves. Validate in this order: question-shaped → refusal → statement-of-feeling without a desire marker → free-text fields additionally require an aspiration/desire token. Keep bare slot answers (`yes`, `no`, `first time`, `next week`, an email, a phone number) exempt from the statement-of-feeling trigger, or an ordinary answer spends a model call and gets reassured at.

Depth, including the cohort-measurement and post-deploy verification recipe:
`references/funnel-answer-precedence.md`. Re-runnable post-deploy check:
`scripts/live-funnel-probe.py` (drives real conversations at the live endpoint,
labels answered-vs-canned, prints the funnel ids and any version marker, exits
non-zero when a canned prompt replaced a question).

## Pitfalls

- Checking language redirects before hard-silence rules.
- Applying policy only to the original text while routing/scripted logic uses a translation.
- Treating punctuation and trunk prefixes as meaningful phone identity.
- Letting unrelated pytest collection errors expand the scope of a focused fix.
- Claiming the full suite passes when only a targeted test command passed.
- Treating an EMPTY generator output as success. An empty string from the model is a distinct failure path in these pipelines: the caller either sends nothing (silent non-reply) or sends a truncated thought. Give it bounded retries, a log line that proves give-up, and an assertion in the harness.
- Letting the scripted branch answer a turn that contains a question. The user's question disappears and the reply is a scripted prompt; the model lane is blamed for it.
- Storing a question or a booking phrase as a field value ("I want to book X in Y" as the user's *motivation*), which then rides into the summary and skips the question that should have been asked.
- Triggering the distress/reassurance path on a bare slot answer (`first time`, `yes`, `next week`), which spends a model call and answers a normal reply with comfort copy.
- Trusting a scripted live gate as proof the funnel works. The gate walks by question id and a fixed answer map, so it cannot see an extractor swallowing a phrase; after a deploy, probe with real user phrasings and read a version marker from the live endpoint rather than the CI run conclusion (concurrent work moves the run list and a conclusion can belong to someone else's commit).
- Choosing an outcome metric the change mechanically inflates. A shortened funnel always reaches the next screen more often, so measure the committed/consented outcome, not the screen it shows — and do not build an A/B allocator for a funnel whose traffic cannot power one; stamp a flow/version marker on the record and compare cohorts.
- Reading harness artifacts as code bugs. A branch run under `set -u` dies the moment it touches a variable the stub never defined (transport base URL, chat id); define every variable the block reads before blaming the code.
- Treating a VERDICT-LESS response as a pass. A moderation/quality classifier that returns a well-formed body carrying no verdict (`{"result":"clean"}`, `[]`, `"clean"`, a prose sentence) is UNKNOWN, not clean, and must fail closed to human review — a parser that only rejects malformed JSON is fail-open, and the item it passes is exactly the one nobody looked at. Require the explicit fields (`{sexual, nudity}` style booleans) and treat anything else as unavailable.
- Reporting a gate outage as a generic error. When a fail-closed gate degrades, the reason must carry the PROVIDER'S OWN MESSAGE, not a fixed `classifier_error`: a quota/credit failure otherwise presents as an unexplained review queue on a code path that looks correct. Probe the provider once with the real key before claiming the gate works — a model name that exists on an account with no credit passes every unit test and fails every real item.
- Hardcoding the classifier's model inside the gate instead of reading it from config, which turns "the provider is down" into a code change. Take `model`/`client`/`apiKey` from config with an injectable default so the gate is testable without network and repointable without a deploy of the logic.
- Reading a reply's absence of a marker as an allow. Same class as the verdict-less response above: a pipeline that allows on "no block marker found" cannot tell "checked and fine" from "the check never ran" — require a positive signal to pass.
- **Letting the model lane's POLICY CONTEXT be an assembly detail nobody checks.** When the model branch is prompted from a file that is sliced to a character budget at call time, every rule below the cut is simply not in force: the lane still runs, the reply reads fluently, and it asserts policy that contradicts the business ("we don't offer that", an invented boundary, a made-up price rule) with nothing red anywhere — no exception, no log line, no failing test. Before blaming the model for a wrong reply, `wc -c` the prompt source, compute what the slice keeps (`content[:N]`), and grep that slice for the fact that was denied: a zero count means the lane could not know it. **The fix is to delete the cap, not to re-order the file.** Re-ordering leaves the cut in place and still drops whatever grows past it next. Load the full persona and append the business facts as separate stable docs; assert on the ASSEMBLED prompt (grep it for the product's own name and for every quotable number), never on the source file, which always reads fine. Length is affordable when the prefix is stable: keep everything invariant in the system turn, let only the thread history and the current message vary, then read `prompt_cache_hit_tokens` against `prompt_cache_miss_tokens` from the API response — measured on a ~5.4k-token persona, ~5.0k hit against a ~0.2k miss per reply. Add a reply-checker case for the denial phrasing so the wrong answer cannot come back silently.

- **The prompt is a claims surface: nothing goes in it that is not true at send time.** Two shapes, one failure. A public number that disagrees with the real catalogue (a "500+ lessons" line over a 38-entry manifest) is a claim the customer can catch. A capability still being built but written into the prompt as available gets promised by the agent and 404s on arrival. Write in-progress capabilities in their negative state with an explicit flip marker (a `NOT_YET_LIVE` block plus the replacement sentence beside it) and an honest fallback for today; flip the marker in the same change that ships the capability.

- **Verify the assembled prompt by running the PRODUCTION code path, not a re-implementation.** A harness that rebuilds the prompt in its own words tests the harness. Where the builder is a heredoc inside the shell loop, extract that exact block from the deployed file and execute it, so the payload printed is the payload that ships: `scripts/wa-persona-probe.py` does this for the `wa-*-loop.sh` lane — it pulls the heredoc out of the live script, builds real payloads for fixture messages (one per guardrail: the denial regression, a quotable-price ask, a never-quote ask) and, with `--send`, prints the model's actual draft plus the cache hit/miss. Confirm the scheduler before planning a restart, too: a `* * * * *` crontab entry picks up an edit on the next minute, while a launchd job may own only the transport and not the reply loop.

See `references/wa-pipeline-regression.md` for the session-derived example and verification record format.
