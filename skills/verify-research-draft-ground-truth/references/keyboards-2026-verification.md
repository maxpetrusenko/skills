# Worked Example: Keyboards Under $150 — Ground Truth Verification

**Session date:** 2026-08-05
**Draft:** STORM "Best budget mechanical keyboards under $150 in 2026"
**Output:** `VERIFIED-keyboards-2026.md`

## Draft's Ranked Picks (10 models)
| Rank | Model (draft) |
|------|---------------|
| 1 | Keychron V1 |
| 2 | Epomaker RT100 |
| 3 | Keychron V2 |
| 4 | Epomaker TH80 Pro |
| 5 | Keychron K8 Pro |
| 6 | Epomaker Alice80 |
| 7 | Keychron C3 Pro |
| 8 | Epomaker EK68 |
| 9 | Keychron Q0 |
| 10 | Epomaker GK68XS |

## Ground Truth Results

### Verified In-Stock
| Model | Price | Source |
|-------|-------|--------|
| Keychron V1 QMK | $44.99–$69.99 | keychron.com/products/keychron-v1-qmk-via-custom-mechanical-keyboard |
| Keychron K8 Max QMK | $71.24–$124.99 | keychron.com/products/keychron-k8-max-qmk-wireless-mechanical-keyboard |
| Keychron Q0 QMK | $59.99–$67.99 | keychron.com/products/keychron-q0-qmk-custom-number-pad |
| Epomaker HE68 Lite | $49.99 | epomaker.com/products/epomaker-he68-lite |

### Disqualified
| Model | Reason | Status |
|-------|--------|--------|
| Epomaker RT100 | Page has no price data | DISCONTINUED |
| Keychron V2 | 301 redirect to root on some paths | AVAILABILITY UNCLEAR |
| Epomaker TH80 Pro | HTTP 404 | DISCONTINUED |
| Keychron K8 Pro | HTTP 404 → root | DISCONTINUED |
| Epomaker Alice80 | HTTP 404 | DISCONTINUED |
| Keychron C3 Pro | HTTP 404 | DISCONTINUED |
| Epomaker EK68 | HTTP 404 | DISCONTINUED |
| Epomaker GK68XS | HTTP 404 | DISCONTINUED |
| Epomaker RT100 Pro | Available $115.99 but OOS (5 indicators) | OUT OF STOCK |
| Epomaker TH80 V2 Pro | Available $77.99 but OOS (5 indicators) | OUT OF STOCK |

## Key Techniques

**Shopify discontinuation signals:**
- HTTP 301 → root = discontinued (K8 Pro, V2)
- HTTP 200 + `<title>404 Not Found</title>` = page deleted (Alice80, EK68, GK68XS)
- HTTP 200 + no `"price":"..."` JSON-LD = effectively discontinued (RT100 original)

**Stock detection:** Count `add-to-cart` on page. ≥1 = in stock. Do NOT rely on "sold out" text alone — it's in CSS vars regardless of state.

**Scrapling parsing:** Double-parse: `json.loads(outer)` → `json.loads(outer['result'])` → `''.join(item['content'])`.

## Quality: Draft 3/10, Verified 8/10
