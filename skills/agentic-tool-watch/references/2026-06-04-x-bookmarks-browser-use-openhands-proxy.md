# 2026-06-04 X bookmark batch: Browser Use Cloud, OpenHands, proxy API risk

Source batch: `~/.hermes/state/agentic-tool-watch/runs/20260604-030814-x-bookmark-learning/`.

## Browser Use new browser infrastructure

Sources inspected:
- X: `https://x.com/browser_use/status/2061520845621907564`
- Official site: `https://browser-use.com`
- Docs LLM index: `https://docs.browser-use.com/llms.txt`
- GitHub metadata: `browser-use/browser-use`
- PyPI: `browser-use-sdk`, `browser-use`

Findings:
- Browser Use Cloud is a managed API for AI browser automation. Docs say to use API v3 and auth with `X-Browser-Use-API-Key`; keys start with `bu_`.
- Cloud docs point agents to `browser-use-sdk`, not the open-source `browser-use` API, for managed infrastructure.
- Docs advertise stealth browsers, CAPTCHA solving, residential proxies, live preview, and CDP connection for Playwright/Puppeteer/Selenium.
- GitHub/API momentum was high in this probe: `browser-use/browser-use` ~97k stars, pushed 2026-06-01, latest release `0.12.9`; PyPI `browser-use-sdk` was `3.8.0` uploaded 2026-06-01.

Safety posture:
- Do not run Browser Use Cloud trials unattended without a throwaway API key and explicit budget/data scope.
- Treat stealth/CAPTCHA/residential proxy features as high-risk public-web automation. Use only for legitimate QA/research targets and never for bypassing access controls or anti-abuse systems.
- Local `browser-use` package help/version trials are lower risk, but this bookmark was about cloud infrastructure, so a meaningful trial requires cloud credentials.

## Hermes optional OpenHands skill

Sources/probes:
- X: `https://x.com/Teknium/status/2059038964552745378`
- Local Hermes optional skill: `~/.hermes/hermes-agent/optional-skills/autonomous-ai-agents/openhands/SKILL.md`
- `hermes skills inspect official/autonomous-ai-agents/openhands`
- Sandbox install with `HERMES_HOME=$RUN_DIR/sandbox-home-confirmed hermes skills install official/autonomous-ai-agents/openhands`
- Upstream OpenHands README and PyPI metadata.

Findings:
- The official skill installs cleanly into an isolated `HERMES_HOME`; Hermes scanner verdict was SAFE.
- Upstream CLI sandbox-installed with `UV_TOOL_DIR=$RUN_DIR/uv-tools UV_TOOL_BIN_DIR=$RUN_DIR/uv-bin UV_CACHE_DIR=$RUN_DIR/uv-cache uv tool install openhands --python 3.12`.
- `OPENHANDS_SUPPRESS_BANNER=1 $RUN_DIR/uv-bin/openhands --version` returned `OpenHands CLI 1.16.0`.
- Help confirms `--headless`, `--json`, `--override-with-envs`, and that headless mode auto-approves actions.

Safety posture:
- Installing the Hermes skill is low-risk text-only, but installing into Max's real `~/.hermes/skills` is still a user-visible capability change. Use explicit approval or a daytime task before enabling globally.
- Do not run an OpenHands dummy task unattended unless disposable model credentials and a throwaway repo are provided; headless OpenHands auto-approves tool actions.

## Unofficial/referral API proxy claim

Source:
- X: `https://x.com/Atenov_D/status/2059590394396950637`
- Domain shell inspected read-only: `https://api.byesu.com/register?aff=M4JYYDCBLN6Z` titled `半页酥 AI - AI API Gateway`, with registration and TOTP enabled in app config.

Safety posture:
- Avoid. The post explicitly describes a Chinese proxy for OpenAI models, referral farming, Telegram bot/channel steps, coupon/credit arbitrage, and quickly-blocked subscription/account paths.
- Do not create accounts, farm referrals/credits, connect Hermes/OpenClaw, or put API keys from this service into Hermes config. At most, treat it as a lead that unofficial model proxies are circulating.
