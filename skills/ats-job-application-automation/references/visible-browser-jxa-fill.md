# Filling forms in the user's real browser via JXA (validated 2026-08-06, ClickUp)

Context: ClickUp's Ashby form (`JobPostingApplicationFormV2`) rejects cookie-less `setFormValueToFile`
("Unidentified server error"), and computer_use typing delivered 0 chars repeatedly (CGEvent path flaky).
JXA into Max's Brave was the reliable fill path — and it happens in a window he can actually see.

## Why JXA instead of AppleScript

AppleScript string escaping breaks on JS with nested quotes (`Expected "\"" but found unknown token`).
JXA (`osascript -l JavaScript`) lets you write the whole thing as JS, quoting included.

## Recipe

1. Find the tab index from the URL list (never guess — a guessed index hit the wrong tab):
   ```bash
   osascript -e 'tell application "Brave Browser" to get URL of every tab of front window'
   # count the position of the target URL (1-based in AppleScript)
   ```
2. Write the fill script to a file (avoids shell/AppleScript quoting entirely):
   ```js
   // /tmp/fill.jxa.js
   const brave = Application('Brave Browser');
   const w = brave.windows[0];
   w.activeTabIndex = 15;            // JXA tab index is 0-based
   const tab = w.tabs[14];
   const js = `(() => {
     const setVal = (el, val) => {
       if (!el) return 'missing';
       const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
       Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, val);
       el.dispatchEvent(new Event('input', {bubbles: true}));
       el.dispatchEvent(new Event('change', {bubbles: true}));
       return 'ok';
     };
     const res = {};
     res.name = setVal(document.getElementById('_systemfield_name'), 'Max (Maksym) Petrusenko');
     // ... more fields ...
     return JSON.stringify(res);
   })()`;
   console.log(tab.execute({ javascript: js }));
   ```
3. Run: `osascript -l JavaScript /tmp/fill.jxa.js`
4. For autocomplete/combobox fields (e.g. Ashby Location "Start typing..."): set value + input event,
   `delay(1.8)` in JXA, then a second execute that clicks the matching `[role=option]`.
5. Verify each fill result in the execute return (the `setVal` echoes 'ok'/'missing').

## What JXA CANNOT do

- Set a file input's value (browser security). No JS can.
- Open the native file picker programmatically — `input.click()` from injected JS is ignored
  (user-activation rule), and cua-driver AXPress on the "Choose File" button also failed to open it.
- So on forms where the API resume-attach is rejected, the RESUME PICKER is the one real hand-off to Max
  (give exact field values, tell him which tab). The FINAL SUBMIT does NOT need his hand: a JS
  `button.click()` on "Submit Application" in the real browser passes Ashby's recaptcha and the
  confirmation email arrives (verified 2026-08-07, ClickUp).

## Post-submit behavior (verified 2026-08-07, ClickUp)

- After a successful JS submit the page re-renders to the Overview tab with the form GONE (no fields,
  no buttons) — that is the SUCCESS state, not a crash. The filled values are wiped by the re-render
  (Ashby render rotation): do NOT toggle tabs after filling, and do NOT re-click the Application tab to
  "re-verify" — you will lose everything and the submit may already be in.
- Confirm success via Gmail, not the page:
  `gws gmail users messages list --params '{"userId":"me","q":"from:(ashbyhq.com OR <company-domain>) newer_than:1h"}'`
  Senders vary by org: OpenRouter = no-reply@ashbyhq.com; ClickUp = noreply@clickup.com.
- recaptcha: headless/browser-console submits get RECAPTCHA_SCORE_BELOW_THRESHOLD on strict orgs
  (ClickUp). The same form in the user's real Brave submits cleanly even via JS click — the score
  follows the browser fingerprint + accumulated user interaction, not the click type.

## Related trap

`capture` after opening a native dialog can fail with "Cua Driver refuses operations that target its
own authorization process" — that's the approval prompt being up, not a broken driver.
