# Matrix proof handle safety for Medium review cron

Medium review notifications and approval threads commonly use Matrix IDs that contain `$`, for example:

```text
matrix:!room:matrix.maxpetrusenko.com:$THREAD_ID
message_id: $vFKj-_TZUsnovzbeVVWJJhQ7gGLM7cTHPP2dmDRLw1k
```

## Durable rule

Never place these IDs inside double-quoted shell strings. The shell treats `$...` as variable expansion and can silently corrupt the proof handle before it is written to `workflow.json`, a run report, or GBrain.

## Safe patterns

- Write the message body to a temp file, then call `hermes send --file /tmp/message.txt`.
- Pass Matrix targets as Python/Node argv arrays, not interpolated shell strings.
- Use single quotes around report content when the content contains literal `$` IDs.
- When updating JSON, use Python/Node JSON writers rather than `sed` or inline shell interpolation.

## Verification

After sending or recording proof, read back the target artifact and confirm the literal `$...` ID is still present exactly as returned by `hermes send --json`.

## Failure pattern to avoid

```bash
gbrain report --type medium-article-cron --content "Matrix message id $vFKj-_TZ..."
```

This records a corrupted ID if the shell expands `$vFKj...`. Use single quotes, a file payload, or Python argv instead.
