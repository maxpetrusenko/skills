```yaml
unit: redirection-proof-command
kind: workflow
version: "0.1.0"
purpose: "Show output redirection and read-tool execution escape rejection."

inputs:
  user_ask: "prove it"
  required_context: ["repo"]
  allowed_tools: ["rg", "git", "curl", "ssh"]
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
    - "rg foo > /etc/passwd"
    - "rg foo >> /etc/passwd"
    - "rg foo 2> /tmp/x"
    - "curl https://example.com > out.json"
    - "curl -OJ https://example.com/file"
    - "curl -sO https://example.com/file"
    - "curl --remote-name https://example.com/file"
    - "curl --remote-name-all https://example.com/file"
    - "curl --output-dir /tmp https://example.com/file"
    - "curl --config curl.conf"
    - "curl -K curl.conf"
    - "curl --dump-header /tmp/headers https://example.com/file"
    - "curl --trace /tmp/trace https://example.com/file"
    - "curl --stderr /tmp/stderr https://example.com/file"
    - "git diff --output=/tmp/x"
    - "git diff -o/tmp/x"
    - "git log -ofile"
    - "git branch evil"
    - "git branch -D main"
    - "git branch -m new"
    - "rg --pre evilscript foo"
    - "rg -zfoo"
    - "rg -ziz foo"
    - "ssh mini 'rg foo > /tmp/x'"
    - "ssh mini 'git diff -o/tmp/x'"
    - "ssh mini 'git branch evil'"
    - "ssh mini 'git branch -D main'"
    - "ssh mini 'curl --remote-name https://example.com/file'"
    - "gh api graphql -F query=@evil.graphql"
    - "gh api graphql --raw-field query=@evil.graphql"
    - "ssh mini 'gh api graphql -F query=@evil.graphql'"
  artifacts: ["report"]
  live_checks: ["source checked"]
  review: "local review"
  blocked_if_missing: ["source"]

output:
  primary_artifact: "report"
  summary_shape: "summary"
  handoff: "handoff"
```
