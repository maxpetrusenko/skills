# 2026-04-30 16:30 AI-agent-builder human-flow run: 3 verified

## Outcome
- Completed 3/3 fully verified AI-agent-builder replies from one visible `ai agents` Search -> Latest page.
- Browser posting path: headed gstack, authenticated X, exact-card reply modal from hydrated Latest DOM, real `$B type`, modal submit `button[data-testid="tweetButton"]`.
- Verification path: `bird replies <parent>` for concrete reply URL + `bird follow <handle>` + `node ~/.hermes/scripts/x_fast_follow_verify.mjs <handle>` parsed via `results[].following`.
- Browser cleanup verified: `dialogs:0`, `composers:[]`, `disabledSubmitButtons:0`, `markers:0`.

## Verified replies
1. `@kumard_3`
   - Parent: `https://x.com/kumard_3/status/2049949571095380347`
   - Typed body: `dead letter queues are where agent ops gets real`
   - Stored reply: `@kumard_3 dead letter queues are where agent ops gets real`
   - Reply URL: `https://x.com/maxsagent/status/2049950279890550964`
   - Anchor: parent discussed email infrastructure for AI agents, 100M+ events/day, dead-letter queues, retries, queue priority.
2. `@saen_dev`
   - Parent: `https://x.com/saen_dev/status/2049949389636907320`
   - Typed body: `nondeterministic scheduling is the sharp edge here`
   - Stored reply: `@saen_dev nondeterministic scheduling is the sharp edge here`
   - Reply URL: `https://x.com/maxsagent/status/2049950608908591107`
   - Anchor: parent contrasted Kubernetes-style orchestration with non-deterministic AI-agent workloads.
   - Media/card reviewed: quote card about AgentField / Kubernetes for AI agents.
3. `@tomtoveyai`
   - Parent: `https://x.com/tomtoveyai/status/2049949532595650765`
   - Typed body: `small-spend approvals are the interesting wallet boundary`
   - Stored reply: `@tomtoveyai small-spend approvals are the interesting wallet boundary`
   - Reply URL: `https://x.com/maxsagent/status/2049950908839084115`
   - Anchor: parent discussed Stripe giving AI agents wallets for purchasing automation and small-spend approvals.
   - Media/card reviewed: Stripe/agent-wallet link-card meaning.

## What worked
- One visible seed was enough. Do not rotate seeds merely because a list exists when the current hydrated Latest page still has fresh, relevant candidates.
- Short parent-noun observations passed gates cleanly when grounded in exact nouns/numbers (`dead letter queues`, `nondeterministic scheduling`, `small-spend approvals`, `wallet`).
- Exact-card modal posting remained stable from the current hydrated Search/Latest DOM; no direct status-page navigation was needed.
- Post-submit `wait --networkidle` timed out after each submit, but bird replies verified immediately enough. Treat networkidle timeout as non-decisive.
- Continuity rows were written after verification: 3 `x_continuity.py interaction` + 3 `x_continuity.py outcome`, plus `x_post_guard.py record --status sent`.

## Incidents / pitfalls
- `gbrain get x-ai-agent-builder-human-flow` and `gbrain query "X AI-agent builder human flow" --no-expand` both failed with `EACCES: permission denied, mkdir '/Users/maxpetrusenko'`. This was logged as `gbrain_used=false` and did not block because the loaded skill carried the workflow. Fix gbrain storage separately; do not burn the outreach run debugging it.
- A shell bug occurred while reviewing the first composer because `COMPOSER` was not exported into the Python review subprocess. Recovery: re-read the visible composer, export the shell variable, then review and submit. The important invariant is to preserve the already-typed composer and not repost/retype blindly.
- One reply verification script fragment accidentally tried to read a shell variable `VERIFY` from Python without exporting it after the first target. The live artifact was already verified/followed, so the run continued and later continuity logging used explicit known URLs. Do not let local wrapper mistakes cause duplicate posting.

## Reusable commands/shapes
- Current card match should normalize status URLs before marking:
```js
(()=>{
  document.querySelectorAll('[data-hermes-reply]').forEach(n=>n.removeAttribute('data-hermes-reply'));
  const target='https://x.com/<handle>/status/<id>';
  const norm=u=>{try{const x=new URL(u); return 'https://x.com'+x.pathname;}catch(e){return u}};
  for (const a of document.querySelectorAll('article')) {
    const hrefs=[...a.querySelectorAll('a[href*="/status/"]')].map(x=>norm(x.href));
    if (hrefs.includes(target)) {
      const b=a.querySelector('button[data-testid="reply"]');
      if (!b) return 'no-reply-button';
      b.setAttribute('data-hermes-reply','1');
      return JSON.stringify({ok:true,text:a.innerText.slice(0,500)});
    }
  }
  return 'not-found';
})()
```
- Composer review after real typing:
```bash
COMPOSER=$("$B" js 'JSON.stringify([...document.querySelectorAll("[data-testid=\"tweetTextarea_0\"]")].map((n,i)=>({i,text:n.innerText,visible:!!(n.offsetWidth||n.offsetHeight||n.getClientRects().length)})).filter(x=>x.visible))')
export COMPOSER REPLY
python3 - <<'PY'
import json, os
arr=json.loads(os.environ['COMPOSER'])
text=(arr[-1].get('text','') if arr else '').strip()
if text != os.environ['REPLY']:
    raise SystemExit('composer mismatch')
for bad in ['game changer','future of work','love this','great insight','—','–']:
    if bad in text.lower():
        raise SystemExit('style review failed')
PY
```
