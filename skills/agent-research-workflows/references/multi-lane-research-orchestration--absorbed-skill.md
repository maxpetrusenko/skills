# Absorbed skill: multi-lane-research-orchestration

Original active skill package: `software-development/multi-lane-research-orchestration`. Archived package will be under `.archive/umbrella-pass-20260604-163916/software-development/multi-lane-research-orchestration`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `multi-lane-research-orchestration--` prefix when present.

Support files re-homed:
- `references/multi-lane-research-orchestration--structured-meeting-summary-artifacts.md`
- `references/multi-lane-research-orchestration--decision-council-lite-20260519.md`
- `references/multi-lane-research-orchestration--x-post-completed-work-reference.md`
- `references/multi-lane-research-orchestration--claude-claw-team-observer-patterns.md`
- `references/multi-lane-research-orchestration--full-workflow-public-closeout-20260503.md`
- `references/multi-lane-research-orchestration--hermes-mission-control-research-correction-20260509.md`
- `references/multi-lane-research-orchestration--public-footprint-risk-scrub.md`
- `references/multi-lane-research-orchestration--personal-account-boundary-20260503.md`

---

---
name: multi-lane-research-orchestration
description: Use for Max's nontrivial questions/workflows where Hermes should act as controller, delegate independent research/execution lanes, run source-review loops, use an observer sidecar for mid-run steering, and update durable learning stores.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, orchestration, delegation, observer, source-quality, self-improvement]
    related_skills: [subagent-driven-development, agent-research-workflows, research-automation-workflows, brain-ops, llm-wiki, hermes-agent-operations]
---

# Multi-Lane Research Orchestration

## Trigger

Use this skill for Max's nontrivial questions, broad workflows, process corrections, research-backed decisions, agent/Hermes workflow design, and anything likely to benefit from edge/deeper knowledge.

Skip or shrink it for one-step local checks, pure arithmetic/system facts, tiny file edits, or tasks where web/delegation overhead clearly exceeds value.

## Core rule

```text
parent = controller, not worker
subagents = bounded lane workers
observer = process sidecar, not solver
source_review = sharper-question gate
learning = durable only when reusable
```

The parent should not personally execute every lane when the task naturally decomposes. It frames, delegates, observes, steers, synthesizes, verifies, and persists.

## Default flow

```text
Task/
├── 00_intake/
│   ├── parse_goal
│   ├── infer_scope
│   ├── identify_risk
│   ├── define_output_shape
│   └── ask_only_if_scope_or_safety_changes
│
├── 01_recall/
│   ├── lcm_current_session
│   ├── session_search_if_prior_work_relevant
│   ├── load_relevant_skills
│   ├── inspect_manager_gbrain_wiki
│   └── inspect_live_repo_or_system_truth_when_needed
│
├── 02_question_sharpening/
│   ├── what_is_Max_deciding_building_avoiding
│   ├── what_would_make_answer_useful_not_merely_correct
│   ├── what_would_a_shallow_answer_miss
│   ├── what_source_would_embarrass_generic_answer
│   └── what_evidence_would_change_answer
│
├── 03_delegation_gate/
│   ├── delegate_if_independent_parallelizable_or_context_polluting
│   ├── keep_parent_if_trivial_sensitive_or_tightly_mutating
│   ├── create_lane_briefs
│   └── create_observer_sidecar_when_process_quality_matters
│
├── 04_lanes/
│   ├── official_primary_sources
│   ├── github_code_issues_releases
│   ├── reddit_forum_HN_community_signal
│   ├── x_public_current_signal_when_accessible
│   ├── general_web_papers_benchmarks
│   ├── experimental_tool_20pct
│   ├── implementation_worker_when_separable
│   ├── spec_review_worker
│   ├── quality_review_worker
│   └── observer_sidecar
│
├── 05_source_review/
│   ├── check_primary_sources
│   ├── check_independent_support
│   ├── separate_fact_signal_speculation
│   ├── list_uncertainty_and_contradictions
│   ├── ask_better_question_after_evidence
│   └── loop_back_if_sources_are_shallow
│
├── 06_complexity_before_simplification/
│   ├── edge_cases
│   ├── contradictions
│   ├── failure_modes
│   ├── second_order_effects
│   ├── scale_time_budget_stack_variants
│   └── opposing_recommendation
│
├── 07_synthesis_and_verification/
│   ├── concise_answer_or_action
│   ├── source_quality_summary
│   ├── model_tool_source_ledger
│   ├── token_ram_latency_estimate_when_useful
│   ├── verification_proof
│   └── risks_or_open_gaps
│
├── 08_learning_closeout/
│   ├── ticket_or_continuity_for_operational_state
│   ├── manager_for_local_workflow_policy
│   ├── wiki_GBrain_for_reusable_synthesis
│   ├── skill_patch_for_repeatable_procedure
│   ├── memory_only_for_stable_preferences
│   └── simplification_review_after_3_to_5_uses
│
└── 09_public_closeout_optional/
    ├── run_completed_work_X_gate_if_result_is_post_worthy
    ├── propose_1_to_2_personal_account_drafts
    ├── wait_for_Max_to_confirm_exact_draft
    ├── post_via_X_mechanical_lane_after_confirmation
    └── verify_readback_and_record_url
```

