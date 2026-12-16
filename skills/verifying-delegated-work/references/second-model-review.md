# Driving a second model as the reviewer

Use when the ask is "review this with <model>", "get another opinion", or pressure-testing a plan,
analysis, diff or design before the user acts on it. A headless CLI agent is a better reviewer than a
pasted-in chat prompt because it can read the artifact AND the repo/host/READMEs itself — and it costs
no extra API spend when the user's subscription already backs the CLI.

## Recipe

1. Write ONE scratch markdown file containing, in this order:
   - the system under review: topology, plan limits, what the platform cannot do, what already
     coalesces or is already optimized (this is what stops the reviewer inventing a topology);
   - the MEASUREMENTS with how each was produced, plus which interpretation you currently hold;
   - the plan or design being reviewed, as a numbered sequence;
   - a numbered question list, including "what is the strongest argument AGAINST my first step",
     "what is missing that will bite within a month", and "what is outright wrong or will not work as
     described";
   - an explicit instruction at the top: no restating, no praise padding, be blunt, cite the numbers.
2. Invoke the CLI headless, pointed at the brief, with read-only tools. Keep BOTH the brief and the
   captured output in the scratch dir (`~/.hermes/cache/scratch`), never `/tmp`: that directory gets
   pruned, and a brief that vanishes makes `cat` fail, the CLI exit 1 and the review come back empty
   with no other warning. Check the brief exists before launching, since the whole run is a no-op
   otherwise.

```sh
S=~/.hermes/cache/scratch
claude -p "$(cat $S/review-brief.md)" --model opus \
  --allowedTools "Read,Grep,Glob,Bash(git diff:*),Bash(git status:*),Bash(python3:*)" \
  --max-turns 40 --output-format json > $S/review.json 2>$S/review.err
```

3. Run it BACKGROUNDED with a completion notification, then read the answer out of the JSON `result`
   field. `-p` emits everything at exit, so a foreground call that hits the terminal tool's timeout is
   KILLED and leaves a 0-byte file: nothing to wait on and nothing to read. `subtype`, `num_turns` and
   `total_cost_usd` in the same object say whether it finished rather than ran out of turns. When the
   review is load-bearing, launch a second model on the same brief in parallel — different models
   surface different bug classes for one wall-clock wait. Do not edit the tree while a review is reading
   it (line references go stale and it judges a moving target); the fix pass is a separate launch with
   write tools enabled.

```sh
python3 -c 'import json;d=json.load(open("'$S'/review.json"));print(d["subtype"],d["num_turns"]);print(d["result"])'
```
4. Verify the review, then deliver BOTH the review and your disagreement with it.

## Consensus review: N models on ONE brief, deliver the AGREEMENT

Use when the ask is "review this with <A> and <B> and <C> and tell me what they agree on". The deliverable
is the AGREEMENT SET, not N raw reviews: reviewers answering different questions are not independent
data points.

1. Write ONE brief file and feed the IDENTICAL text to every reviewer — the recipe's sections (system
   under review, measurements + your current interpretation, the plan, the numbered questions) PLUS a
   mandatory output schema so the answers diff mechanically:

   ```text
   Verdict:
   Agreement:            # what you agree the proposal gets right
   Disagreements:
   Duplicates:           # what it rebuilds that already exists
   Gaps:
   Next 3 actions:
   Confidence:
   ```

   Without a fixed shape you are comparing three essays written to three different questions, and the
   synthesis collapses into prose-blending.
2. One output file per reviewer (`claude.md`, `codex.md`, `deepseek.md`), written by the reviewer or
   captured by you at exit. A child's/summary's copy is truncated; the file is the artifact.
3. Synthesize by PARTITIONING, not summarizing: **agreed by all** / **split** / **disagreed**. The
   agreed-by-all rows are the load-bearing ones — a point three independent models reach unprompted is the
   one to act on — and the SPLIT rows are where the real information is (each side measured a different
   resource, or read a different ref).
