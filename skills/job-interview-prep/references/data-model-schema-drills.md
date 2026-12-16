# Data-model / schema-design rounds

Trigger: he pastes a domain sentence ("designing DB supermarket POS, cashiers scan products,
transactions, line items, receipt generated") and either asks for the schema or pastes his own
table list ending in "this?". Later turns walk the same model: discount mechanics, refunds, tax
placement, then expansion into new departments and serialized goods.

## Answer shape

1. **Verdict first, ranked by what breaks the books.** A pasted schema gets "three things wrong,
   in order of severity" before any replacement DDL. Name the redundant table, then the misplaced
   column, then the missing key.
2. **Corrected model in HIS notation.** Keep the names he used (Product, Transactions, Line items)
   and show the fix inside them, so the diff is legible against what he typed. Renaming everything
   to your taste hides the lesson.
3. **Invariants as a runnable check, then the run.** An audit view that must return zero rows plus
  the psql output proving it. A schema handed over un-run is an opinion.
4. **Cut to the slice he asks for next.** "simper" / "shortly" / "only refund talk" / "simple ones"
   means drop the surrounding design and answer only that piece. The four-table floor version (product,
   sale, sale_line, receipt) IS a legitimate answer when he asks for simpler, followed by one line
   naming what it costs (no sessions/Z, no returns, no idempotency, no tenders).
5. **Give the spoken version too.** He is rehearsing out loud: end schema talk with the 3-4 sentences
   or the one-liner he can say to an interviewer ("unit price stays truthful, the promo becomes cents
   on the line, tax comes off the net, the receipt and the refund both read from that line").

## Mental-model corrections that recur

- **Header vs line.** A transaction's products live in the line items, only. `id_product` on the
  header or on the receipt is the classic mistake: one column cannot hold a basket.
- **A many-to-many with attributes IS the line table.** "Product has many sales" does not need a
  `Product_Sale` join table when the relationship carries qty/price/tax — that table already exists
  and is called sale_line. Deleting the join table is usually the single biggest win in a pasted model.
- **Transaction and receipt are one concept.** Sale = header with totals and a receipt number;
  receipt = frozen render of that header plus its lines. Two tables each holding products is one
  table too many.
- **Availability is not a product property.** Sold/avail is stock per location. Product status is
  active/discontinued.
- **Line text is a snapshot.** `description` lives on the line (plus `product_id` for reporting), or a
  renamed product retroactively rewrites old receipts.

## Always-on modeling rules

- Money is integer cents (`bigint`), quantity is `numeric(12,3)` for weighed goods. Never float,
  never `num`.
- **Snapshot on the line:** description, unit price, tax rate, tax amount, tax category, promo id.
  A receipt is rendered from the snapshot and never from a join to the live product/price/rate tables.
- **Posted rows are immutable.** Corrections are new rows: void references the original, returns
  reference line ids, adjustments are explicit negative discounts.
- **Discount has two objects:** the offer (catalog: `promo` + `promo_product`, threshold/group price/
  percent/date span) and the money granted (transaction: `sale_discount` with sale_id, nullable
  line_id, promo_id, kind, amount_cents). Never re-evaluate an old rule against an old sale.
- **Multi-buy never fakes a unit price.** Keep `unit_price_cents` at the shelf price and compute
  `groups = qty // threshold; discount = groups * (unit * threshold - group_price)`, remainder units
  at list. Receipt prints "3 for $10, saved 2.00". Tax is computed on the net after discount.
- **Order-level money must be allocated down to lines** (proportional, half-up, leftover cents to the
  largest line) before tax, or partial returns refund tax that was never charged.
- **Refunds recompute, they do not allocate:** `refund = what they paid - what their remaining qty is
  worth under the same promo`. Counters `refunded_qty` / `refunded_cents` on the line are the only
  mutable fields, each capped (`refunded_qty <= qty`). A partial refund that breaks a completed group
  posts an explicit adjustment rather than editing the sale.
- **Tax lives in three places, each answering a different question:** `product.tax_category_id` (what
  kind of thing it is), a dated `tax_rate` table (what percent applies), and `sale_line.tax_rate_bp` +
  `tax_cents` (what was actually charged). The product carries a category, never a rate.
- **Dated rates need an overlap constraint** or a scan silently resolves two open-ended rows:
  `span daterange generated always as (daterange(valid_from, coalesce(valid_to,'infinity'::date))) stored`
  plus `exclude using gist (category_id with =, jurisdiction with =, span with &&)` (`btree_gist`).
  Without it the same product returned 7.00 and 7.50 for one date.
- **Expansion is rows, not tables.** New departments/categories are inserts; new axes are columns
  (`kind` stock|service|fee|gift_card, `uom`, `serialized`, `age_restricted`, `hazmat`). A
  `garden_products` table is the fork in the road and the wrong one.
- **Serialized goods get `item_unit`** (product_id, serial, status in_stock|sold|returned|damaged,
  sale_line_id, `unique (product_id, serial)`). Serialized lines are qty 1 by construction, so two
  mowers are two lines with two serials and a double scan is caught by the unique key. Returns present
  the serial; warranty starts from the original line's sale date.
- **Warehouse means locations:** `location(store|warehouse|garden|yard)`, stock per (location, product),
  and warehouse-to-floor moves are stock movements, never sales.

## Offsite stock: never put availability in the checkout path

He raises it as a fork: should the cashier wait for stock confirmation, or sell now and reconcile later?
The answer is neither as stated. Split sale from fulfillment.

- **The register owns the money and the promise; the warehouse owns physical truth.** They meet in a
  fulfillment row, never in a synchronous call. A remote check inside the checkout transaction is an
  outage built on purpose: one WAN blip and every lane spins, and the cashier cannot tell slow from down.
- **Sell, promise, reconcile is the default.** `sale` finishes at the register in milliseconds;
  `fulfillment` carries its own states: promised, reserved, picked, shipped, delivered, and short which
  branches to refunded or substituted. The register only ever writes `promised`.
- **Oversell policy is per SKU, not per store:** `allow` for bulk grocery (an apology is cheaper than a
  queue), `confirm` for big ticket (a short soft hold with a fallback, never a hard block), `forbid` for
  serialized goods, where a serial must bind to a unit that exists before money is taken. Forbid is
  affordable precisely because serialized sales are rare.
- **Reservations are a TTL cache, not truth:** a locally synced on-hand count plus a reserved counter,
  expiring so abandoned baskets stop eating stock. The warehouse confirms asynchronously and can say short.
- **Promise a date, not a maybe.** Short means contact within a stated window and an automatic refund or
  substitution, which is what turns "they will reconcile later" into something the business can keep.
- **Guard every fulfillment transition with its expected state** (`update ... where state = 'promised'`),
  or two workers each fire a refund for the same short line and the customer is paid twice for one mower.
- Reconciliation is a nightly query over abnormal rows (promised past the promise date, short with no
  refund, expired reservations never released), not a manual hunt.

## Verification harness (local Postgres, no server setup needed)

```bash
psql -d postgres -qc "drop database if exists pos_test" -c "create database pos_test"
psql -d pos_test -q -f schema.sql
psql -d pos_test -f test.sql        # prints the checks
```

- Keep the invariant audit as a VIEW that returns zero rows, and make it filter only violations —
  a `case` inside a plain select emits a row per sale, so the first version counted the good sale as
  a violation.
- Assert rejections in `DO` blocks with `exception when unique_violation` / `check_violation` and
  `raise notice 'PASS: ...'`, so one file tests both the money math and the constraints.
- A seed file that opens `begin;` and never commits silently rolls back, and the failure surfaces as a
  confusing foreign-key error in the next file. Commit explicitly or leave seed files in autocommit.
- Back-date a rate lookup in the same run to prove why the line stores its own rate (`span @> date`).

Invariant set worth reusing on any money model: `sum(line.net) = header.subtotal - header.discount`,
`sum(line.tax) = header.tax`, `subtotal - discount + tax = total`, `sum(tender - change) = total`.

## Worked numbers he has seen (POS, unit 400, 3 for 1000)

| qty | groups | extended | discount | net |
|-----|--------|----------|----------|-----|
| 2 | 0 | 800 | 0 | 800 |
| 3 | 1 | 1200 | 200 | 1000 |
| 4 | 1 | 1600 | 200 | 1400 |
| 7 | 2 | 2800 | 400 | 2400 |

Refund, recompute rule: bought 3 paid 1000, return 1 → keeps 2 = 800 → refund 200. Bought 7 paid
2400, return 4 → keeps 3 = 1000 → refund 1400. Returning one unit of a completed group costs the
customer the discount, and that is the point to say out loud.

## Pitfalls

- Do not answer the expansion question with a new set of tables. Departments, services, and fees are
  rows/columns; only serialization and locations add structure.
- Do not offer a join table because the relationship "looks many-to-many". Check whether it carries
  attributes first.
- Do not paste a 100-line DDL and nothing else. He reads to find the decision, so lead with the four
  rules that carry the design and keep the DDL as evidence behind them.
- His typos carry the question ("how suport a discount", "if customer does do discount what hja[[ens",
  "only refund talk"). Answer the intent; do not ask him to re-type it.
