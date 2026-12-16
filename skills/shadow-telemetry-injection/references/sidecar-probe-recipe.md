# Sidecar Probe Recipe

Use before writing a shadow tap: a deterministic, copy-paste-able sequence that
records the sidecar's exact request/response schema, cold and warm latency,
and error shape. The output of the probe is the design input for the tap —
do not write the patch until you have the probe in hand.

## Shell-only probe (no new dependencies)

For a sidecar that takes a `state` field and returns a `value` field, the
probe is a 6-line shell script with `curl` and `jq`:

```bash
# 1. cold-start: kill anything that might be cached, then call.
for i in 1 2 3; do
  T0=$(date +%s%N)
  curl -sS -X POST http://127.0.0.1:8788/decide \
    -H "Authorization: Bearer $(cat $TYPESAFE_API_KEY_FILE)" \
    -H "Content-Type: application/json" \
    --max-time 5 \
    -d '{
      "actor": "probe",
      "decision_type": "good_to_attempt",
      "state": {"probe": true, "iteration": '$i'},
      "goal": "synthetic"
    }' \
    | jq '{value, backend, model, decision_id, error, latency_ms: ((.latency_ms // null))}'
  T1=$(date +%s%N)
  echo "wall_ms=$(( (T1 - T0) / 1000000 ))"
done
```

Run the loop three times. The first call is cold-start; the second and
third are warm. Record both numbers.

## What to capture

For each iteration, save:

- **Request body** (final, exactly as sent).
- **Response body** (raw, not parsed — diff future responses against this one).
- **Wall-clock latency** (curl's own time_total, plus the script's date diff — they should agree to within 1ms on localhost).
- **Headers** (curl `-D -` to dump them; you need to know if the sidecar returns `X-Decision-Id` so you can extract it without parsing the body).

## Errors to provoke

- **Missing required field:** remove `decision_type` from the body, send again. The sidecar should 400 (or return a partial response with an `error` key). If it 500s, the sidecar is brittle — note it, and have the tap catch all non-2xx as failures.
- **Empty body:** `curl -d ''` to the same URL. Confirm 400.
- **Bad token:** `Authorization: Bearer not-a-token`. Confirm 401.
- **Slow sidecar:** point the tap at a port nothing is listening on (`--max-time 2` will fire). Confirm the tap handles the timeout cleanly (it should, because `execFileSync('curl', [...--max-time N])` raises on non-zero exit and the surrounding `try { ... } catch (_) {}` swallows it).

## Token hygiene

Pull the token from a key file, not an env var:

```bash
TOKEN="$(cat $TYPESAFE_API_KEY_FILE)"
curl -H "Authorization: Bearer $TOKEN" ...
```

`TYPESAFE_API_KEY_FILE` is the agreed path; export it once at the top of
the script. Do not `echo` the token in the captured output — use `curl -sS`
without verbose so the Authorization header is not in the response. If you
need to log the request for debugging, log the headers separately and
redact the token before writing to disk.

## When the probe says "the schema is not what I expected"

That is the answer. Stop, update the patch design, re-probe. The cost of
fixing the patch design now is one round-trip; the cost of fixing it after
the tap has been deployed to the fleet binary is one full redeploy cycle
plus a confusion window in the JSONL rows.

## Why probe first

- The cold-start latency tells you whether a 1.1s timeout is realistic or
  will fire on every row.
- The schema mismatch is the single most common reason a shadow tap
  produces rows of `{}` or rows missing the field the benchmark hook
  reads. One probe catches it.
- The error shape tells you how to wire the `try { ... } catch (_) {}`
  around the tap. A sidecar that returns 200 with `error: "..."` in the
  body is a different shape than a sidecar that 500s on a missing field.
