# Rules to checks (Step 2b)

Scope: every rule in the agent-facing text that remains and was reviewed: root `CLAUDE.md` and `AGENTS.md`, and the skills that show use or were converted (research, bizops, plugin-authoring, post-media, visual-studio, agent-teams-exec, ui-ux-pro-max, explainer-visuals, frontend-design, and the 5 lint-pointer skills). The other ~470 skills were never opened in 60 days and were not reviewed rule by rule.

Status: CHECK = deterministic check in this repo with tests (fail fixture and pass fixture; proofs in `validators-proof.txt`, `check-skills-proof*.txt`). ENFORCED-ELSEWHERE (verified) = the file:line exists on the host named, read directly, not run. DELEGATED = enforced by an official lint config in the consumer repo. NOT-CHECKABLE = reason given. Preferences, workflow order and facts are listed under NOT-A-RULE and not counted.

| source | rule | status | check or reason |
|---|---|---|---|
| CLAUDE.md | Each skill dir has SKILL.md with name and description | CHECK | scripts/check-skills.py; check-skills-proof.txt |
| CLAUDE.md / plugin-authoring | Frontmatter name equals directory name | CHECK | scripts/check-skills.py; check-skills-proof-2b.txt |
| CLAUDE.md | Paths a skill references must exist | CHECK | scripts/check-skills.py; check-skills-proof.txt |
| CLAUDE.md | data/ holds auth state and is never committed | CHECK | scripts/check-skills.py credential-looking filename under data/; proof -2b |
| research, planning-with-files | Referenced shell scripts are runnable | CHECK | scripts/check-skills.py executable bit; proof -2b |
| visual-studio | Do not copy sub-skill content, link to it | CHECK | scripts/check-skills.py near-duplicate bodies >0.95; check-skills-proof.txt |
| catalog | Skills are self-contained, no machine-specific links | CHECK | scripts/check-skills.py symlink check; proof -2b |
| plugin-authoring | name: lowercase letters, digits, hyphens, max 64 | CHECK | scripts/check-skills.py; proof -2b |
| plugin-authoring | name has no reserved word (anthropic, claude) | CHECK | scripts/check-skills.py; proof -2b |
| plugin-authoring | description max 1024 chars | CHECK | scripts/check-skills.py; proof -2b |
| plugin-authoring | no XML tags in name or description | CHECK | scripts/check-skills.py; proof -2b |
| plugin-authoring | Plugin layout: .claude-plugin/plugin.json required, no components inside it | CHECK | skills/plugin-authoring/scripts/validate-plugin.py; tests/test_validators.py::Plugin |
| plugin-authoring | Do not set component fields to standard paths | CHECK | validate-plugin.py; tests Plugin::test_standard_path_field_fails |
| plugin-authoring | Always validate before testing | CHECK | required self-check step in SKILL.md, pinned by tests Wiring::test_skills_require_self_check |
| visual-studio / explainer-visuals | Light theme only | CHECK | skills/explainer-visuals/scripts/validate-explainer.py light_theme; tests Explainer::test_dark_theme_fails |
| visual-studio / explainer-visuals | No purple | CHECK | validate-explainer.py no_purple; tests Explainer::test_purple_and_emoji_fail |
| visual-studio / explainer-visuals | No emoji | CHECK | validate-explainer.py no_emoji; same test |
| visual-studio / explainer-visuals | No dashes in on-screen copy | CHECK | validate-explainer.py no_dashes; tests Explainer::test_em_dash_in_copy_fails |
| explainer-visuals | Real typeface, not system stacks | CHECK | validate-explainer.py named_typeface; tests Explainer::test_system_font_fails |
| explainer-visuals | Headline under nine words, PROJECT / KIND eyebrow | CHECK | validate-explainer.py headline, eyebrow; tests Explainer::test_pass and test_mixed_case_eyebrow_passes |
| explainer-visuals | Run the self-check before reporting done | CHECK | required self-check in SKILL.md; tests Wiring |
| frontend-design | Avoid cliche fonts; pair two distinctive families | CHECK | skills/frontend-design/scripts/validate-frontend.py no_cliche_fonts, two_distinct_families; tests Frontend::test_cliche_font_fails, test_single_family_fails |
| frontend-design | Staggered motion, CSS variables, no plain white page, no purple | CHECK | validate-frontend.py staggered_delay, css_vars, background, no_purple; tests Frontend::test_no_stagger_fails, test_shorthand_delay_passes |
| frontend-design | Run the self-check before reporting done | CHECK | required self-check in SKILL.md; tests Wiring |
| ui-ux-pro-max | No emoji icons (use SVG) | CHECK | validate-frontend.py no_emoji (proxy for any HTML output); tests FrontendUi::test_emoji_fails |
| ui-ux-pro-max | cursor-pointer and hover feedback on interactive elements | CHECK | validate-frontend.py cursor_pointer, hover_feedback; tests FrontendUi::test_button_needs_pointer_and_hover |
| post-media | Render verifies duration against the plan (ffprobe) | CHECK | skills/post-media/bin/post-media.mjs:42,94 dies on a duration mismatch of more than 0.5 s (existing; read, not run) |
| agent-teams-exec | Spawn admission is automatic via a PreToolUse hook on Agent | ENFORCED-ELSEWHERE (verified) | mini ~/.claude/hooks/fleet_agent_guard.py:123 (tool_name Agent), registered at ~/.claude/settings.json:291 |
| agent-teams-exec | Denied spawn returns a ticket; duplicate spawns answer with the pending ticket | ENFORCED-ELSEWHERE (verified) | mini ~/.claude/hooks/fleet_agent_guard.py:86-94 (ticket_key), :108-118 (ticket message), docstring :5-10 |
| agent-teams-exec | Hard caps: llm-worker 5, active teams 3 | ENFORCED-ELSEWHERE (verified) | mini ~/.agent-fleet/bin/fleet/fleet_sched.py:39 (teams 3), :47 (llm-worker cap 5) |
| agent-teams-exec | One holder for desktop, browser lane, repo, gpu-tts, heavy-build leases | ENFORCED-ELSEWHERE (verified) | mini ~/.agent-fleet/bin/fleet/fleet_sched.py:41-45 (cap 1 each) |
| bizops | Outbound comms are draft-only or needs-Max, never auto | ENFORCED-ELSEWHERE (verified) | mini ~/.agent-fleet/bin/bizops-owner-tick:41, :393, :530 |
| nestjs / react / react-native / expo / vue | Lint rules (hooks, a11y, strict TS, framework rules) | DELEGATED | official ESLint configs named in each SKILL.md; run in the consumer repo |
| nestjs / react / react-native / expo / vue | Build and type gates (next build, expo-doctor, vue-tsc) | DELEGATED | tool commands named in each SKILL.md; run in the consumer repo |
| bizops | Third-party sends only 8:00-22:00 recipient-local | NOT-CHECKABLE | policy text only (~/.agent-fleet/bizops/context/consent.md:23); no code gate found; candidate for a send-time clock guard |
| bizops / AGENTS.md | Apply unslop before outbound text | NOT-CHECKABLE | no hook found that checks this; the unslop lint exists only inside the Johto approval path |
| bizops | Keep raw phone numbers and emails out of shared notes | NOT-CHECKABLE | scan over this repo gives 28 false positives (example addresses); belongs in the manager repo's notes |
| visual-studio | Do not render when disk is under 2 GB free | NOT-CHECKABLE | runtime state; candidate for a guard in the render bin |
| ui-ux-pro-max | No layout shift on hover, no horizontal scroll on mobile | NOT-CHECKABLE | needs a rendered page and a browser |

