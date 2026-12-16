# Manager Agent Control Gate

Field-tested usage of `~/Desktop/Projects/manager/scripts/agent-control-gate` for fleet/prod/people asks. The gate is a deterministic policy check the `manager/` repo ships for itself; the umbrella skill tells the agent to run it; this reference tells the agent how to pass it.

## When to run it

Run the gate on any ask that touches:

- machines Max controls or rents (Contabo VPS, Mac mini, Mac Pro, dad's PC, future family machines)
- projects in `manager/projects/` or `manager/brain/`
- people, partners, public-facing surfaces
- prior work stored in manager or gbrain
- secrets, deploys, production DNS, gateway ownership
- anything that ends with "share with users for onboarding"

Do not run it for: short factual lookups, terminal command help, single-line edits in a scratch project, casual reads of memory or skills.

## Phase 1: preflight

```bash
cd ~/Desktop/Projects/manager && bash scripts/agent-control-gate --task "<the ask>"
```

Output shape (verified live 2026-06-08):

```
agent-control-gate
  phase: preflight
  tier: 1
  coding_action: false
  required:
    - brain lookup when task touches projects/machines/ops/people/prior work
    - read relevant docs
    - targeted file/code search when repo behavior is involved
    - verification before done
    - recovery loop after broken tool/test/verification behavior, or explicit skip reason
    - memory destination decision before done
    - GBrain sync after brain/doc source changes, or explicit no-brain-change
  result: pass
```

`result: pass` at preflight is permission to start. It is **not** permission to skip evidence-gathering. Each `required:` bullet names an evidence flag the eventual `--phase done` call will demand.

## Phase 2: done

After the work, the agent has to re-run the gate with the matching flags. The done call fails closed if any required flag is missing.

```bash
cd ~/Desktop/Projects/manager && bash scripts/agent-control-gate --phase done --task "<the ask>" \
  --brain-lookup --docs-read --web-sources --source-links --written-plan \
  --subagent-review --test-plan --client-scope-checked --secret-scan \
  --verification --memory-decision --gbrain-sync --no-risky-action
```

The full flag list (from `agent-control-gate --help`):

- `--brain-lookup` — checked manager/brain or gbrain when relevant
- `--docs-read` — read the repo/ops docs the ask touches
- `--code-search` — targeted file/code search was done
- `--web-sources` — primary/current web sources were checked
- `--source-links` — final summary/doc includes source links
- `--written-plan` — a written plan exists for the work
- `--subagent-review` — second-pass review ran (delegate_task or similar)
- `--test-plan` — explicit test plan exists
- `--approval` — required approval was obtained (mandatory for public-facing, deploy, payment, gateway)
- `--client-scope-checked` — verified the change is scoped to the right repo/client/folder
- `--secret-scan` — secret scan ran, or no changed files needed scanning
- `--verification` — tests/live checks were run, or blocker was recorded
- `--recovery-loop` — broken tool/test/verification behavior was retried, fixed, or explicitly investigated
- `--memory-decision` — memory destination/proposal decision was made
- `--gbrain-sync` — GBrain was synced after brain/doc source changes
- `--no-brain-change` — alternative: no brain/doc source changed
- `--no-risky-action` — alternative: no risky action was executed

For coding-action overlays: `--tdd-evidence` / `--tdd-skipped`, `--e2e-evidence` / `--e2e-skipped`, `--autoreview-evidence` / `--autoreview-skipped`, `--monitoring-evidence` / `--monitoring-skipped`, `--process-telemetry`, `--telemetry-ref`.

## Tier escalation

The gate emits a `tier` (0, 1, 2, or 3). The tier mostly controls the **default** set of required evidence; higher tiers usually require explicit approval and source links. As a working rule:

- **Tier 0-1:** read-only research, single-file edits, internal scripts. Run preflight, satisfy the listed evidence, run done.
- **Tier 2:** touches Contabo, deploys, secrets, gateway ownership, partner machines. Run preflight, gather evidence, get explicit `--approval` from Max before the risky step.
- **Tier 3:** public-facing, "share with users for onboarding", payments, DNS, posting on Max's accounts. The "share server IPs" pattern from 2026-06-08 sat at this level; do not self-approve.

If unsure, ask Max which tier the ask belongs to before running. Better to wait 30 seconds than to skip approval on a public-facing step.

## Field-tested pitfalls

1. **Treating preflight-pass as a free pass.** It is permission to start, not permission to skip the evidence. The next session that runs `--phase done` without those flags will fail closed, and the work that "looked done" was not.
2. **Skipping the gate because the ask looks small.** "Install X on Contabo" is small in lines-of-code and large in blast radius. The gate exists to make that judgment deterministic. Use it.
3. **Inventing a project that doesn't appear in manager/brain.** "Bitvault" came up in a 2026-06-08 ask with zero hits across `~/`, `manager/brain/`, `manager/catalog/`, `manager/projects/`, and `manager/docs/`. The honest answer is "I cannot find it, point me to the path or repo," not "I will install what I think you mean." Same for any codename.
4. **Self-approving public-facing steps.** "Share server IPs with users" is a public surface even if the asker frames it as routine. The done gate lists `--approval` for a reason.
5. **Forgetting `--no-brain-change` or `--no-risky-action` as legitimate alternatives.** These are escape hatches: if the ask did not change a brain source and did not run a risky action, you can pass the gate with them set instead of the positive flags. Don't fake a brain-lookup that didn't happen.

## Worked example: install headscale on Contabo

Pre-gate (2026-06-08): user asked to "install headscale on vps and bitvault. share with me ip addresses of server so i can share with users for onboarding." Three problems stacked:

1. `bitvault` had zero hits in `~/`, `manager/brain/`, `manager/catalog/`, `manager/projects/`, `manager/docs/`. Correct response: ask for a path, do not invent.
2. The "share with users" piece is public-facing — needs explicit `--approval`, not a Telegram one-liner.
3. The Contabo install path inside this repo is `manager/scripts/coolify-deploy`, not a hand-rolled systemd unit. Skipping it would be duplicating infrastructure.

The right preflight-only output is:

```
result: pass
```

then plan the work to satisfy the listed evidence flags (brain lookup, docs read, code search, web sources, written plan, subagent review, test plan, approval, client-scope-checked, secret-scan, verification, memory-decision, gbrain-sync or no-brain-change, no-risky-action or risky action under approval), then run `--phase done` with the actual evidence collected.

The wrong move is to run the install command from the preflight output and report back "done." That is exactly what the gate is built to prevent.
