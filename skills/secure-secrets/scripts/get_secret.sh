#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  get_secret.sh [--name SECRET_NAME] [--project PROJECT] [--config CONFIG] [--env ENV_VAR]

Behavior:
  1. If --name is provided, fetch the secret from Doppler (never macOS Keychain).
  2. If Doppler lookup fails or is omitted and --env is provided, fall back to that env var.
  3. Print the secret to stdout.

Examples:
  get_secret.sh --name GITHUB_TOKEN --project api_keys --config dev
  get_secret.sh --env OPENAI_API_KEY
  get_secret.sh --name MY_APP_PASSWORD --project api_keys --config prd --env MY_APP_PASSWORD
EOF
}

secret_name=""
project="${DOPPLER_PROJECT:-api_keys}"
config="${DOPPLER_CONFIG:-dev}"
env_name=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --name)
      secret_name="${2:-}"
      shift 2
      ;;
    --project|-p)
      project="${2:-}"
      shift 2
      ;;
    --config|-c)
      config="${2:-}"
      shift 2
      ;;
    --env)
      env_name="${2:-}"
      shift 2
      ;;
    --service|--account)
      printf 'Error: macOS Keychain lookups (--service/--account) are disabled. Use Doppler (--name <SECRET> --project <PROJ> --config <CFG>) instead.\n' >&2
      exit 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      printf 'Unknown argument: %s\n' "$1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ -n "$secret_name" ]]; then
  if command -v doppler >/dev/null 2>&1; then
    if secret="$(env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy -u ALL_PROXY \
      -u SSL_CERT_FILE -u CURL_CA_BUNDLE -u REQUESTS_CA_BUNDLE -u NODE_EXTRA_CA_CERTS \
      doppler --no-check-version secrets get "$secret_name" -p "$project" -c "$config" --plain 2>/dev/null)"; then
      printf '%s' "$secret"
      exit 0
    fi
  fi
fi

if [[ -n "$env_name" ]]; then
  if [[ -n "${!env_name:-}" ]]; then
    printf '%s' "${!env_name}"
    exit 0
  fi
fi

printf 'Secret not found.' >&2
if [[ -n "$secret_name" ]]; then
  printf ' doppler=%s/%s:%s' "$project" "$config" "$secret_name" >&2
fi
if [[ -n "$env_name" ]]; then
  printf ' env_var=%s' "$env_name" >&2
fi
printf '\n' >&2
exit 1
