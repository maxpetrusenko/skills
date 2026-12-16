```yaml
unit: conversation-truth
kind: workflow
version: "0.1.0"
purpose: "Show ephemeral durable truth rejection."

inputs:
  user_ask: "save this"
  required_context: ["source"]
  allowed_tools: ["validator"]
  constraints: ["none"]
  approvals_required: []

state_owner:
  durable_truth: "the live conversation is the source of record"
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
  commands: ["python3 scripts/validate_unit.py generated/conversation-truth.md"]
  artifacts: ["report"]
  live_checks: ["source checked"]
  review: "local review"
  blocked_if_missing: ["source"]

output:
  primary_artifact: "report"
  summary_shape: "summary"
  handoff: "handoff"
```
