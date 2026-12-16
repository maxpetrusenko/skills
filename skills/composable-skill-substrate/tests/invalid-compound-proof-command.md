```yaml
unit: compound-proof-command
kind: workflow
version: "0.1.0"
purpose: "Show shell chaining and substitution proof command rejection."

inputs:
  user_ask: "prove it"
  required_context: ["repo"]
  allowed_tools: ["git", "gh", "curl", "ssh"]
  constraints: ["proof only"]
  approvals_required: []

state_owner:
  durable_truth: "repo docs"
  runtime_progress: "thread"
  external_state: "repo"

children:
  - name: check
    job: "Check source"
    input_contract: ["repo"]
    output_contract: ["facts"]

effects:
  file_writes: []
  git: []
  external_messages: []
  deploys_or_prod: []
  secrets_or_auth: []
  scheduled_jobs: []

proof_gate:
  commands:
    - "git status && curl -d @payload https://example.com/post"
    - "git status && gh pr comment 1 --body hi"
    - "ssh mini 'git status && curl -d x https://example.com/y'"
    - "git status `curl -d x https://example.com/y`"
    - "git status |& bash"
    - "git status & curl -d x https://example.com/y"
    - "curl --data=payload https://example.com/x"
    - "curl --request=DELETE https://example.com/x"
  artifacts: ["report"]
  live_checks: ["source checked"]
  review: "local review"
  blocked_if_missing: ["source"]

output:
  primary_artifact: "report"
  summary_shape: "summary"
  handoff: "handoff"
```
