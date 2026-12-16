# Golden Example: X Post To Learning Note

```yaml
unit: x-post-learning-note
kind: workflow
version: "0.1.0"
purpose: "Turn one X post into a source-grounded learning note and reusable agent instruction."

inputs:
  user_ask: "Review this X post, explain the lesson, ask Hermes for a second pass, and show how agents should use it."
  required_context:
    - "X post URL"
    - "post text and relevant replies from bird"
    - "official docs or primary sources that ground the lesson"
    - "manager/AGENTS and routing rules when changing durable workflow behavior"
  allowed_tools:
    - "bird read/thread/replies"
    - "web or official docs"
    - "hermes -s learn -z"
    - "apply_patch for saved artifacts"
  constraints:
    - "Do not post externally"
    - "Separate live source proof from inference"
    - "Save user-facing deliverables under outputs when in projectless Codex"
  approvals_required: []

state_owner:
  durable_truth: "manager brain or local skill registry after Max asks to make it durable"
  runtime_progress: "Codex/Hermes thread and local output artifact"
  external_state: "X post remains source of truth for quoted post content"

children:
  - name: read-source
    job: "Fetch the post and replies"
    input_contract:
      - "X URL"
    output_contract:
      - "post text"
      - "reply clusters"
      - "source URL"
  - name: map-docs
    job: "Find primary docs that support the systems lesson"
    input_contract:
      - "lesson hypothesis"
    output_contract:
      - "source links"
      - "fact vs inference notes"
  - name: hermes-second-pass
    job: "Ask Hermes with /learn for a second-pass note"
    input_contract:
      - "source post"
      - "lesson angle"
      - "doc list"
    output_contract:
      - "thesis"
      - "checklist"
      - "durable learning"
  - name: save-artifact
    job: "Save the reusable note"
    input_contract:
      - "Hermes output"
      - "source links"
    output_contract:
      - "Markdown artifact path"
      - "verification result"

effects:
  file_writes:
    - "outputs/*.md or skills/* only when creating a reusable artifact"
  git: []
  external_messages: []
  deploys_or_prod: []
  secrets_or_auth: []
  scheduled_jobs: []

proof_gate:
  commands:
    - "bird read https://x.com/thdxr/status/2069933148767400094"
    - "hermes -s learn -z \"Create a reusable learning note titled React as Compositional Substrate from https://x.com/thdxr/status/2069933148767400094\""
    - "sed -n '1,220p' outputs/hermes-learn-react-substrate.md"
    - "rg -n \"(sk-[A-Za-z0-9]{20,}|BEGIN [A-Z ]*PRIVATE KEY)\" outputs/hermes-learn-react-substrate.md"
  artifacts:
    - "saved Markdown note"
  live_checks:
    - "post URL readable"
    - "official docs linked"
  review: "second pass from Hermes or subagent rating"
  blocked_if_missing:
    - "source post cannot be read"
    - "no primary docs found"
    - "Hermes output not grounded"

output:
  primary_artifact: "learning note Markdown"
  summary_shape: "thesis, evidence, how agents use it, proof, gaps"
  handoff: "what changed, what was verified, what remains unenforced"
```
