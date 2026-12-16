# wa_pipeline Regression Pattern

Session-derived example for deterministic WhatsApp policy gates.

## Failure pattern

A gate checked a Balinese-language redirect before checking the authoritative +62 hard-silence rule. It also accepted a translation argument but evaluated only the original text, and phone detection handled only a narrow `+62` formatting shape.

## Safe fix shape

- Build a lowercase policy view from original + translation.
- Evaluate hard silence first.
- Normalize phone input by stripping non-digits, removing `00`, and converting a local leading `0` to `62`.
- Keep replies and unrelated routing behavior unchanged.

## Regression cases

1. +62 sender + Indonesian/Balinese name + Balinese marker => `silence|not-taking-bookings`.
2. Indonesian intent visible only in translation => hard silence.
3. Booking intent visible only in translation => deterministic booking-policy reply.
4. `+62`, `62`, `0062`, and local `0...` formats => recognized consistently.
5. Non-Indonesian Balinese text without hard-silence context => language redirect.

## Verification record format

Run the focused pytest target with the project-supported runner, then syntax compilation and `git diff --check`. If the full suite has unrelated collection failures, report them as baseline blockers rather than claiming a full-suite pass.
