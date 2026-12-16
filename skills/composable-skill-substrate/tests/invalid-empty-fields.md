```yaml
unit: ""
kind: workflow
version: "0.1.0"
purpose: ""

inputs:
  user_ask: ""
  required_context: []
  allowed_tools: []
  constraints: []
  approvals_required: []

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

