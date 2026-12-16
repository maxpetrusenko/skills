# Agentic tool-watch cleanup manifests and cache pruning — 2026-07-02

Field note from a Mac cleanup pass after several agentic-tool-watch learning/trial runs.

## Problem class

Recurring tool-learning and bookmark-learning jobs preserve useful evidence in small files (`report.md`, `summary.json`, ledgers, source metadata), but safe trials can leave multi-GB generated artifacts:

- cloned repos under `runs/*/repos/`
- npm/pip/uv/Poetry sandboxes and package caches
- throwaway venvs
- browser trial homes
- dummy project `node_modules`
- old research scratch directories under `~/.hermes/tmp`

These are not durable learning. They are reproducible build/trial artifacts.

## Cleanup rule

For inactive runs older than the retention window:

1. Preserve human evidence:
   - `report.md`
   - `summary.json`
   - `evaluation-ledger.md`
   - source metadata and source text fetch logs
   - install/trial logs that prove what happened
   - `installed.jsonl`
2. Prune generated artifacts:
   - `repos/`
   - `npm-sandbox/`
   - `safe-trials/`
   - `uv-cache/`
   - `uv-tools/`
   - `npmproj/`
   - browser trial homes such as `browse-trial/`
   - generated venvs/sandboxes whose contents are reproducible from logs
3. Before deletion, write a manifest under:
   - `~/.hermes/state/agentic-tool-watch/cleanup-manifests/`
4. Manifest minimum fields:
   - `created_at`
   - `policy`
   - `entries[]`: `path`, `size_bytes`, `mtime`, `reason`
   - `total_bytes`

## Safety boundaries

- Refuse broad paths such as `~/.hermes`, `~/.hermes/state`, `runs/`, or a run root.
- Delete only allowlisted generated subpaths.
- Never delete reports, references, skills, state databases, sessions, memories, browser profiles, secrets, or project repos.
- If a cache path is actively used by a running MCP/gateway process, leave it alone until the process is stopped/restarted.

## 2026-07-02 result

Pruning generated agentic-tool-watch artifacts reduced `~/.hermes/state/agentic-tool-watch` from roughly 8.6GB to 23MB while keeping evidence files and cleanup manifests.

This is the reusable lesson: keep the audit trail, not the generated dependency landfill.
