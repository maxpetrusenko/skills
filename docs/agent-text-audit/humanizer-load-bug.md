# humanizer failed to load in eval2: cause

Exact tool result, from `eval2/runs/qf7e1.jsonl` (condition A, forced load): the Skill tool call `{"skill":"humanizer","args":"draft.md"}` returned `{"content":"Execute skill: humanizer","is_error":true}` and the skill body was never injected. The same text appeared in all 6 A/B runs.

Isolation tests on the mini (same project, `claude -p --setting-sources project,local --permission-mode acceptEdits`, allowed tools Read Write Edit Grep Glob, Skill not allowed):

| frontmatter variant | Skill tool result |
|---|---|
| original (version, allowed-tools as YAML list) | error `Execute skill: humanizer` |
| allowed-tools as one comma-separated line | error |
| no `version` | error (twice) |
| list without AskUserQuestion | error |
| no allowed-tools | `Launching skill: humanizer`, body injected |
| original frontmatter, harness adds `--allowedTools Skill` (or `Skill(humanizer)`) | `Launching skill: humanizer`, body injected |

Cause: a skill that declares `allowed-tools` needs the Skill tool pre-approved in a headless run; without it the launch is denied and reported as that generic error. `version`, the list format, size and the name are not the cause (name already equals the directory). The eval harness allow-list lacked `Skill`, so skills with `allowed-tools` (41 in this repo, including humanizer and plugin-authoring) could not load, while skills without it (explainer-visuals, frontend-design) loaded. This was a harness defect, not a defect of the humanizer text. eval3 adds `Skill` to the allow-list for every condition.
