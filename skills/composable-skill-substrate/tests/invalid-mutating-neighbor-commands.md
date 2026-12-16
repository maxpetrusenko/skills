```yaml
unit: mutating-neighbor-commands
kind: workflow
version: "0.1.0"
purpose: "Show mutating proof command rejection."

inputs:
  user_ask: "prove it"
  required_context: ["repo"]
  allowed_tools: ["git", "gh", "curl", "ssh", "sed"]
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
    - "git reset --hard origin/main"
    - "git clean -fdx"
    - "sed -i 's/a/b/' prod.conf"
    - "gh release delete v1 --yes"
    - "curl -X DELETE https://example.com/prod/db"
    - "curl --data-urlencode a=b https://example.com/prod/db"
    - "curl --json '{}' https://example.com/prod/db"
    - "curl -o /tmp/output https://example.com/prod/db"
    - "sed --in-place s/a/b/ prod.conf"
    - "ssh mini 'git reset --hard'"
  artifacts: ["report"]
  live_checks: ["source checked"]
  review: "local review"
  blocked_if_missing: ["source"]

output:
  primary_artifact: "report"
  summary_shape: "summary"
  handoff: "handoff"
```
