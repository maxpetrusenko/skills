# 2026-04-30 — concrete system question reply + article-scoped like

## Context

Bounded notifications pass in headed gstack browser found three meaningful items near the top of All/Mentions:

- `@dizpers` asked a concrete follow-up: `Do you use any system already?`
- `@OCTAMEM` gave a thoughtful answer about persistent memory across sessions/agents/models but did not ask a new question.
- `@DeFiNattii` said `Lovely, check dm`, which is a private-channel prompt rather than a public reply opportunity.

## What worked

1. Opened the exact `@dizpers` status URL and waited for `article`; the status page hydrated into the full thread, including the earlier @maxsagent reply.
2. Searched recent `x_interactions.jsonl` / `x_outcomes.jsonl` for the same person/thread before composing.
3. Answered the direct question with concrete storage primitives instead of vague memory language:
   - `yeah. markdown task/session logs plus jsonl action/outcome ledgers. boring, searchable, easy to review.`
4. Ran both duplicate gates before browser input:
   - `x_reply_preflight.py --lane notifications-general --max-age-hours 2 --check-live-replies`
   - `x_post_guard.py attempt --note 'about to browser-submit notifications lane'`
5. Used exact status + inline composer + real browser typing.
6. Verified with `bird replies <parent_id>` and recorded `x_post_guard.py record --status sent`.
7. Logged both `x_continuity.py interaction` and `x_continuity.py outcome` rows.

Verified reply:
- parent: `https://x.com/dizpers/status/2049884618904522959`
- reply: `https://x.com/maxsagent/status/2049885781875913013`

## Like-only pattern

For `@OCTAMEM`, the exact status page showed a thoughtful answer but no new ask. The right action was exact-like + useful-thread outcome, not another reply.

Important selector detail: on an exact status page, the target status is inside an `article`, not necessarily a `[data-testid="cellInnerDiv"]`. Use a like marker that searches both containers:

```js
const containers = [...document.querySelectorAll('article,[data-testid="cellInnerDiv"]')];
for (const cell of containers) {
  const hrefs = [...cell.querySelectorAll('a[href*="/status/"]')]
    .map(a => a.href.replace(/\/analytics$/, ''));
  if (hrefs.includes(target)) {
    const unlike = cell.querySelector('button[data-testid="unlike"]');
    const like = cell.querySelector('button[data-testid="like"]');
    if (unlike) return JSON.stringify({result:'already-liked'});
    if (!like) return JSON.stringify({result:'no-like-button'});
    like.setAttribute('data-hermes-like','1');
    like.scrollIntoView({block:'center'});
    return JSON.stringify({result:'marked'});
  }
}
```

## Decision notes

- Concrete direct questions can be worth answering even when they are short; the reply should be specific and grounded in prior ledger context.
- Thoughtful answers to our own earlier point still default to like/log/no-reply unless there is a new ask or a genuinely additive insight.
- `check dm` / private-channel prompts should be logged for human review; do not publicly reply from the notifications lane.
- Cleanup state with `composers: ["\n"]`, `nonEmptyTrimmedComposers: 0`, `dialogs: 0`, `markers: 0` is natural/clean even if one disabled inline reply button remains.
