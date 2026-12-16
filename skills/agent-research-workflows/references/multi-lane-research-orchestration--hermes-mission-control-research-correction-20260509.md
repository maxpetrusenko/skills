# Hermes Mission Control research correction — 2026-05-09

## Trigger
Use when researching Hermes Mission Control / agent dashboards / software factories / multi-agent cockpits for Max.

## What went wrong
A generic search for "agent orchestrator dashboard" over-weighted broad Claude/Codex orchestration repos and under-weighted Hermes-native ecosystem signal. Max corrected the research as low-signal and supplied better anchors.

## Correct source order
1. Search X/Nitter for `hermes dashboard` first. Current Hermes UI/ecosystem signal is strongest there.
2. Inspect Max-local facts before recommending external repos:
   - `/Users/maxpetrusenko/Desktop/Projects/mission-control`
   - `/Users/maxpetrusenko/Desktop/Gauntlet/software-factory`
   - `/Users/maxpetrusenko/Desktop/AGENTS.md`
   - `/Users/maxpetrusenko/Desktop/Projects/manager/brain/shared/ops/factory-dispatch.md`
3. Inspect Hermes-native repos/screenshots before generic multi-agent tools:
   - `xaspx/hermes-control-interface`
   - `builderz-labs/mission-control`
   - `Agent-3-7/hermes-agent-mission-control` / Minions
   - `dodo-reach/hermes-desktop`
   - `awizemann/scarf`
   - `nesquena/hermes-webui`
   - `outsourc-e/hermes-workspace`
   - `Kori-x/hermes-dashboard`
   - `0xNyk/awesome-hermes-agent`
4. Only then compare generic/cross-agent orchestrators:
   - `ComposioHQ/agent-orchestrator`
   - `preset-io/agor`
   - `daintreehq/daintree`
   - `mixpeek/amux`
   - `lanegrid/agtrace`

## Anchors Max supplied
- X search: `https://x.com/search?q=hermes%20dashboard&src=typed_query`
- Screenshot: `https://github.com/xaspx/hermes-control-interface/blob/main/docs/screenshots/dark/01-home.png`
- DODOREACH Hermes Desktop: `https://x.com/DODOREACH/status/2045173164779438148`
- builderz Mission Control: `https://github.com/builderz-labs/mission-control`
- nyk_builderz screenshot/status: `https://x.com/nyk_builderz/status/2029515375214498208/photo/1`
- Uzi Hermes Mobile: `https://x.com/uzairansar/status/2051639570316337313`
- Agent-3-7 Minions: `https://github.com/Agent-3-7/hermes-agent-mission-control`

## Verified local facts from this session
- Local Mission Control exists at `/Users/maxpetrusenko/Desktop/Projects/mission-control`.
- Local Software Factory exists at `/Users/maxpetrusenko/Desktop/Gauntlet/software-factory`.
- `Desktop/AGENTS.md` says non-trivial project work must route through manager + Mission Control factory dispatch.
- Software Factory has Athena/PM/Worker hierarchy, 7-phase pipeline, Ralph Loop, self-eval, CI, QA, PM decision, worker teardown.

## Product conclusion
Do not recommend replacing Max's local stack with a generic orchestrator. The stronger answer is:
- local Mission Control + Software Factory = source of truth and execution doctrine;
- builderz-labs/mission-control = broad dashboard/governance benchmark;
- Agent-3-7/Minions = Hermes-native task heartbeat/review/cron UX;
- xaspx/HCI = Hermes admin shell + status/usage/RBAC UX;
- Hermes Desktop / Scarf / Hermes Mobile / WebUI = native/mobile/chat UX references;
- Composio AO = worktree/PR/CI repair mechanics only.

## UI lessons
Use a 3-zone shell:
- left: projects / missions / agents / sessions;
- center: mission board or active chat/session timeline;
- right: inspector with logs, files, diff, context ring, cost, run history, approvals.

Home cards should surface fleet health, active missions, workers by status, Needs Max, Ready for Review, token/cost/context pressure, cron/heartbeat state, and recent completions.

## Pitfall
For Hermes ecosystem research, broad GitHub star counts are a trap. Hermes-native screenshot/UI/X signal beats generic "AI agent dashboard" search results.