# X account identity readback

Verify the actual account through the same transport and credential path that will publish. A configured handle or `ok=true` alone does not prove identity.

The SMM runner's `whoami` action may return `{ "ok": true, "text": "" }` because its parser filters for `User:` while bird emits lowercase `user:`. Treat empty text as an inconclusive parser result, not an authentication failure or permission to publish. A bounded read-only diagnostic can run the same `whoami` request without that output filter, keeping credentials inside the container. Require the expected handle before publishing. Do not dump platform configuration, tokens, or cookies.

After a quote-post write, read the exact new post and verify its author, normalized body, and `quotedId` against the selected target. Text-only verification can miss a wrong account or a wrong quoted post. Check for one `posted` ledger row for the returned post ID.

Do not change a live writer merely to repair a read-only parser during a scheduled posting run. Keep any runner repair scoped, backed up, and tested separately.
