# Auth footer typography: global span override (2026-05-04)

## Symptom

On `/signin` and `/signup`, the last footer line looked visually too large:

- `Don't have an account?` / `Already have an account?` rendered about `19.84px`.
- Adjacent link (`Sign up` / `Log in`) rendered `14px`.
- Nearby privacy/body text rendered `14px`.

## Root cause

A global rule matched bare spans:

```css
p, span {
  font-size: clamp(16px, 1rem + 0.3vw, 20px);
  font-weight: 400;
  line-height: 1.2;
}
```

`SignInScreen` footer put the non-link text in a plain `<span>`, while `.signin-card__login-link` already inherited the footer size. The global `span` rule overrode the footer container's `font-size: 14px` for the plain text only.

## Fix pattern

Patch the component-level wrapper, not the global rule, unless doing a broader typography cleanup. The footer should use the same responsive support-copy scale as the privacy/body copy, then make nested text inherit it:

```scss
.signin-card {
  &__footer {
    font-size: clamp(12px, 0.8rem + 0.12vw, 14px);
    line-height: 1.25;

    span {
      font-family: inherit;
      font-size: inherit;
      font-weight: inherit;
      line-height: inherit;
      letter-spacing: inherit;
      color: inherit;
    }
  }
}
```

This keeps auth footer typography coherent with nearby copy without changing global typography risk across the app.

## Verification recipe

1. Build first:

```bash
npm run build
```

2. Serve a production build if the CRA dev server is stale/noisy. If direct `/signin` on the static server returns the static server's 404, open `/` then push route in the browser:

```js
history.pushState({}, '', '/signin');
window.dispatchEvent(new PopStateEvent('popstate'));
```

3. Runtime-check computed styles:

```js
(() => {
  const sels = [
    '.signin-card__footer',
    '.signin-card__footer span',
    '.signin-card__login-link',
    '.signin-card__privacy',
    '.signin-card__text p',
  ];
  return sels.map(sel => {
    const el = document.querySelector(sel);
    const cs = getComputedStyle(el);
    return {
      sel,
      text: el.textContent.trim().replace(/\s+/g, ' '),
      fontSize: cs.fontSize,
      lineHeight: cs.lineHeight,
      fontWeight: cs.fontWeight,
    };
  });
})()
```

Expected auth footer result after fix:

- desktop footer span/link: `14px / 17.5px`
- desktop privacy/body text: `14px / 17.5px`
- mobile footer span/link: same clamp as privacy copy; e.g. `13.268px / 16.585px` at `390px` wide
- mobile privacy/body text: same as footer at that width

4. Check both modes:

- `/signin`: `Don't have an account? Sign up`
- `/signup`: `Already have an account? Log in`

5. Run targeted auth tests:

```bash
CI=true npm test -- --runTestsByPath src/components/SignInScreen/SignInScreen.test.js src/__tests__/auth/login-flow.test.js --watchAll=false
```

## Pitfalls

- Browser visual snapshots can hide empty paragraphs/labels; use computed style probes for small typography regressions.
- A footer parent having the right `font-size` is not enough if child spans are caught by global `span` rules.
- Local `.env.local` may enable `REACT_APP_DEV_AUTH_BYPASS=1`, which can redirect `/signin` and `/signup` to `/lobby` after auth state resolves. For auth-screen visual checks, either use a dev server without the bypass env or probe the SignInScreen before redirect/within a clean browser context and confirm the queried `.signin-card__*` elements are still present.
