# X Bookmark Learning Loop Correction — 2026-05-14

Max correction: bookmark/tool learning runs must not be a flat install report. They should become a categorized learning system that improves Hermes/GStack vertically.

Required behavior:

1. Categorize every downloaded/installed/trialed project in a tree-style ledger, not a flat list. Suggested top-level tree:
   - agent-infra/
   - browser-computer-use/
   - docs-knowledge/
   - security-supply-chain/
   - memory-brain/
   - creative-media/
   - social-growth/
   - local-llm-inference/
   - prompt-redteam/
   - unknown-watch/
2. For each item, record:
   - source/bookmark URL
   - repo/package URL
   - category path
   - install/trial level reached
   - commands run
   - evidence file
   - rating dimensions
   - verdict
   - on/off/remove decision
   - where learning was persisted: skill/reference/manager/wiki/gbrain/issue/PR
3. Use subagents by default for broad bookmark batches. Parent is controller. Parallel lanes should include at least:
   - source/reputation research
   - sandbox install/trial
   - security/supply-chain review
   - verticalization: skill/doc/upstream issue/PR opportunity
4. Try tools in reversible on/off mode where possible. If a tool feels worse than existing Hermes/GStack workflow after a few prompts/tasks, remove it from active use and leave only evidence/reference notes.
5. Treat official/big-supported tools seriously even if the first trial looks redundant. Example: Notion `ntn` deserves deeper research because official support and Markdown/database compatibility can matter even when Hermes already has Notion MCP/API tools.
6. Security items get a real lane, not an afterthought: package provenance, postinstall scripts, auth scope, mutating command surface, telemetry, and whether a GitHub issue/PR should be opened upstream.
7. When a tool exposes a gap in Hermes or GStack, prefer vertical improvement over tool sprawl:
   - open/propose a GStack or Hermes issue for missing capabilities,
   - patch/create a Hermes skill/reference,
   - or make an upstream PR when the improvement is clear and bounded.
8. Final report must include the tree ledger path and name concrete durable updates. A report that only says “installed/reviewed” is incomplete.

Default report shape:

```text
X bookmark learning — <date>

Tree:
agent-infra/
  <tool> — verdict — evidence
security-supply-chain/
  <tool> — verdict — issue/PR opportunity
...

Kept active:
- ...
Removed / no active use:
- ...
Vertical improvements:
- Hermes skill patched: ...
- GStack/Hermes issue candidate: ...
- Upstream PR candidate: ...
```
