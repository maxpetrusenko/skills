# Bad vs Good: Prompt Blob To Unit

## Bad

```text
Research this, ask Hermes, make it useful, update memory, maybe post it, and make sure future agents know what to do.
```

Why it fails:

- no unit boundary;
- hidden inputs;
- no state owner;
- risky effects mixed with analysis;
- no proof gate;
- output shape unclear.

## Good

```yaml
unit: research-to-learning-note
kind: workflow
purpose: "Convert one external signal into a verified reusable learning note."

inputs:
  user_ask: "Analyze source and extract reusable lesson"
  required_context:
    - "source URL or file"
    - "target domain"
    - "allowed side effects"
  allowed_tools:
    - "source reader"
    - "official docs search"
    - "Hermes /learn"
  constraints:
    - "draft only unless posting is approved"
  approvals_required: []

state_owner:
  durable_truth: "manager brain or skill registry after approval"
  runtime_progress: "thread and output artifact"
  external_state: "source URL/file"

children:
  - name: source-reader
    job: "Extract source facts"
    input_contract: ["source URL or file"]
    output_contract: ["facts", "quotes", "source links"]
  - name: lesson-mapper
    job: "Map facts to reusable principle"
    input_contract: ["facts", "domain"]
    output_contract: ["thesis", "limits", "primary docs"]
  - name: note-writer
    job: "Write reusable note"
    input_contract: ["thesis", "evidence"]
    output_contract: ["Markdown artifact"]

effects:
  file_writes: ["Markdown artifact"]
  git: []
  external_messages: []
  deploys_or_prod: []
  secrets_or_auth: []
  scheduled_jobs: []

proof_gate:
  commands:
    - "bird read https://x.com/thdxr/status/2069933148767400094"
    - "sed -n '1,160p' outputs/react-as-compositional-substrate-plan.md"
    - "rg -n \"(sk-[A-Za-z0-9]{20,}|BEGIN [A-Z ]*PRIVATE KEY)\" outputs/react-as-compositional-substrate-plan.md"
  artifacts: ["Markdown artifact"]
  live_checks: ["source reachable"]
  review: "second-pass review"
  blocked_if_missing: ["source unavailable", "no evidence"]

output:
  primary_artifact: "Markdown note"
  summary_shape: "thesis, evidence, use, proof, gaps"
  handoff: "verified paths and non-verified areas"
```
