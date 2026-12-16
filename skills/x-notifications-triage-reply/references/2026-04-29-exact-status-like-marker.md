# 2026-04-29 exact-status like marker lesson

During a bounded Notifications triage pass, the feed candidate `https://x.com/hassan_malik55/status/2049481109751398535` was opened directly. It was a likely-human, low-effort follow-up (`Come on...`) in an already-engaged thread, so the right action was like-only.

What failed:
- Clicking broad `button[data-testid="like"]` on the status page returned `Selector matched multiple elements`.
- After hydration, the conversation contained multiple articles/replies and multiple like buttons; broad selectors were unsafe.

Working pattern:
1. Keep the target status URL explicit.
2. Mark only the `article` whose status links include that target URL.
3. Click `[data-hermes-like="1"]`.
4. Re-run the marker and require `result: already-liked` before logging liked.

Minimal marker:
```js
(() => {
  const target = 'https://x.com/<handle>/status/<id>';
  document.querySelectorAll('[data-hermes-like]').forEach(n => n.removeAttribute('data-hermes-like'));
  for (const article of document.querySelectorAll('article')) {
    const hrefs = [...article.querySelectorAll('a[href*="/status/"]')]
      .map(a => a.href.replace(/\/analytics$/, ''));
    if (hrefs.includes(target)) {
      const unlike = article.querySelector('button[data-testid="unlike"]');
      const like = article.querySelector('button[data-testid="like"]');
      if (unlike) return JSON.stringify({result: 'already-liked', text: article.innerText.slice(0,220)});
      if (!like) return JSON.stringify({result: 'no-like-button', text: article.innerText.slice(0,220)});
      like.setAttribute('data-hermes-like','1');
      return JSON.stringify({result: 'marked', text: article.innerText.slice(0,220)});
    }
  }
  return JSON.stringify({result: 'not-found'});
})()
```

Continuity note:
- This was logged as like-only, not reply: terse follow-up after an existing @maxsagent engagement is attention, not a concrete question.