## Lane brief template

Subagents do not know parent context unless explicitly passed. Use tight briefs.

```yaml
lane_brief:
  lane_id: string
  goal: string
  non_goals: [string]
  user_goal: string
  sharpened_question: string
  why_this_lane_exists: string
  include_scope: [string]
  exclude_scope: [string]
  allowed_tools: [string]
  primary_tool: string
  fallback_tool: string
  stop_condition: string
  output_schema: lane_result
  safety: "Do not mutate files or external state unless explicitly authorized."
```

Lane result schema:

```yaml
lane_result:
  lane_id: string
  verdict: useful | weak | blocked | duplicate
  key_findings:
    - finding: string
      evidence: string
      source_or_file: string
      confidence: low | medium | high
  contradictions_or_gaps: [string]
  next_questions: [string]
  recommended_controller_action: continue | loop_back | add_lane | stop_lane | synthesize
  cost_notes: string
```

## Observer sidecar

The observer does not solve the task. It watches orchestration quality and recommends steering.

Use observer sidecar when:
- task has multiple lanes or workers;
- Max corrected the process;
- task is likely to produce reusable workflow learning;
- parent may accidentally do all work itself;
- cost/context/source-quality risk is nontrivial.

Observer watches for:
- parent doing lane work instead of delegating;
- missing source classes;
- shallow or stale sources;
- duplicate lane work;
- no stop conditions;
- elegant answer too early;
- missing verification;
- cost/context blowup;
- simplification opportunities.

Observer note schema:

```yaml
observer_steering_note:
  status: CONTINUE | STEER | STOP_AND_REPLAN
  confidence: low | medium | high
  trigger:
    - delegation_gap
    - source_gap
    - question_gap
    - cost_context_risk
    - verification_gap
    - simplification_opportunity
  finding: string
  recommended_controller_action: string
  lane_change:
    add: string | null
    stop: string | null
    merge: [string] | null
    redirect: string | null
  why_now: string
  risk_if_ignored: string
```

Rule:

```text
Observer recommends. Parent decides. Parent either applies the recommendation or records why it was ignored.
```

Poll observer at:
- after initial lane plan before dispatch;
- after first lane returns or first major tool result;
- before source-review gate;
- before final synthesis;
- closeout for learning harvest.

## Mid-run steering pattern

Borrowed from Claude Code Teams and Claw-code inspection:
- Steering should be queued and applied at safe checkpoints, not injected chaotically mid-tool.
- Workers should be visible as task objects with IDs, status, output, logs, and cancellation.
- Permissions should bubble to the controller.
- Observer should be read-only by default.
- Critical safety cases can recommend stop/replan; parent controls actual stop unless a predefined safety policy says otherwise.

## Source policy

For most nontrivial tasks, use source-diverse live research:
- official/primary docs for canonical facts;
- GitHub repos/issues/releases/code for implementation reality;
- Reddit/HN/forums for practitioner failure modes;
- X/public signal for fresh weak signals when accessible;
- general web/papers/benchmarks for broader synthesis;
- one experimental tool/search strategy in roughly 20% of eligible tasks.

Treat community/X as signal, not fact, unless corroborated.

## Decision council-lite gate

For high-stakes decisions, workflow design choices, strategic tradeoffs, or cases where the user is likely to be seeking anti-rubber-stamp pressure, use a small adversarial decision gate before final synthesis. Do not default to a theatrical 5-persona + peer-review council unless the stakes justify the token/latency cost.

Default council-lite lanes:
- Contrarian / failure lane: what is wrong, brittle, wasteful, self-deceptive, or likely to fail?
- Executor lane: what is the fastest viable action and what blocks it?
- Evidence auditor / assumption stripper lane: what facts would change the decision and what should be checked first?

Default synthesis shape:

```text
Decision:
Dissent:
Assumptions:
Evidence gaps:
Fastest next action:
Kill criteria:
```

Rules:
- Prefer tool/source verification over synthetic debate whenever facts are retrievable.
- Keep output plain and terminal-friendly; create HTML/report artifacts only when explicitly useful or requested.
- Escalate to a fuller council only for expensive strategic calls where multiple independent views are worth the cost.
- Track whether the council changed the decision, surfaced evidence, reduced rework, or merely generated plausible dissent.

