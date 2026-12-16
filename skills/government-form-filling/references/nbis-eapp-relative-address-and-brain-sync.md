# NBIS/eApp relative address + brain/source sync pattern

Session-derived pattern from a live NBIS/eApp relatives pass.

## When Max supplies corrected relative addresses mid-session

- Treat the direct user message as the highest-authority source for that field.
- Fill only the specific field implied by the instruction. If Max says “use Kharkiv addr for parents-in-law,” use the Kharkiv address as current address for both in-law entries; capture any other supplied address as a secondary family-record/review fact rather than putting it into the current-address field.
- Save immediately after the edit and verify the page shows a fresh saved state.
- Visit the section review page afterward if safe; verify the section remains complete rather than trusting the save button alone.
- Update both the local source tracker/unresolved ledger and GBrain/person pages so the same address doesn’t have to be re-found later.
- In final reports, do not print credential-like numbers. Address summaries are usually OK if just supplied by Max, but keep the final terse and avoid dumping unrelated sensitive form values visible during review.

## Efficient eApp UI technique

For repeated relatives where labels/refs shift:

1. Inspect all `input,select,textarea` controls.
2. Segment each relative block by the `dropdown` control whose value/placeholder is the relative type.
3. Target specific relative types, e.g. `Mother-in-law` and `Father-in-law`.
4. For current-address fields inside a relative block, choose the last address field group in that block (`street`, `street2`, `city`, `country`) rather than the first, because earlier address groups may be birthplace or historical data.
5. Set values through the native HTMLInputElement value setter and dispatch `input`, `change`, and `blur` events so React/eApp state notices the change.
6. Save, wait, and verify via snapshot/text that the fields and saved state persisted.

This is safer than hard-coding transient `@eNN` refs when the page contains many expanded repeated relatives.
