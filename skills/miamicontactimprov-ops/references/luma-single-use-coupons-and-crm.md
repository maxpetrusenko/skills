# Luma single-use coupons and CRM attendance notes

Use when a coupon must belong to one person, or when Max supplies attendance evidence for the CRM.

## Create a true single-use coupon

1. Open the event in the existing headed `agent-browser` session: event page -> **Manage** -> **Registration** -> **Coupons** -> **Create**.
2. Enter the exact code. Select **Percent Off**, set 50. Toggle **Limited Uses** on; the **Total Uses** field defaults to 1. Confirm the form shows `1` and `50` before submitting.
3. Luma's toast is optimistic. **Reload the Registration page** and verify the row reads `50% off · 0/1 used`. Open the row and confirm `Type: 50% off` and `0/1 used`.
4. Use `https://luma.com/<event-slug>?coupon=<CODE>` for the guest link. The public page should say `The coupon <CODE> will be applied at checkout.` Loading it does not consume a use; re-check `0/1 used` after previewing links.
5. Search each candidate code before creation, and use `FRIEND50` (or another known code) as a search control. A search that returns no row for a known code is broken, not proof the code is free.
6. The old `scripts/luma coupons` helper is event-scoped and effectively unlimited; it cannot bind a single use to one person. Do not use it for a personal winback.

## CRM evidence notes

- Patch only `Notes` (append with a dated marker such as `[t116u 2026-11-05 Max evidence]`). Do not promote an RSVP/Going status into `Attendance`, `Confirmed visits`, or a check-in claim.
- Keep separate records separate. Known traps: Nina Victoria (`eninal09`) vs Nina Deluz vs Nina Neighbor; Vale🦋 (`130...1925`, Oct 23 thread) vs the other Vale (`178...3458`, two RSVPs); Aimee WhatsApp vs Aimee Celenza email; Roman Rajah vs Aleksei Romanov.
- Roman Rajah had no CRM row; create one from `05-crm/wa-save-2026-10-19-roman.csv`, parent data source `42c272b5-6797-833c-ba07-075cb9b720d2`, and do not merge Aleksei.
- Read every touched page back with `ntn api v1/pages/<id>` and assert the marker is present. Check for duplicate rows after creation.

## Held drafts

Never write a personal draft into `03-messages/plan-<date>.json`; `ci_sender.py` loads that path by date. Put held work orders under `05-crm/held/` with `status: HELD_NO_SEND`, `queue.executable: false`, and no plan file. If a draft must be sendable later, the orchestrator reviews it and creates a separate send workflow.

## Pitfalls

- The Luma coupon list can change under a running task (another lane may create codes). Search exact codes and report concurrent codes; do not delete another lane's coupons.
- `Confirmed visits` and `Classes attended` are rollups/formulas and may render empty in a page GET. Read the row through `ntn datasources query` for display values, but prove the write with the page's `Notes` rich_text.
