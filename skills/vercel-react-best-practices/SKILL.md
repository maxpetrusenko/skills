---
name: vercel-react-best-practices
description: "React and Next.js work: enforce rules with the official ESLint plugins and measure performance instead of reading rule lists"
lint-targets: eslint-plugin-react-hooks, eslint-plugin-jsx-a11y, eslint-config-next, eslint-plugin-react-compiler
---

# Vercel React Best Practices

Enforce with tools, not prose:
- `eslint-plugin-react-hooks` (`rules-of-hooks`, `exhaustive-deps`) and `eslint-plugin-jsx-a11y`; in Next.js use `eslint-config-next/core-web-vitals`.
- Run `tsc --noEmit` and `next build`; read the build's bundle size table. Use the React Compiler's `eslint-plugin-react-compiler` where adopted.

Judgment the linter cannot catch:
- Remove request waterfalls first: start independent fetches together (`Promise.all`), stream with Suspense, keep data fetching on the server.
- Cut client JS: keep components server by default, add `'use client'` only at interactive leaves, lazy-load heavy components.
- Measure before memoizing; fix the state shape or move state down before reaching for `memo`/`useMemo`.
