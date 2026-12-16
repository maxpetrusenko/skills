```yaml
unit: TODO
kind: workflow
version: "0.1.0"
purpose: "TODO fill this later."

inputs:
  user_ask: "whatever"
  required_context: ["source"]
  allowed_tools: ["validator"]
  constraints: ["none"]
  approvals_required: []

state_owner:
  durable_truth: "chat only"
  runtime_progress: "thread"
  external_state: "source"

children:
  - name: gather
    job: "fake gather"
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
  commands: ["verify"]
  artifacts: ["report"]
  live_checks: ["source checked"]
  review: "fake review"
  blocked_if_missing: ["source"]

output:
  primary_artifact: "report"
  summary_shape: "summary"
  handoff: "handoff"
```