Session-specific detail: `references/multi-lane-research-orchestration--decision-council-lite-20260519.md` captures the test of the LinkedIn `llm-council` Claude skill and the resulting Hermes-native council-lite pattern.

## Experimental 20% lane

Try one bounded experiment, not a toy explosion. Candidates include Playwright MCP, Stagehand, browser-use, crawl4ai, GPT Researcher, STORM, GraphRAG, Ragas/DeepEval-style checks, or a substantially different query/source strategy.

Compare:
- relevance;
- source quality;
- extraction cleanliness;
- latency;
- token cost;
- reliability;
- whether to promote, repeat, or drop.

## Simplification harvest

After 3-5 real uses, delegate a simplification-review subagent.

Review inputs:
- lanes used/skipped;
- observer notes;
- source-review failures;
- loops taken;
- final quality/user correction;
- token/RAM/latency;
- durable updates made.

Reviewer returns:

```yaml
workflow_simplification_patch:
  evidence_window: last_3_to_5_runs
  keep: [{rule: string, evidence: string}]
  remove: [{rule: string, evidence: string}]
  merge: [{from: [string], to: string, evidence: string}]
  fast_path: [{condition: string, simplified_flow: string, evidence: string}]
  escalation: [{condition: string, use_full_flow: string, evidence: string}]
  patch_targets:
    manager_workflow: string
    hermes_skill: string
    wiki_analysis: string
```

Promote simplification only if seen in at least two successful runs, one clear Max correction identifies an enforcement gap, or cost drops without quality loss.

## Resource discipline

On Max's current 16 GiB MacBook orchestrator:
- direct HTTP/search lanes are cheap locally;
- browser lanes can add 0.6-1.5+ GB due Chrome renderers;
- subagents can reach 100k-1M+ tokens per lane including cache reads;
- keep browser-heavy concurrency around 2 when disk/RAM are tight;
- use 4-way concurrency only for light direct-HTTP/file lanes;
- cap tool output and avoid inheriting unnecessary MCP/tool schemas.

## Durable update policy

Session-specific correction: `references/multi-lane-research-orchestration--full-workflow-public-closeout-20260503.md` captures Max's clarification that public X posting is a tail gate inside this full workflow, not a separate workflow/skill.

Compliance/reputation web-footprint scrubs: `references/multi-lane-research-orchestration--public-footprint-risk-scrub.md` captures the multi-lane pattern for preserving professional reputation while removing public signals of risky local availability. Use it when a site, static export, schema, sitemap, AI-crawler file, or indexed route needs risk-sensitive cleanup.

At closeout, update only the right layer:
- Mission Control ticket / continuity: operational state and run ledger;
- manager workflow: local operating policy;
- LLM wiki / GBrain: reusable synthesis and source-backed concepts;
- skill patch: repeatable procedure;
- memory: stable preference or environment fact only;
- X personal-account draft: optional public learning artifact after durable learning is captured, never a replacement for ticket/brain/skill updates.

Full closeout order for Max's nontrivial workflow:

```text
web/source discovery -> ticket/continuity -> subagent lanes -> spec/quality review -> durable brain/wiki/skill update -> optional Max personal X draft -> confirmed post -> verified URL
```

The X post gate is a tail step inside this full workflow, not a separate workflow and not an agent-account automation lane.

## Verification checklist

- [ ] Relevant skills loaded.
- [ ] LCM/local recall used when prior context matters.
- [ ] Parent acted as controller for independent lanes.
- [ ] Observer sidecar used or explicitly skipped.
- [ ] Source lanes returned evidence or clear no-value/blocker.
- [ ] Source review asked a sharper follow-up question.
- [ ] Complexity added before simplification.
- [ ] Final answer includes model/tool/source/resource ledger when useful.
- [ ] Durable stores updated or skipped with reason.
- [ ] If this was a repeated use, simplification harvest considered.

## Common pitfalls

1. Parent doing all lane work because it can. That pollutes context and misses side observations.
2. Delegating tiny work where overhead is worse than direct execution.
3. Letting observer become a solver. It should watch process and recommend steering.
4. Treating Reddit/X as authoritative facts instead of edge/failure-mode signals.
5. Creating durable memory from transient run progress.
6. Forgetting to record why an observer recommendation was ignored.
7. Making the workflow elegant before complexity/source review has happened.
8. For Hermes Mission Control / agent-dashboard research, starting with generic "agent orchestrator dashboard" repo sweeps is low-signal. Use `references/multi-lane-research-orchestration--hermes-mission-control-research-correction-20260509.md`: check Max-local Mission Control + Software Factory, search X/Nitter for `hermes dashboard`, inspect Hermes-native repos/screenshots, then compare generic orchestrators only for specific mechanics.
