# Composable Skill Unit Template

Use this template when creating or refactoring a skill, subagent, or workflow.

```yaml
unit: ""
kind: "skill | subagent | workflow"
version: "0.1.0"
purpose: ""

inputs:
  user_ask: ""
  required_context: []
  allowed_tools: []
  constraints: []
  approvals_required:
    # Use [] when the unit has no high-risk effects.
    # For git, external messages, prod/deploy, secrets/auth, or scheduled jobs:
    # - effect: "git commit/push for named paths"
    #   granted_by: "Max"
    #   evidence: "thread://current explicit approval message before execution"
    []

state_owner:
  durable_truth: ""
  runtime_progress: ""
  external_state: ""

children:
  - name: ""
    job: ""
    input_contract: []
    output_contract: []

effects:
  file_writes: []
  git: []
  external_messages: []
  deploys_or_prod: []
  secrets_or_auth: []
  scheduled_jobs: []

proof_gate:
  commands: []
  artifacts: []
  live_checks: []
  review: ""
  blocked_if_missing: []

output:
  primary_artifact: ""
  summary_shape: ""
  handoff: ""
```

## Minimum Bar

- One unit, one job.
- Inputs bounded.
- State owner explicit.
- Side effects listed.
- Proof gate runnable.
- Output predictable.

## Failure Modes

- If the unit needs hidden context, add it to `inputs`.
- If two units mutate the same truth, lift state to the parent.
- If high-risk effects exist, add one structured approval per effect class.
- If a child returns prose that the parent must interpret, tighten the output contract.
- If proof is subjective, add a concrete artifact or command.
- If side effects are mixed with reasoning, split `render` from `commit`.
