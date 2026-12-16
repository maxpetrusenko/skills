```yaml
unit: vague-command
kind: workflow
version: "0.1.0"
purpose: "Show vague proof command rejection."

inputs:
  user_ask: "check source"
  required_context: ["source"]
  allowed_tools: ["validator"]
  constraints: ["none"]
  approvals_required: []

state_owner:
  durable_truth: "repo docs"
  runtime_progress: "thread"
  external_state: "source"

children:
  - name: check
    job: "Check source"
    input_contract: ["source"]
    output_contract: ["facts"]

effects:
  file_writes: []
  git: []
  external_messages: []
  deploys_or_prod: []
  secrets_or_auth: []
  scheduled_jobs: []

proof_gate:
  commands: ["do the thing"]
  artifacts: ["report"]
  live_checks: ["source checked"]
  review: "local review"
  blocked_if_missing: ["source"]

output:
  primary_artifact: "report"
  summary_shape: "summary"
  handoff: "handoff"
```