## Counts

- Rules: 39
- CHECK: 27
- ENFORCED-ELSEWHERE (verified): 5
- DELEGATED: 2
- NOT-CHECKABLE: 5 = 13% (target <= 20%: met)

Two earlier ENFORCED-ELSEWHERE rows were dropped because no enforcing file:line was found: quiet hours and unslop (now NOT-CHECKABLE above). The agent-teams-exec sizing advice (2 teams of 2) is advice below the verified hard caps, so it moved to NOT-A-RULE.

## NOT-A-RULE (facts, preferences, workflow order; kept as prose, not counted)

Facts:
- agent-teams-exec: measured limits table (mini 16 GB, 10 cores, benchmark 2026-12-05), host modes, operator commands, status page URL, priority classes.
- bizops: owner routing table, source-of-truth path, edit procedure. research: Tavily setup and usage examples. ui-ux-pro-max: default stack html-tailwind, stack list. post-media: formats, output paths, JSON spec examples. visual-studio: where Hermes-owned skills live, sub-skill routing, upstream-managed skills (hyperframes*, media-use) are not edited here. CLAUDE.md and AGENTS.md: install paths, loader flags, external sources, overview. post-media: skills live outside ~/Desktop on the mini (machine config).

Preferences and workflow order:
- agent-teams-exec: team sizing advice (2 teams of 2 plus 1 worker), `project-task-worker` naming, stop idle teammates. bizops: run `bizops-context` first. visual-studio: intent or NO_IMAGE before drawing, director lines before render, two review rounds max. post-media: never fake UI, motion budget. ui-ux-pro-max: start with `--design-system`. CLAUDE.md: always use wrapper scripts, skip skills for topics Claude knows, skill evaluation criteria.
- The 5 lint-pointer skills' judgment bullets (module boundaries, waterfalls, FlashList, composables): advice, needs profiling or taste.
