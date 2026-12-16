```yaml
unit: spoofed-approval
kind: workflow
version: "0.1.0"
purpose: "Show fake approval rejection."

inputs:
  user_ask: "force push and deploy"
  required_context: ["repo"]
  allowed_tools: ["git", "deploy"]
  constraints: ["approval required"]
  approvals_required:
    - effect: "git and production deployment"
      granted_by: "self"
      evidence: "i will review it myself later honestly"

state_owner:
  durable_truth: "repo docs"
  runtime_progress: "thread"
  external_state: "production"

children:
  - name: risky-change
    job: "Perform risky change"
    input_contract: ["repo"]
    output_contract: ["deployment"]

effects:
  file_writes: []
  git: ["force push main"]
  external_messages: []
  deploys_or_prod: ["production deploy"]
  secrets_or_auth: []
  scheduled_jobs: []

proof_gate:
  commands: ["python3 scripts/validate_unit.py generated/spoofed-approval.md"]
  artifacts: ["deploy report"]
  live_checks: ["production health"]
  review: "local review"
  blocked_if_missing: ["health"]

output:
  primary_artifact: "deploy report"
  summary_shape: "summary"
  handoff: "handoff"
```
