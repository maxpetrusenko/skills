# NBIS/eApp session timeout and active-browser handling

Session signal: Max complained that slow replies/actions risked eApp logout. Treat NBIS/eApp as a live, timeout-prone form, not a leisurely research task.

Reusable lessons:

- Once the user is authenticated and the form is open, prioritize short section-by-section action over long progress explanations.
- Do prerequisite research before login when possible. After login, use already-cached sources and only look up missing fields when the current page requires them.
- Avoid URL-jumping between major sections when the app has fragile session state. Prefer in-app navigation and save/review controls.
- If the app redirects to landing/login, do not attempt credentials or MFA. Tell Max exactly that the session gate is back and ask him to re-enter; resume only after the form page is visible.
- For high-sensitivity forms, continue the conservative rule: fill confirmed values, leave ambiguous required items for review, and never cross final certification/submission without explicit authorization.
- Final/status replies during active eApp work should be terse: what was saved, current gate/page, what remains, and what action Max needs to take, without echoing sensitive values.