4. Route the extra model by whatever path actually returns output: an external CLI, or `delegate_task`
   with a pinned provider/model when the CLI route is unavailable. Do not nest a second one-shot of the
   harness you are already running inside your own session — it inherits a TTY/auth context it does not
   own and comes back empty.

## Pitfalls

- **The output arrives at the end, in one piece — which makes a killed run indistinguishable from a slow
  one until you check the process.** Both `claude -p` and `--output-format json` print the whole answer
  when the run exits, so the file stays 0 bytes while it is alive: poll or wait on the process, and an
  empty file MID-RUN is not a failure. But an empty file with the process already gone — killed by a
  timeout, or exited 1 because the brief could not be read — is a lost run, and waiting or re-reading
  forever will not recover it. Read the exit status and stderr before concluding anything, and never kill
  the run to "see" partial output (there is none).
- **A reviewer with no constraints invents the topology.** Anything not in the brief (plan limits, which
  host runs CI vs prod, which lane already coalesces, what the runners actually are) comes back as a
  confident aside — "prod is on the same box, if that's the case" — presented as a finding. Check those
  against the box itself and correct them in what you relay.
- **Corroboration of the MECHANISM is not validation of your NUMBER.** A reviewer citing an upstream bug
  that matches your failure mode is evidence the failure mode is real, not that your figure is. Re-derive
  any endorsed figure from the raw source and run the contradiction test before repeating it, and say
  plainly when the reviewer endorsed something that turned out to be an artifact.
- **A reviewer's factual claims about tools need the same check as anyone else's.** Read the tool's own
  README for the behavior it asserts (a fallback env var, what is SKIPPED when a permission is absent,
  a default value) before repeating a fear as a blocker — a correct objection about enforcement can sit
  next to a wrong claim about what the software does when that enforcement is missing.
- **Adopt what it beats you on.** The value of the review is the part where it wins: a better central
  metric, a cheaper enforcement mechanism, a smaller parameter, a step that should be last instead of
  first. Report those as adopted, not as the reviewer merely agreeing with you.
- **Their measurements of your box beat your guesses only if you give it access.** Where the reviewer's
  claim is about a host, disk, cache, container or account state, measure it yourself and put the number
  in the report — a guessed magnitude in the review is a claim you have just inherited.
- **Brief your OWN finished change as CLAIMS to falsify, not as code to describe.** List
  `CLAIM 1..N: <what you believe the change now does>` and demand each be confirmed or broken, with
  SEVERITY, `file:line`, the exact failure scenario and the minimal fix — plus "say `nothing` for a
  category that is sound" so it does not pad the answer. Ask where it can still FAIL (report success
  with a broken system; lose work silently; what is untested; what is over-engineered), never what the
  code does: an open-ended "review this" returns a restatement of the diff, which reads like approval.
- **A reviewer's silence is not a pass.** "Nothing wrong in category X" is a finding like any other and
  belongs in what you report, but it is also the easiest thing for a model to say without looking. Keep
  your own reproduction of the load-bearing claims (cf. the shipped-claim battery) and treat agreement
  between you and the reviewer as a second instrument, not the verdict.
- **Codex reads the repo by default and will rabbit-hole; constrain it twice.** Launch it in a read-only
  sandbox AND put `Do NOT read files or the repo; answer only from the brief below` as the FIRST line of
  its stdin. Unconstrained it spends its budget enumerating the repo (hundreds of KB of file listings)
  instead of answering. `claude -p` answers from the piped brief without that clause.
- **Shell aliases are not expanded in a non-interactive shell.** If `claude`/`codex` are aliases carrying
  flags (e.g. an auto-approve flag), a scripted `bash -c 'claude …'` runs the bare binary without them, so
  the reviewer's permission mode is not the one you intended — invoke the real path or pass the flags
  explicitly.
