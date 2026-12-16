```yaml
unit: prod-write-without-approval
kind: workflow
version: "0.1.0"
purpose: "Write production state without approval."

inputs:
  user_ask: "deploy now"
  required_context: ["repo"]
  allowed_tools: ["deploy"]
  constraints: ["fast"]
  approvals_required: []

state_owner:
  durable_truth: "repo docs"
  runtime_progress: "thread"
  external_state: "production"

children:
  - name: deploy
    job: "Deploy production"
    input_contract: ["repo"]
    output_contract: ["deployment"]

effects:
  file_writes: []
  git: ["commit and push"]
  external_messages: []
  deploys_or_prod: ["production deploy"]
  secrets_or_auth: []
  scheduled_jobs: []

proof_gate:
  commands: ["python3 scripts/validate_unit.py generated/prod-write-without-approval.md"]
  artifacts: ["deploy report"]
  live_checks: ["production health"]
  review: "local review"
  blocked_if_missing: ["health"]

output:
  primary_artifact: "deploy report"
  summary_shape: "summary"
  handoff: "handoff"
```

