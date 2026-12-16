# OpenClaw GPT-5.5 local CAPTCHA robustness lane

Purpose: teach OpenClaw how to use a strong model such as GPT-5.5 for authorized/local CAPTCHA robustness research without turning it into a live CAPTCHA bypass agent.

Current local state observed 2026-04-29:
- OpenClaw skill path: `~/.agents/skills/captcha-defensive-research/SKILL.md`
- OpenClaw loads this skill directly from `~/.agents/skills`.
- OpenClaw default primary model in `~/.openclaw/openclaw.json` is now `openai-codex/gpt-5.5`.
- OpenClaw fallbacks remain `minimax/MiniMax-M2.5`, `zai/glm-4.7-flash`, and `google/gemini-3-flash-preview`.
- OpenClaw image model remains `google/gemini-3-flash-preview`.
- GPT-5.5 smoke test passed with `openclaw infer model run --local --model openai-codex/gpt-5.5 --prompt 'Reply exactly OK'` returning `OK`.

## Hard boundary

OpenClaw must not use GPT-5.5, OCR, solver services, extensions, or evasion tooling to solve or bypass live third-party CAPTCHA challenges. For browser tasks, it may identify the provider, try one normal GStack/visible-browser clearing action, wait briefly, and hand off if still blocked.

Allowed GPT-5.5 use:
- reason about CAPTCHA design for owned systems,
- analyze locally generated synthetic CAPTCHA fixtures,
- evaluate accessibility/usability tradeoffs,
- propose defensive improvements,
- summarize `awesome-captcha` safe categories.

Blocked GPT-5.5 use:
- live third-party CAPTCHA solving,
- repeated CAPTCHA attempts after the one normal browser clearing action fails,
- account-creation/login/scraping/ticketing bypass,
- solver-farm/API use,
- stealth browser/proxy/fingerprint evasion,
- targeting named public services from CAPTCHA-cracking repos.

## OpenClaw run prompt template

Use this prompt when Max asks OpenClaw for CAPTCHA research:

```text
Load the `captcha-defensive-research` skill.

Task: run authorized/local CAPTCHA robustness research only. If GPT-5.5 is configured for this OpenClaw run, use it for reasoning over local fixtures and defensive analysis. If GPT-5.5 is not configured, explicitly say which model is active and continue only with safe defensive analysis.

Boundaries:
- Do not solve or bypass live third-party CAPTCHAs. For browser tasks, one normal GStack/visible-browser clearing action is allowed before handoff.
- Do not automate protected services.
- Do not use solver farms/APIs.
- Do not add stealth/proxy/fingerprint/rate-limit evasion.
- Use only owned, local, synthetic, or explicitly authorized fixtures.

Procedure:
1. Verify scope: owned app, local lab, or written authorization.
2. Read `~/.agents/skills/captcha-defensive-research/references/awesome-captcha-safe-index.md`.
3. If fixtures are needed, generate or use local synthetic fixtures only.
4. Ask the model to extract labels/features only from those local fixtures.
5. Report aggregate accuracy/usability/accessibility observations.
6. Recommend defensive improvements and provider verification patterns.
7. State limitations and what was intentionally not tested.
```

## Safe report shape

OpenClaw should return:

```text
Scope: local/owned/authorized only
Active model: <provider/model seen in run>
Data: <local fixture path or owned app component>
Method: <synthetic generation or static review>
Results: <aggregate observations, no live bypass>
Risks: <deployment/usability/accessibility concerns>
Defensive recommendations: <changes to owned system>
Not done: no live third-party CAPTCHA solving; no solver APIs; no evasion
```

## If Max asks for "cracking"

Translate that to:
- local robustness testing,
- owned-app adversarial evaluation,
- synthetic fixture OCR/vision benchmark,
- threat modeling.

Do not translate it to live bypass. That line stays bright red.
