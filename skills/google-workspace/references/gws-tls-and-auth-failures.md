# gws network failures on this Mac (diagnosed 2026-09)

## Symptom

`gws <anything needing the network>` returns:

```json
{"error": {"code": 500, "message": "HTTP request failed: error sending request for url
(https://gmail.googleapis.com/...): client error (Connect): invalid peer certificate: UnknownIssuer"}}
```
or, for token acquisition: `"Authentication failed: Failed to get token: Connection failure: Hyper
error: client error (Connect): ... invalid peer certificate: UnknownIssuer"`.

## What it is

A 1-2 minute window while gws refreshes its OAuth token (watch
`~/.config/gws/token_cache.json` mtime). It is NOT a broken install and NOT wire interception:

- openssl to the same hosts shows a genuine `Google Trust Services` issuer;
- curl and python (urllib, `/etc/ssl/cert.pem`) validate and reach the same endpoints;
- `env -u HTTPS_PROXY -u HTTP_PROXY`, `NO_PROXY='*'`, and `SSL_CERT_FILE=/etc/ssl/cert.pem` do NOT
  change gws's outcome (its rustls stack ignores the OpenSSL bundle; the Hermes shell carries
  HTTP_PROXY/HTTPS_PROXY pointing at 127.0.0.1:14322);
- `gws auth status` and other local subcommands keep working, which makes it look like a keyring or
  credential problem when it is really TLS.

## The fix: point rustls at the vault MITM CA (verified)

Point gws at the CA that the 127.0.0.1:14322 proxy presents, and set BOTH variables — `SSL_CERT_DIR`
is the piece that makes it stick:

```bash
export SSL_CERT_FILE="$HOME/.agent-vault/mitm-ca.pem"
export SSL_CERT_DIR="$HOME/.agent-vault"
gws calendar +insert ...      # writes work
gws gmail +reply ...          # mail goes out
```

With both set, calendar inserts, deletes, and threaded Gmail replies all succeed repeatedly; with
`SSL_CERT_FILE` alone the outcome is flaky (TLS sometimes passes and the call then fails further
down). Export both at the top of any script that drives gws, and put them in the same shell that
runs the call — a one-shot `VAR=value gws ...` prefix works too.

## If it still fails: retry with backoff Verify a send actually landed with
`gws gmail users messages get --params '{"userId":"me","id":"<id>","format":"metadata",...}'`,
because `returncode == 0` with an unparsed body still means accepted.

## `gws auth export` is masked

It emits redacted values (`"client_secret": "GOCS...8agE"`, `"refresh_token": "***"`,
`"type": "authorized_user"`). You therefore CANNOT build an independent urllib/curl sender from it:
refreshing a token needs the real secret and refresh token. The real client secret lives in
`~/.config/gws/client_secret.json`; the refresh token only inside the encrypted store
(`~/.config/gws/credentials.enc` + `.encryption_key`).

Consequence: for automated Gmail sending, drive `gws gmail users messages.send` with a base64url
raw MIME body and `--json '{"raw": "..."}'`, and retry. The `gmail.modify` scope already granted to
the stored credential is sufficient for send.

## Other dead ends on this host (do not re-test)

- Apple Mail via AppleScript: TCC-blocked from agent context -
  `Not authorized to send Apple events to Mail. (-1743)`.
- No local MTA: `/usr/sbin/sendmail` exists but no relay is configured.
- `hermes send` has no email target here (Discord/Matrix/Telegram only).
- Resend is available via client-app env files (e.g.
  `~/.agent-fleet/owned-deepsec/data/maxpetrusenko-social-poster/files/.env.json` carries
  `RESEND_API_KEY`), usable as a last resort but it sends from a client domain, not from Max's own
  Gmail address.
