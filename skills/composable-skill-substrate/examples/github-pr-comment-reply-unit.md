# Golden Example: GitHub PR Comment Reply Drafting

```yaml
unit: github-pr-comment-reply-drafter
kind: workflow
version: "0.1.0"
purpose: "Monitor GitHub pull request comments, draft maintainer replies, require explicit human approval before sending, and save a handoff with proof commands."

inputs:
  user_ask: "Monitor PR comments, draft maintainer replies, do not send anything without approval, and save a handoff with proof commands."
  required_context:
    - "GitHub owner, repository, and pull request number or URL"
    - "Local checkout path when code inspection or test proof is needed"
    - "Maintainer tone and any repository-specific contribution rules"
    - "Approval destination for draft review, such as the current Hermes thread"
  allowed_tools:
    - "gh pr view --comments --json number,title,url,author,comments,reviews,reviewThreads"
    - "gh api graphql for review thread resolution state when REST summary is insufficient"
    - "git status --short and git diff --stat for local workspace safety checks"
    - "read_file and search_files for referenced code paths"
    - "write_file for the local handoff artifact"
  constraints:
    - "Draft only; never post GitHub comments, review replies, or issue comments before explicit human approval"
    - "Separate observed maintainer comments from inferred intent"
    - "Quote or link every comment that receives a drafted reply"
    - "Keep reply drafts concise, maintainer-toned, and scoped to the comment being answered"
    - "Do not mark comments resolved unless explicitly approved as a separate action"
  approvals_required:
    - effect: "external GitHub PR comment, review reply, review submission, or thread resolve mutation"
      granted_by: "Max"
      evidence: "thread://current explicit approval message before execution"
    - effect: "secrets_or_auth use of existing gh authenticated GitHub session"
      granted_by: "Max"
      evidence: "thread://current explicit approval message before execution"
    - effect: "scheduled recurring PR monitoring job"
      granted_by: "Max"
      evidence: "thread://current explicit approval message before execution"

state_owner:
  durable_truth: "GitHub PR comments and review threads are the source of truth; local handoff artifact records draft state and proof commands"
  runtime_progress: "Hermes session task list plus the generated handoff artifact"
  external_state: "GitHub pull request conversation, review threads, CI status, and repository branch state"

children:
  - name: discover-pr-context
    job: "Fetch PR metadata, comments, reviews, review threads, and current status"
    input_contract:
      - "owner/repo and PR number or PR URL"
      - "GitHub authentication available to gh"
    output_contract:
      - "PR title, URL, author, branch, and merge state"
      - "comment and review thread inventory with authors, URLs, timestamps, and resolution state"
      - "rate-limit or permission gaps"
  - name: classify-comment-work
    job: "Classify each new or unresolved comment into reply needed, code change needed, no action, or needs human judgment"
    input_contract:
      - "comment inventory from discover-pr-context"
      - "local code context when comments reference files or lines"
    output_contract:
      - "per-comment classification"
      - "evidence links or file paths used for each classification"
      - "open questions that block a safe reply"
  - name: draft-maintainer-replies
    job: "Write approval-ready reply drafts without sending them"
    input_contract:
      - "classified comments"
      - "maintainer tone constraints"
      - "evidence gathered from GitHub and local files"
    output_contract:
      - "draft reply per actionable comment"
      - "reasoning note explaining why the reply is safe"
      - "explicit send command kept disabled for approval stage"
  - name: save-pr-handoff
    job: "Persist the monitoring state, drafts, approvals needed, proof commands, and blocked items"
    input_contract:
      - "PR context"
      - "comment classifications"
      - "draft replies"
      - "verification command results"
    output_contract:
      - "Markdown handoff artifact path"
      - "proof commands copied exactly"
      - "approval checklist and unsent external actions"

effects:
  file_writes:
    - "local Markdown handoff artifact under outputs/ or a user-specified handoff path"
  git: []
  external_messages:
    - "GitHub PR comments, review replies, thread resolve mutations, or review submissions only after explicit Max approval"
  deploys_or_prod: []
  secrets_or_auth:
    - "gh uses the existing authenticated GitHub session without printing tokens or secrets"
  scheduled_jobs:
    - "recurring PR monitoring job only when Max explicitly asks to schedule one"

proof_gate:
  commands:
    - "gh pr view 123 --repo OWNER/REPO --comments --json number,title,url,author,comments,reviews,reviewThreads"
    - "gh api graphql -f query='query($owner:String!,$repo:String!,$number:Int!){repository(owner:$owner,name:$repo){pullRequest(number:$number){reviewThreads(first:100){nodes{id,isResolved,path,line,comments(first:20){nodes{id,author{login},body,url,createdAt}}}}}}}' -F owner=OWNER -F repo=REPO -F number=123"
    - "git status --short"
    - "sed -n '1,240p' outputs/github-pr-comment-reply-handoff.md"
    - "rg -n '(gh (pr comment|api graphql|pr review)|mutation|resolveReviewThread)' outputs/github-pr-comment-reply-handoff.md"
  artifacts:
    - "Markdown handoff containing PR URL, comment inventory, draft replies, approval gates, proof commands, and blocked items"
  live_checks:
    - "gh can read the target PR comments and review threads"
    - "handoff file exists and includes no claim that replies were sent"
    - "all external GitHub actions remain unsent until explicit approval is recorded"
  review: "human approval review of the draft replies before any external GitHub write"
  blocked_if_missing:
    - "target PR cannot be read with gh"
    - "review thread details cannot be fetched for comments requiring line context"
    - "maintainer reply requires code/test evidence that has not been inspected"
    - "explicit Max approval is absent for any GitHub write"

output:
  primary_artifact: "approval-ready PR reply handoff Markdown"
  summary_shape: "PR, comment inventory, draft replies, approvals needed, proof commands, unsent actions, blockers"
  handoff: "saved artifact with exact gh/readback commands, comment URLs, reply drafts, approval status, and next operator steps"
```
