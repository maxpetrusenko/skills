# Agent-text inventory (phase 1)

Base: `pre-agent-text-audit-2026-12-07` (origin/main 45f86ef). Date 2026-12-07. Scope: `skills/*` (1359 dirs, 1355 with SKILL.md at top level; bundles `composio-skills`, `document-skills`, `connect-apps-plugin` have no top-level SKILL.md). Agent text = `*.md`/`*.mdc` under each skill dir; scripts counted separately.

Total agent-text bytes: 23,612,474 (SKILL.md alone: 7,870,542; reference/other md: 15,741,932). Root AGENTS.md and CLAUDE.md are goal/notes prose, not skill text.

## Usage window
60 days of Claude Code transcripts (`~/.claude/projects/**/*.jsonl`) on pro (2435 files) and mini (5087 files, incl. `~/.codex/sessions`; pro codex dir absent or empty). Counted: `Skill` tool_use invocations, `Read` tool_use of `/skills/<name>/SKILL.md` (skillmd) and of other files under `/skills/<name>/` (ref), and Bash cat/head/sed on those paths. Matching is by directory name. Scripts: `docs/agent-text-audit/tools/`. Caveat: transcripts see the INSTALLED copies in `~/.claude/skills`, `~/.hermes/skills` etc., not this repo's copy; for 6 of 10 hit skills the installed copy differs from the repo (repo is stale or a different fork). Usage of a name is a proxy for the repo copy.

## Usage class (NEVER-USED 0 uses; RARE 1-2; USED >=3, uses = invocations + SKILL.md reads + reference reads)

| class | skills | agent-text bytes | SKILL.md bytes |
|---|---|---|---|
| USED | 9 | 180,564 | 69,126 |
| RARE | 1 | 4,132 | 4,132 |
| NEVER-USED | 1349 | 23,427,778 | 7,797,284 |

## Content class (top 30 by bytes + every non-never-used skill; manual judgment from SKILL.md heads and size, not full reads)

| class | skills | bytes |
|---|---|---|
| ENFORCEABLE | 9 | 1,656,342 |
| JUDGMENT | 14 | 1,356,812 |
| RESTATES | 19 | 7,511,630 |
| RESTATES* | 834 | 2,745,569 |

`RESTATES*` = heuristic only: 834 `*-automation` skills (2,745,569 bytes) matched the name pattern. 832 of them are thin Composio toolkit wrappers (verified later, `deletion-evidence.md`); `billing-automation` and `changelog-automation` are standalone guides and were restored; tool schemas come from the toolkit at runtime, not unreviewed per skill. Remaining skills are UNREVIEWED (not in top 30, never used).

Class rationale: RESTATES = vendor/library docs the model or the library's own docs already hold (cloudflare, vueuse, reka-ui, resend, tsdown, elysiajs, shadcn-ui...). ENFORCEABLE = best-practice rule lists a linter/compiler/script can check (vercel-react-*, nestjs, react-native, vue-best-practices, azure-prepare; agent-teams-exec is already enforced by the fleet scheduler hook; post-media bin). JUDGMENT = taste/workflow guidance (humanizer, research, bizops, explainer-visuals, visual-studio).

## Used or rare skills in this repo

| skill | uses (inv/skillmd/ref) | sessions | bytes | content class |
|---|---|---|---|---|
| explainer-visuals | 2/30/86 | 16 | 20,194 | JUDGMENT |
| research | 37/2/10 | 23 | 2,628 | JUDGMENT |
| bizops | 2/15/16 | 6 | 2,801 | JUDGMENT |
| visual-studio | 4/16/8 | 10 | 26,050 | JUDGMENT |
| post-media | 0/9/6 | 6 | 5,204 | ENFORCEABLE |
| agent-teams-exec | 4/6/2 | 4 | 5,577 | ENFORCEABLE |
| ui-ux-pro-max | 0/2/6 | 1 | 13,625 | RESTATES |
| humanizer | 3/1/3 | 5 | 22,797 | JUDGMENT |
| plugin-authoring | 3/0/0 | 2 | 81,688 | RESTATES |
| frontend-design | 0/2/0 | 1 | 4,132 | JUDGMENT |

Most-used skills in the transcripts (johto-task-flow, human-typing, earshot, sign-in, unslop, ci-watch, mercor-gui-driving, ...) are NOT in this repo: they live in `~/.claude/skills` or the manager repo. This repo is a catalog; effectively 10 of 1359 skills show any use.

