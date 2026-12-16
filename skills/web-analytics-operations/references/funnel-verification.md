# Verifying a funnel end to end

A funnel number is trustworthy only once every link in the chain has been observed working.

## The chain

1. **The element exists** on the live page (a styled link, not a dead one).
2. **The listener fires.** The page's analytics layer usually binds a capture-phase click listener
   plus a set of custom-event listeners. Custom events are the fragile half: the widget dispatches,
   the analytics layer listens, and nothing enforces the pair.
3. **The event leaves the browser.** Watch the capture request in a bot-masked browser.
4. **The event is stored.** Read it back with a per-day, per-event query.
5. **The backend records the outcome.** The app that owns the conversion has its own record count.

## The dispatch/listener contract

When a widget tracks itself by dispatching `CustomEvent`s that a separate analytics file listens
for, a refactor on either side breaks the pair silently and asymmetrically. Grep BOTH files:

```bash
grep -n 'dispatchEvent' site/assets/widget.js        # producers
grep -n 'addEventListener' site/assets/analytics.js  # consumers
```

Every consumer with no producer is a dead metric. A surviving sibling event (the widget-open event
still firing while the widget-action event is silent) is the signature: the widget loads fine and
the step after it has been unmeasured for as long as nobody looked.

Confirm with raw rows before reporting anything:

```sql
SELECT timestamp, properties.path FROM events
WHERE event = 'ts_chat_message_sent' ORDER BY timestamp DESC LIMIT 6
```

The last timestamp is the real cutoff. Then find when it was removed:

```bash
git log -S 'ts:chat-message-sent' --oneline -- site/assets/chat.js
git show <sha> -- site/assets/chat.js | grep -nE '^[+-].*dispatchEvent'
```

## The backend cross-check

Click counts and record counts measure different moments and legitimately differ. A *large* gap is a
lead: on one funnel the event store showed 38 handoff clicks against 14 stored consents — roughly two
thirds of clicks never became a record, which is either a failed write or a broken projection
downstream. Report both numbers side by side and state where the loss happens.

## Proving the fix

- Write the test so it exercises the dispatch, not the surrounding refactor.
- Prove it fails without the fix: stash the source change, run the test, confirm exactly that test
  fails, restore, re-run green. A test authored after the fix can pass for the wrong reason.
- Run the whole suite before claiming nothing else broke.
- The client-side event array (e.g. `window.__events`) is a fast local check that the layer ran; it
  is not evidence of delivery. Only the store is.
- The fix is not live until the SHIPPED artifact is the one you merged: fetch the exact asset URL a
  live page requests, cache-buster query string included, and hash-compare it to your commit. The
  local test proves the code is right; the deployed bytes prove anyone is running it. (Artifact and
  deployment-record verification: `self-hosted-deploy-ops`, pitfall on static-site deploys.)
- Where a dispatch fires before a navigation, prove the delivery too: watch the capture request leave
  the browser AND read the event back, because a passing local test plus an unverified deploy is how a
  tracking fix is reported done while the live site still drops every event.
- Dispatch the event *before* a navigation the conversion triggers (opening an app, redirecting).
  The send survives the page change, but anything queued after it may not.
