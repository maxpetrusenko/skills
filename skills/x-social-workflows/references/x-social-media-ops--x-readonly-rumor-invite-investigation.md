# Read-only X rumor / invite investigation

Use when Max asks to find an invite, source, private group reference, or context from an X screenshot/thread. This is a read-only research lane, not outreach/posting.

## Field-tested pattern

1. Identify the root tweet and specific reply from screenshot text.
   - Search exact quoted text via public search engines first; DuckDuckGo/Bing/Yahoo often index X snippets even when X blocks replies logged-out.
   - Capture status IDs from search snippets when possible.
2. Fetch root/reply/readback with authenticated read-only tooling:
   ```bash
   bird read '<x-url-or-id>' --json
   bird replies '<x-url-or-id>' --json
   bird thread '<x-url-or-id>' --json
   bird search '"exact phrase"' --json
   ```
3. If operating over SSH to mini/maxiclaw and `bird` fails with macOS Keychain exit 36 / missing Chrome cookies, do not conclude no data exists. Use the GUI/session host where browser cookies are accessible, or report the auth-lane block.
4. Check whether the phrase is a recurring bit:
   ```bash
   bird search 'from:<handle> "signal group"' --json
   bird search 'from:<handle> "secret" "group"' --json
   bird search 'from:<handle> "<key phrase>"' --json
   ```
5. Inspect nearby/older threads for disambiguating replies. A later reply like “I’m making it up” or a meme image can settle the question better than more web search.
6. If media appears as `t.co`/photo, fetch/read with `bird read --json-full` and inspect `media[].url`; use vision only for transcription/relevance, not vibes.

## Stop conditions

- Exact phrase only resolves to the source tweet/reply.
- Replies contain no invite link and current direct question has no reply.
- Author has prior same-pattern jokes/vagueposts and explicit “making it up” evidence.
- Search engines or X require CAPTCHA/login beyond normal authenticated readback.

In that case, answer plainly: likely joke/vaguepost, no public invite found, best next action is wait for reply or ask directly. Do not burn time trying to bypass private Signal discovery or scrape invite links from blocked surfaces.

## Example outcome

For kache/yacineMTB’s “secret chinese indian signal group” reply about Anthropic interviews, exact search found only the same X reply. `bird replies` showed no invite. `bird search from:yacineMTB "signal group"` found prior similar “secret anthropic leakers signal group” usage; the older thread ended with kache saying he was “making shit up,” and the media reply was a “THE VAGUEPOST KING” meme, not an invite. Conclusion: probably a bit/vaguepost, not a public Signal group invite.