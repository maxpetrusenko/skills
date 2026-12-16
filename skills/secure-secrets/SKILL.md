---
name: secure-secrets
description: Retrieve credentials at runtime from Doppler or environment variables without hardcoding them in prompts, skill files, source code, git history, or agent memory, and without accessing macOS Keychain.
version: 2.0.0
author: local
license: MIT
metadata:
  hermes:
    tags: [security, secrets, doppler, env, credentials]
---

# secure-secrets

Use this skill when an agent or script needs a credential while keeping secrets out of repos, prompts, logs, and chat.

## Rules

- Secrets come from **Doppler** (`doppler run` / `doppler secrets get`) or scoped process environment variables — **never** macOS Keychain (`security`, `keyring`, `keytar`, `Keychain Access`, or browser `Safe Storage`).
- Never write raw credentials into `SKILL.md`, source files, tests, configs, commit messages, logs, or chat summaries.
- Never print or echo secret values into stdout/logs when another agent reads the output.
- If a required secret is missing from Doppler, fail with a clear message naming the secret and target project/config, print the exact command for Max to run himself, and stop.

## Doppler workflow

Run a command with secrets injected into the child environment (preferred):

```bash
doppler run -p api_keys -c dev -- <command>
```

Inspect available secret names (never values):

```bash
doppler secrets --only-names -p api_keys -c dev
```

Read a single secret in a script (assign directly to a var or pass via stdin; never log):

```bash
TOKEN="$(env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy -u ALL_PROXY -u SSL_CERT_FILE -u CURL_CA_BUNDLE -u REQUESTS_CA_BUNDLE -u NODE_EXTRA_CA_CERTS doppler --no-check-version secrets get SECRET_NAME -p api_keys -c dev --plain)"
```

On headless/agent hosts (`mini` or unattended runners), authenticate Doppler via a `0600` service token or `DOPPLER_TOKEN` env var (never interactive `doppler login`).

## Helper script

Use `scripts/get_secret.sh` to read from Doppler (`--name`, `--project`, `--config`) or an existing environment variable (`--env`):

```bash
./skills/productivity/secure-secrets/scripts/get_secret.sh --name GITHUB_TOKEN --project api_keys --config dev
./skills/productivity/secure-secrets/scripts/get_secret.sh --env DEEPSEEK_API_KEY
./skills/productivity/secure-secrets/scripts/get_secret.sh --name MY_APP_PASSWORD --project api_keys --config prd --env MY_APP_PASSWORD
```
