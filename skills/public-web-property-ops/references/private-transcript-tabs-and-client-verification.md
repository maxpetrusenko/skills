# Private transcript share pages: transcript + summary tabs

Session-derived pattern from a private Bee transcript share page.

## Durable lesson

When Max asks for a transcript page, do not replace the transcript with a polished essay. Ship two clearly separated surfaces:

- **Transcript** — timestamped source text from the verified recording/window.
- **Summary** — edited public-safe takeaways, prompts, workflow notes, and context.

If the ask mentions "tabs" or contrasts "transcript" vs "summary", make the distinction visually obvious in the UI and in the source note.

## Source scoping

Before embedding a transcript:

1. Identify the exact conversation ID / recording / time window.
2. Exclude adjacent unrelated tails, especially account setup, credentials, payment, photo/storage, family, or other non-session content.
3. Preserve timestamps when possible so the page is visibly a transcript, not a paraphrase.
4. Add a short source note naming the included window and any excluded tail in neutral terms.
5. Keep noindex/private-share posture unless Max explicitly wants public SEO.

## Implementation shape

Preferred UI for share pages:

- top-level page title and source note;
- tab switcher: `Summary` and `Transcript`;
- Summary tab with structured lesson content;
- Transcript tab with scrollable timestamped lines;
- footer/source note explaining transcript and summary separation.

For long transcripts, a client component is acceptable, but remember that raw `curl` may only see the default tab / initial SSR content. Do not treat missing client-tab text in HTML as a failed deploy if browser interaction proves the tab works.

## Verification
n
Minimum checks:

- local lint/build pass;
- privacy/scope scan: excluded terms are not embedded;
- live custom domain returns 200;
- browser opens Summary tab and sees summary needle;
- browser clicks Transcript tab and sees transcript heading + an early source line;
- old placeholder/wrong copy is absent;
- unrelated excluded tail is absent.

## Progress reporting preference

During this class of work, Max prefers concise task-list progress such as:

- `[>] deploy-tabs. Deploying and verifying live URL.`
- `[✓] deploy-tabs. Live browser verified.`

Avoid dumping raw tool-call traces as user-facing progress.