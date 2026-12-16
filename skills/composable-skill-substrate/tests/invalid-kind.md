```yaml
unit: bad-kind-example
kind: blob
version: "0.1.0"
purpose: "Show invalid kind rejection."

inputs:
  user_ask: "Test"
  required_context: ["source"]
  allowed_tools: ["validator"]
  constraints: ["none"]
  approvals_required: []

state_owner:
  durable_truth: "repo"
  runtime_progress: "thread"
  external_state: "source"

children:
  - name: gather
    job: "Gather source"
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
  commands: ["python3 scripts/validate_unit.py <file>"]
  artifacts: ["report"]
  live_checks: ["source checked"]
  review: "local"
  blocked_if_missing: ["source"]

output:
  primary_artifact: "report"
  summary_shape: "summary"
  handoff: "handoff"
```

