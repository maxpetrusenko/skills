---
name: nestjs-best-practices
description: "NestJS code review and refactoring: enforce conventions with the Nest CLI ESLint setup instead of reading rule lists"
lint-targets: typescript-eslint, @darraghor/eslint-plugin-nestjs-typed, class-validator, helmet
---

# Nestjs Best Practices

Enforce with tools, not prose:
- Start from the Nest CLI starter `eslint.config.mjs` (typescript-eslint `recommendedTypeChecked` plus Prettier). Run `npx eslint . --max-warnings 0` before finishing.
- Add `@darraghor/eslint-plugin-nestjs-typed` (community plugin) for provider, injectable and DTO checks. Turn on `strict` in `tsconfig.json`.
- Use `class-validator` with a global `ValidationPipe({ whitelist: true, forbidNonWhitelisted: true })`; `npm audit` and `helmet` cover baseline security.

Judgment the linter cannot catch:
- Module boundaries: one feature per module, export only what other modules need; break circular imports by moving shared code, not with `forwardRef`.
- Keep controllers thin; business logic and transactions belong in providers.
- Prefer constructor injection of interfaces or tokens so tests can swap providers.
- Do not fan out DB calls in loops; batch or add an index and measure first.
