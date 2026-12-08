# Rules to checks (Step 2b)

Scope: every rule in the agent-facing text that remains after commits 2 to 5 and was reviewed: root `CLAUDE.md` and `AGENTS.md`, and the 7 skills that show use or were converted: research, bizops, plugin-authoring, post-media, visual-studio, agent-teams-exec, ui-ux-pro-max, plus the 5 lint-pointer skills. The other ~470 skills were never opened in 60 days and were not reviewed rule by rule; they remain as inventory only.

Status: CHECK = deterministic check in this repo or in the stored probes, with fail and pass proof. ENFORCED-ELSEWHERE = a hook or script in another repo (manager), not verified from here. DELEGATED = enforced by an official lint config in the consumer repo. NOT-CHECKABLE = reason given.

| source | rule | status | check or reason |
|---|---|---|---|
| CLAUDE.md | Each skill dir has SKILL.md with name and description | CHECK | scripts/check-skills.py (frontmatter); proof check-skills-proof.txt |
| CLAUDE.md / plugin-authoring | Frontmatter name equals directory name | CHECK | scripts/check-skills.py; proof check-skills-proof-2b.txt |
| CLAUDE.md | Paths a skill references must exist | CHECK | scripts/check-skills.py; proof check-skills-proof.txt |
| CLAUDE.md | data/ holds auth state and is never committed | CHECK | scripts/check-skills.py credential-looking filename under data/; proof -2b |
| research, planning-with-files | Referenced shell scripts are runnable | CHECK | scripts/check-skills.py executable bit; proof -2b |
| visual-studio | Do not copy sub-skill content, link to it | CHECK | scripts/check-skills.py near-duplicate bodies >0.95; proof check-skills-proof.txt |
| catalog | Skills must be self-contained, no machine-specific links | CHECK | scripts/check-skills.py symlink check; proof -2b |
| plugin-authoring | name: lowercase letters, digits, hyphens, max 64 | CHECK | scripts/check-skills.py; proof -2b |
| plugin-authoring | name has no reserved word (anthropic, claude) | CHECK | scripts/check-skills.py; proof -2b |
| plugin-authoring | description max 1024 chars | CHECK | scripts/check-skills.py; proof -2b |
| plugin-authoring | no XML tags in name or description | CHECK | scripts/check-skills.py; proof -2b |
| post-media | Render verifies size and duration (ffprobe) and extracts frames | ENFORCED-ELSEWHERE | skills/post-media/bin render step (existing, not changed here) |
| visual-studio | Light theme only, no purple, no emoji | CHECK | eval/probes/explainer-visuals.py light_theme, no_purple, no_emoji (probe ran on 27 outputs; fails on dark outputs, passes on light) |
| visual-studio | No dashes in on-screen copy | CHECK | eval/probes/humanizer.py no_em_dash (pass and fail seen across runs) |
| agent-teams-exec | Spawn admission is automatic, never call fleet admit | ENFORCED-ELSEWHERE | manager repo PreToolUse hook on Agent (UNVERIFIED from this repo) |
| agent-teams-exec | Max 2 teams of 2 teammates plus 1 worker | ENFORCED-ELSEWHERE | manager repo fleet scheduler caps (UNVERIFIED) |
| agent-teams-exec | GUI, browser, repo-write and GPU steps take leases via wrappers | ENFORCED-ELSEWHERE | manager repo fleet-gui, fleet-repo, fleet-gpu wrappers (UNVERIFIED) |
| agent-teams-exec | Denied spawn: do not re-spawn, wait on ticket | ENFORCED-ELSEWHERE | manager repo scheduler ticket flow (UNVERIFIED) |
| agent-teams-exec | Name workers project-task-worker | ENFORCED-ELSEWHERE | manager repo scheduler uses the name as ticket key (UNVERIFIED) |
| bizops | Send rules: quiet hours, CI caps, email draft-only | ENFORCED-ELSEWHERE | manager repo send guards (UNVERIFIED) |
| bizops | Apply unslop before outbound text | ENFORCED-ELSEWHERE | global UNSLOP gate in ~/Desktop/AGENTS.md (UNVERIFIED hook) |
| plugin-authoring | Plugin layout: .claude-plugin/plugin.json, no components inside it, no standard-path fields | NOT-CHECKABLE | no plugin artifact in this repo; belongs in a consumer repo's validator |
| plugin-authoring | Always run /plugin-development:validate before testing | NOT-CHECKABLE | process step with no artifact |
| CLAUDE.md | Always use the wrapper script (venv) for python skills | NOT-CHECKABLE | no artifact; depends on how an agent invokes a command |
| CLAUDE.md | Do not load skills for topics Claude already knows | NOT-CHECKABLE | needs a measurement (this audit), not a static check |
| CLAUDE.md | Skill evaluation criteria (quality, novelty) | NOT-CHECKABLE | needs human taste |
| post-media | Never fake UI the product does not have | NOT-CHECKABLE | no observable artifact |
| post-media | Motion budget per beat | NOT-CHECKABLE | needs human taste |
| post-media | Skills never live under ~/Desktop on the mini | NOT-CHECKABLE | machine state outside this repo |
| visual-studio | Decide intent or NO_IMAGE before drawing | NOT-CHECKABLE | needs human taste |
| visual-studio | Do not edit upstream-managed skills (hyperframes*, media-use) | NOT-CHECKABLE | those skills are not in this repo |
| visual-studio | Do not render when disk is under 2 GB free | NOT-CHECKABLE | runtime guard; candidate for a hook in manager repo |
| visual-studio | Director lines before render, two review rounds max | NOT-CHECKABLE | process order with no artifact |
| bizops | Run bizops-context first | NOT-CHECKABLE | session behavior with no artifact here |
| bizops | Keep raw phone numbers, emails and payment details out of shared notes | NOT-CHECKABLE | scan would need the manager repo's notes, not this repo |
| ui-ux-pro-max | Always start with --design-system | NOT-CHECKABLE | process order with no artifact |
| ui-ux-pro-max | UI pre-delivery checklist (no emoji icons, cursor-pointer, hover states, no horizontal scroll) | NOT-CHECKABLE | applies to a consumer's HTML; would need html-validate or stylelint there |
| nestjs / react / react-native / expo / vue | Lint rules (hooks, a11y, strict TS, framework rules) | DELEGATED | official ESLint configs named in each SKILL.md; checks run in the consumer repo |
| nestjs / react / react-native / expo / vue | Lint rules for Next.js build, Expo doctor, vue-tsc | DELEGATED | same, tool commands named in SKILL.md |
| nestjs-best-practices | Module boundaries, thin controllers, injectable interfaces | NOT-CHECKABLE | needs human taste |
| vercel-react-best-practices | Remove waterfalls, cut client JS, measure before memoizing | NOT-CHECKABLE | needs profiling and taste |
| react-native-best-practices | FlashList, UI-thread animation, startup and memory budgets | NOT-CHECKABLE | needs profiling on device |
| vercel-react-native-skills | FlashList, expo-image, release-build testing | NOT-CHECKABLE | needs device test |
| vue-best-practices | Composables, Pinia, shallowRef after profiling | NOT-CHECKABLE | needs human taste |

## Counts

- Rules: 44
- CHECK: 13
- ENFORCED-ELSEWHERE: 8 (UNVERIFIED from this repo)
- DELEGATED: 2
- NOT-CHECKABLE: 21 = 48% (target <= 20%: NOT met)

The target is missed. Most NOT-CHECKABLE rows are process or taste rules, or rules about artifacts that live in consumer repos (plugins, UI HTML) or on the fleet (hooks in the manager repo). Following up there, not here, would convert the disk-guard, plugin-layout, PII and UI-checklist rows.

## NOT-A-RULE (facts kept as prose, not counted)

- agent-teams-exec: measured limits table (mini 16 GB, 10 cores, benchmark 2026-12-05), host modes, operator commands, status page URL, priority classes.
- bizops: owner routing table, source-of-truth path, edit procedure.
- research: Tavily OAuth and API-key setup, usage examples.
- ui-ux-pro-max: default stack html-tailwind, stack list, data search domains.
- post-media: formats and dimensions, output paths, JSON spec examples.
- visual-studio: where Hermes-owned skills live, sub-skill routing table.
- CLAUDE.md and AGENTS.md: install paths, loader flags, external skill sources, project overview.
