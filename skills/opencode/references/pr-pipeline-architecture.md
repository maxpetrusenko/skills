# Autonomous PR Pipeline — Architecture Reference

## Goal
Daily automated PR creation + verification across Max's hosted repos. Creator agent finds and fixes code issues, opens PRs. Verifier (ClawSweeper/Clawpatch) reviews and approves.

## Providers (Max's setup)

### Local Gateway — MiniMax (primary, free)
- URL: `https://llm.maxpetrusenko.com/v1`
- Auth: `OPENAI_API_KEY` from Doppler `api_keys/dev`
- Models available via OpenAI-compatible endpoint: `qwen3:8b`, `gemma4`
- Latency: low (local/VPN)
- Cost: free for Max

### Z.AI (secondary, free tier)
- Already configured in OpenCode (`opencode auth list` shows Z.AI oauth)
- Models: `zai/glm-4.5-flash`, `zai/glm-4.6`
- Use when MiniMax is slow or unavailable

### Anthropic Sonnet (tertiary, free tier)
- Model: `anthropic/claude-sonnet-4-20250514`
- Limited free calls; use sparingly
- Available via OpenCode as `anthropic/claude-sonnet-4-20250514`

## Repos in scope (2026-05-24)
- PUBLIC: social-poster, skills, openclaw, bee-hear-stack, shipyard-agent, AdaptiveAgent, ghostfolio, alcohol-label-verifier, chatbox, maxpetrusenko.github.io, CCAT, iii, southfloridaqigong, maxpetrusenko, langchain, evals, hybrid-rag-structured, deterministic-llm-service, llm-eval-notes, factory-config, calculator-app, ai-company-genesis, filemaker-mcp-server, FriendJournal, Neixus, tweetwise-manager, 01, Redux---Car-Sales, the-algorithm, gpt3-writer-starter, radiant-lessons-hub, LegacyLens, dynamic-skill-loading, openskills, mvp-1-collab-board, ai-math-tutor, MeridianLogistics, openclaw-setup, ship-refactored, ship, steipete-bird, fastify, claude-code-snapshot, LeelaGame, bz-ChartJS-pie-fm
- PRIVATE: bee-hear-stack, TantraStudio, southfloridaqigong, ai-chat-clone, radiant-lessons-hub, LegacyLens, dynamic-skill-loading, factory-config, tweetwise-manager, ai-company-genesis, LeelaGame, bz-ChartJS-pie-fm

**Active dev repos** (prioritized): social-poster, skills, openclaw, shipyard-agent, bee-hear-stack, TantraStudio

## ClawSweeper / Clawpatch
- ClawSweeper: PR auditing, issue/PR maintenance (not installed locally; pull from GitHub)
- Clawpatch: PR review + fix verification
- Both route through OpenCode-compatible providers
- Key limitation: Clawpatch supports OpenCode, Codex, Grok, Pi CLI — not direct API calls; needs the CLI binary present

## OpenCode GitHub Integration
```
opencode github install   # Install GitHub agent
opencode github <cmd>     # Manage GitHub operations
```
PR creation is done via `gh pr create` in the OpenCode prompt, not via a built-in subcommand.

## Cron scheduling
- Schedule daily at 9am ET: `0 9 * * *`
- Run on the machine with repo access (MacBook Pro has all repos cloned)
- Hermes cronjob with `opencode` skill loaded
- Profile: `default`, workdir: `~/Desktop/Projects`
- Deliver results to Telegram

## Error handling
- If OpenCode fails: retry once with Z.AI model, then fall back to Sonnet
- If gh auth fails: check `gh auth status`, re-auth if needed
- If repo has no issues to fix: skip silently (watchdog pattern, no empty output)
- PR creation: always include `Closes #<issue>` if an issue triggered the fix

## Env vars for pipeline
```bash
export OPENAI_API_KEY="$(doppler -p api_keys -c dev secrets get LLM_GATEWAY_API_KEY)"
export OPENAI_BASE_URL="https://llm.maxpetrusenko.com/v1"
export GITHUB_TOKEN="$(gh auth token)"  # gh CLI handles this automatically
```