# X lets-connect one-target GPT-5.5 run — 2026-05-06

Session detail from the `x-lets-connect-browser-one-by-one-gpt55` cron lane. The run succeeded, but exposed three reusable implementation details.

## Result

- Provider/model: `openai-codex/gpt-5.5`
- Lane: headed gstack browser, one target only
- Target: `@searchenginepr`, `https://x.com/searchenginepr/status/2052115462625067198`
- Reply: `SEO plus web design is a useful combo for local lead gen. Let's connect.`
- Verified reply URL: `https://x.com/maxsagent/status/2052117393455919386`
- Follow verified via `bird following --count 200 --json` containing username `searchenginepr`
- Cleanup verified: no dialogs, no `/compose/post`, no non-empty composers, no `data-hermes-*` markers

## Preflight nuance: logged-in page text can contain false blocker phrases

The mandated auth probe checked body text for `Sign up` and `Something went wrong`. On a healthy logged-in X Home page, both appeared in non-auth/challenge areas:

- `Sign up for free` in a WSJ ad card
- `Something went wrong. Try reloading.` in a right-rail/sidebar module

Do not classify browser auth as failed from those regexes alone when the headed surface also shows:

- URL/title are `https://x.com/home` / `Home / X`
- account text contains `Max's Agent` / `@maxsagent`
- Home, Search, and Post controls are present
- no login wall owns the main app surface

If the regex fires, run a small context probe around the matched phrase before stopping. Treat auth as blocked only when the blocker is in the main login/challenge surface or the core logged-in UI/account proof is missing.

## Guard parsing nuance

Some gates, especially `x_reply_quality_gate.py`, print pretty multi-line JSON. Do not parse only the last stdout line. Parse stdout as a whole JSON object first, or scan for the outer JSON object. Require `allowed: true` from each guard before typing.

Used guard order:

1. `x_reply_quality_gate.py`
2. `x_visible_card_guard.py check`
3. `x_reply_preflight.py --check-live-replies --allow-networking-copy`
4. `x_reply_decision_boundary.py --dry-run`
5. `x_post_guard.py attempt`
6. browser type/submit
7. bird readback
8. `x_post_guard.py record --status sent`
9. `x_continuity.py interaction`

## Bird follow verification nuance

`bird following` does not accept a username positional argument. This fails:

```bash
bird --chrome-profile 'Profile 3' --cookie-source chrome --plain following searchenginepr
```

Verify follow by listing following and checking JSON:

```bash
bird --chrome-profile 'Profile 3' --cookie-source chrome following --count 200 --json \
  | python3 -c 'import json,sys; data=json.load(sys.stdin); print(any((u.get("username","").lower()=="searchenginepr") for u in data))'
```

For larger accounts or older follows, paginate with `--all --max-pages <N>` if needed, but keep verification bounded in cron.

## Cleanup probe

Use a single JS probe before final response:

```js
(() => {
  const norm=s=>(s||"").replace(/\s+/g," ").trim();
  return JSON.stringify({
    url: location.href,
    composeUrl: location.pathname === "/compose/post",
    dialogs: document.querySelectorAll('[role=dialog]').length,
    nonEmptyComposerCount: [...document.querySelectorAll('[data-testid=tweetTextarea_0]')]
      .filter(el => norm(el.innerText)).length,
    hermesMarkers: document.querySelectorAll('[data-hermes-target],[data-hermes-reply],[data-hermes-open-target],[data-hermes]').length
  });
})()
```

Clean means `dialogs=0`, `composeUrl=false`, `nonEmptyComposerCount=0`, and `hermesMarkers=0`.
