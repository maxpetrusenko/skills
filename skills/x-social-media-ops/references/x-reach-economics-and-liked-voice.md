# Reach economics, impressions proof, and liked-post voice

Depth for `x-social-media-ops`. Load when judging whether an X lane "works", when comparing two
generations of a posting pipeline, or when touching the liked-post autopost writer.

## Replies are not impressions

Measured on Max's account across two weeks:

| origin | n | mean views | median |
|---|---|---|---|
| originals written by the retired Grok Bot | 17 live | 208.6 | 182 (max 423) |
| Hermes fallback originals | 3 | 159 | 169 |
| scheduled news posts | 21 | 134 | 134 |
| liked-post autoposts | 7 | 133 | 124 |
| outbound replies (either generation) | 14 / 4 | 2-7 each | - |

So: a reply to a 400k-follower account does not inherit that account's audience. Judge a reply lane on
whether replies land on the right accounts and read well; judge a posting lane on originals and quotes.
Never report reply count as an impressions win.

## The levers that actually moved reach

1. **Quote posts.** The single best post in the window was a quote post (~475 views). Four quote posts
   averaged far above the originals mean.
2. **Two-post threads.** Post the build story, continue the concrete rule in a second post tied to the
   first — the detail lives in part two, not in one compressed block.
3. **Link in the first comment.** Nine of the best-performing originals carried the link in a first
   comment while the main post stayed link-free. Social Poster's post schema already supports
   `firstComment` (500 chars); the direct publish path blocks links outright and has no first-comment
   route, so wiring it is a real feature, not a formatting preference.
4. **Event-driven timing.** Post when the work actually finished, not only on two fixed slots. Keep the
   fixed slots as a floor for silence, and let a real achievement fire an extra post.
5. **Multi-line shape** for originals: 2-4 short lines, ~265 chars total, at most one colon, lowercase
   except acronyms and handles.

## An impressions claim needs a ledger

There is normally no impressions system of record, and this is the trap: the lane named for impressions
wrote zero rows to the analytics table built for it, platform analytics config was still a placeholder,
and no cron job contained the word. Two habits:

- Before quoting growth, check the analytics table for ROWS (`SELECT count(*)`), not for existence.
- Read view counts through the posting session and persist `{id, views, likes, replies, captured_at}`
  split by origin classifier (schedule / liked_autopost / medium_share / fallback / manual). Then a
  before/after claim is computable instead of arguale.

State `n` and the window beside every average. Deleted posts vanish from the sample and only live ones
enter the mean (three of twenty were removed in the window measured here), so an unqualified mean is
survivor-biased.

## Liked-post autopost: one instruction source

- The writer prompt and the reviewer prompt both import the same instruction block. A second, INLINE
  copy of voice/attribution rules inside the writer is a duplication bug even when both copies read
  sensibly: the older block evaluates later and wins. Keep voice and attribution in one file; the writer
  keeps only mechanics (length budget, similarity, media/embed, skip rules).
- Voice rule: first person where natural, never narrate the source author ("@handle says", "the post
  notes", "he/she/they explain"), never force an @handle, never append the source URL as a trailing
  quote card when the source is not the point.
- Keep the safety half: never first-person-claim someone else's review, demo, or completed work.
- Lowercase is enforced deterministically in post-processing; do not also state it as a prompt rule in a
  second place.

## Owner attribution (multi-owner posts)

A liked post can have several owners: the account that published it, the originator it quotes, and any
handles it credits (via / credit / h-t / source / by). Capture them at the pipeline step and on the post
record:

```json
{"primary": "<posting account>", "originator": "<quoted creator or null>",
 "all": ["..."], "roles": ["author", "quoted", "credited"]}
```

Rules:

- Dedupe handles; preserve order (primary first).
- Metadata is the audit trail. The body gets attribution only when it reads naturally — never as a
  mechanical "@handle says" prefix.
- The reply lane needs the same distinction: answer `owner`, never attribute the `quoted_owner`'s words to
  the posting account. Store both in the ledger.

## Rehearsal gate instead of prompt wording

Prompt instructions alone do not hold. Add a deterministic check that rejects a draft containing:

- an attribution verb after a handle (`@x says|notes|explains|writes`),
- a bare-handle attribution opener,
- a pronoun referring to the author after an attribution verb (he/she/his/her/him/hers),
- third-person narration of the post itself ("the post/source/author says").

Wire it into the existing content-rejection path so it fires on every draft and feeds the retry
instruction, and test it against a real rejected post plus a first-person draft that must pass.