## Top 30 never-used by bytes

| skill | bytes | content class |
|---|---|---|
| composio-skills | 2,713,101 | RESTATES |
| cloudflare | 1,334,514 | RESTATES |
| vueuse-functions | 654,067 | RESTATES |
| vue-debug-guides | 599,321 | RESTATES |
| azure-prepare | 504,173 | ENFORCEABLE |
| typescript-e2e-testing | 415,385 | JUDGMENT |
| nestjs-best-practices | 333,607 | ENFORCEABLE |
| ai-elements | 253,550 | RESTATES |
| mcp-apps-builder | 221,157 | RESTATES |
| swift-concurrency | 202,278 | ENFORCEABLE |
| resend | 193,300 | RESTATES |
| reka-ui | 189,230 | RESTATES |
| microsoft-foundry | 179,880 | RESTATES |
| writing-clearly-and-concisely | 177,941 | JUDGMENT |
| vercel-react-best-practices | 171,914 | ENFORCEABLE |
| react-native-best-practices | 167,974 | ENFORCEABLE |
| shadcn-ui | 167,104 | RESTATES |
| vercel-react-native-skills | 155,046 | ENFORCEABLE |
| tsdown | 153,129 | RESTATES |
| elysiajs | 151,863 | RESTATES |
| document-skills | 149,093 | RESTATES |
| sandbox-agent | 132,624 | RESTATES |
| kubernetes-specialist | 129,285 | JUDGMENT |
| react-dev | 121,202 | JUDGMENT |
| turborepo | 114,568 | RESTATES |
| baoyu-slide-deck | 114,249 | JUDGMENT |
| vue-best-practices | 110,569 | ENFORCEABLE |
| swiftui-expert-skill | 108,611 | JUDGMENT |
| baoyu-comic | 107,414 | JUDGMENT |
| remotion-best-practices | 105,750 | RESTATES |

## Duplicates and near-duplicates

- Same frontmatter name: 0. Byte-identical bodies: 0.
- Near-duplicates (4-gram Jaccard >= 0.8): `artifacts-builder` ~ `web-artifacts-builder` (0.997); `pi-planning-with-files` ~ `planning-with-files` (0.87)
- No vendored gstack copy exists in this repo.
- `anthropic_administrator-automation` vs `anthropic-administrator-automation` are name-twins (underscore vs hyphen), different bytes.

## Broken references (paths in SKILL.md that do not exist in the skill dir)

57 skills. Top by count:

