```yaml
unit: prose-approval-evidence
kind: workflow
version: "0.1.0"
purpose: "Show approval evidence pointer rejection."

inputs:
  user_ask: "send reply"
  required_context: ["draft"]
  allowed_tools: ["gh"]
  constraints: ["approval required"]
  approvals_required:
    - effect: "external message reply"
      granted_by: "Max"
      evidence: "approval message in thread"

state_owner:
  durable_truth: "repo docs"
  runtime_progress: "thread"
  external_state: "GitHub PR"

children:
  - name: reply
    job: "Draft reply"
    input_contract: ["draft"]
    output_contract: ["reply"]

effects:
  file_writes: []
  git: []
  external_messages: ["GitHub PR reply"]
  deploys_or_prod: []
  secrets_or_auth: []
  scheduled_jobs: []

proof_gate:
  commands: ["gh pr view 123 --repo OWNER/REPO --comments"]
  artifacts: ["report"]
  live_checks: ["source checked"]
  review: "local review"
  blocked_if_missing: ["source"]

output:
  primary_artifact: "report"
  summary_shape: "summary"
  handoff: "handoff"
```
