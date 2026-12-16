# Visual Widget Debugging

Use this when a site has a custom chat/concierge widget that is visible in the browser but not properly exposed through the accessibility tree or normal browser snapshot refs.

## Workflow

1. Open the widget normally with browser click.
2. If the panel appears visually but the input/send controls do not appear in snapshot refs, inspect with `browser_console`.
3. Query for:
   - `textarea`, `input`, `button`
   - widget-specific classes
   - `__reactProps*` and `__reactFiber*` keys on nodes
4. Prefer real handler invocation over raw DOM value setting:
   - inspect textarea React props for `onChange`
   - inspect button props for `onClick`
   - inspect ancestor form fiber for `onSubmit`
5. If submission still fails, inspect hook state on the owning React component.
6. If a starter chip path works but freeform input does not, record it as a composer-state bug.

## Field-tested finding from maxpetrusenko.com concierge

Observed behavior across tools:
- the concierge panel became visible in DOM
- Hermes browser snapshot initially missed the real composer controls, so `browser_console` inspection was useful for proving the widget existed and was React/state-driven
- gstack browse produced the cleanest usable accessibility refs for the opened widget
- once the widget was opened through gstack, the real controls appeared as refs like:
  - open concierge button
  - starter chips
  - `Write to Max...` textbox
  - disabled send button that becomes enabled after fill
- the reliable submit path was not the blank send button click, but focusing the textbox, filling it, then pressing `Control+Enter`
- after send, the textbox became disabled and the page showed `Max's agent is typing`, confirming the message was accepted
- a newsletter modal later appeared and had to be dismissed with `Not now` so the conversation could continue visibly
- the bot then produced an in-thread WhatsApp fallback handoff and follow-up booking prompt
- after completing the full intake and explicitly approving a "real handoff", the bot stated it could not actually send messages to WhatsApp from the widget and instructed the user to copy/paste the handoff manually
- no embedded calendar appeared; the flow stopped at manual copy/paste instructions

Successful path:
1. Open page in gstack browse.
2. Run `snapshot -i`.
3. Click the concierge open button ref.
4. Run `snapshot -i` again.
5. Click the `Write to Max...` textbox ref.
6. Fill the textbox.
7. Press `Control+Enter`.
8. Poll with `text` until the bot reply appears.
9. If a newsletter popup appears, dismiss it and continue polling.
10. Count success only when the bot visibly posts a handoff line in-thread.

## Practical rule

When this happens:
- do not keep retrying synthetic DOM-only mutations
- capture that the widget is partially functional (starter chips work)
- classify freeform submission as a widget bug unless a real end-to-end browser typing path succeeds

## Useful browser_console patterns

Find widget nodes:
```js
[...document.querySelectorAll('[class*="ConciergeWidget"], textarea, button')]
```

Find React props key:
```js
Object.keys(node).find(k => k.startsWith('__reactProps'))
```

Find React fiber key:
```js
Object.keys(node).find(k => k.startsWith('__reactFiber'))
```

Walk up to form fiber:
```js
let fiber = node[fiberKey];
while (fiber && !(typeof fiber.type === 'string' && fiber.type === 'form')) fiber = fiber.return;
```

Inspect hook states on owning component:
```js
let fiber = node[fiberKey];
while (fiber && !(typeof fiber.type === 'function' || typeof fiber.elementType === 'function')) fiber = fiber.return;
let hook = fiber.memoizedState;
```