- `skill-development`: 16 missing (assets/font.ttf;assets/logo.png;assets/slides.pptx;examples/script.sh;references/advanced.md;references/api-reference.md;references/api_docs.md;references/finance.md)
- `defi-protocol-templates`: 9 missing (assets/amm-contract.sol;assets/governance-token.sol;assets/lending-protocol.sol;assets/staking-contract.sol;references/flash-loans.md;references/governance-tokens.md;references/lending-protocols.md;references/liquidity-pools.md)
- `web3-testing`: 9 missing (assets/foundry.toml;assets/hardhat-config.js;assets/test-suite.js;references/contract-verification.md;references/foundry-setup.md;references/hardhat-setup.md;references/mainnet-forking.md;references/test-patterns.md)
- `billing-automation`: 8 missing (assets/billing-state-machine.yaml;assets/dunning-policy.yaml;assets/invoice-template.html;references/billing-cycles.md;references/dunning-management.md;references/invoice-lifecycle.md;references/proration.md;references/tax-calculation.md)
- `nft-standards`: 8 missing (assets/erc1155-contract.sol;assets/erc721-contract.sol;assets/metadata-schema.json;assets/metadata-uploader.py;references/enumeration.md;references/erc1155.md;references/erc721.md;references/metadata-standards.md)
- `pci-compliance`: 8 missing (assets/encrypted-storage.py;assets/pci-compliance-checklist.md;references/access-control.md;references/audit-logging.md;references/data-minimization.md;references/encryption.md;references/tokenization.md;scripts/audit-payment-system.sh)
- `product-designer`: 8 missing (references/accessibility.md;references/component_library.md;references/design_principles.md;references/research_methods.md;scripts/a11y_checker.py;scripts/asset_export.py;scripts/design_qa.py;scripts/token_generator.py)
- `solidity-security`: 8 missing (assets/security-checklist.md;assets/solidity-contracts-templates.sol;references/access-control.md;references/gas-optimization.md;references/overflow-underflow.md;references/reentrancy.md;references/vulnerability-patterns.md;scripts/analyze-contract.sh)
- `stripe-integration`: 8 missing (assets/checkout-config.json;assets/stripe-client.py;assets/webhook-handler.py;references/checkout-flows.md;references/customer-management.md;references/invoice-generation.md;references/subscription-management.md;references/webhook-handling.md)
- `angular-migration`: 7 missing (assets/hybrid-bootstrap.ts;assets/migration-timeline.md;references/component-migration.md;references/dependency-injection.md;references/hybrid-mode.md;references/routing.md;scripts/analyze-angular-app.sh)
- `database-migration`: 7 missing (assets/data-migration-script.py;assets/schema-migration-template.sql;references/data-transformation.md;references/orm-switching.md;references/rollback-strategies.md;references/schema-migration.md;scripts/test-migration.sh)
- `dependency-upgrade`: 7 missing (assets/compatibility-matrix.csv;assets/upgrade-checklist.md;references/compatibility-matrix.md;references/semver.md;references/staged-upgrades.md;references/testing-strategy.md;scripts/audit-dependencies.sh)
- `paypal-integration`: 7 missing (assets/ipn-processor.py;assets/paypal-client.py;assets/recurring-billing.py;references/billing-agreements.md;references/express-checkout.md;references/ipn-handling.md;references/refund-workflows.md)
- `react-modernization`: 7 missing (assets/codemod-config.json;assets/migration-checklist.md;references/breaking-changes.md;references/codemods.md;references/concurrent-features.md;references/hooks-migration.md;scripts/apply-codemods.sh)
- `sql-optimization-patterns`: 7 missing (assets/index-strategy-checklist.md;assets/query-optimization-checklist.md;references/mysql-optimization-guide.md;references/postgres-optimization-guide.md;references/query-plan-analysis.md;scripts/analyze-slow-queries.sql;scripts/index-recommendations.sql)
- `auth-implementation-patterns`: 6 missing (assets/auth-security-checklist.md;assets/password-policy-template.md;references/jwt-best-practices.md;references/oauth2-flows.md;references/session-security.md;scripts/token-validator.ts)
- `code-review-excellence`: 6 missing (assets/pr-review-template.md;assets/review-checklist.md;references/code-review-best-practices.md;references/common-bugs-checklist.md;references/security-review-guide.md;scripts/pr-analyzer.py)
- `debugging-strategies`: 6 missing (assets/common-bugs.md;assets/debugging-checklist.md;references/debugging-tools-guide.md;references/performance-profiling.md;references/production-debugging.md;scripts/debug-helper.ts)
- `e2e-testing-patterns`: 6 missing (assets/e2e-testing-checklist.md;assets/selector-strategies.md;references/cypress-best-practices.md;references/flaky-test-debugging.md;references/playwright-best-practices.md;scripts/test-analyzer.ts)
- `error-handling-patterns`: 6 missing (assets/error-handling-checklist.md;assets/error-message-guide.md;references/async-error-handling.md;references/error-recovery-strategies.md;references/exception-hierarchy-design.md;scripts/error-analyzer.py)
- `git-advanced-workflows`: 6 missing (assets/git-aliases.md;assets/git-workflow-checklist.md;references/git-conflict-resolution.md;references/git-history-rewriting.md;references/git-rebase-guide.md;scripts/git-clean-branches.sh)
- `microservices-patterns`: 6 missing (assets/api-gateway-template.py;assets/circuit-breaker.py;assets/event-bus-template.py;references/communication-patterns.md;references/saga-implementation.md;references/service-decomposition-guide.md)
- `monorepo-management`: 6 missing (assets/migration-guide.md;assets/monorepo-checklist.md;references/nx-guide.md;references/pnpm-workspaces.md;references/turborepo-guide.md;scripts/dependency-graph.ts)
- `sast-configuration`: 6 missing (assets/semgrep-config.yml;assets/sonarqube-settings.xml;references/codeql-setup.md;references/semgrep-rules.md;references/sonarqube-config.md;scripts/run-sast.sh)
- `startup-financial-modeling`: 6 missing (examples/marketplace-model.md;examples/saas-financial-model.md;examples/scenario-analysis.md;references/fundraising-scenarios.md;references/model-templates.md;references/unit-economics.md)

## Frontmatter

1355 ok; problems: `code-reviewer` (missing_description), `composio-skills` (no_skill_md), `connect-apps-plugin` (no_skill_md), `document-skills` (no_skill_md).
