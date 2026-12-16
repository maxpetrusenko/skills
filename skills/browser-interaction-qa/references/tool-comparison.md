# Tool comparison

<!-- AUTOGEN:start -->

## Generated report

Read 14 result JSON file(s); only schema-valid files contribute measurements.

Synthetic sessions are synthetic. The report does not treat them as production-user behavior.

### Schema validation

No schema violations.

### Excluded from the averages

- browser_use/careful/compose: chars/seed (32, 42) differs from the careful/compose group (295, 42) — not comparable, excluded

### Capabilities

| Runner | real keystrokes? | per-char delay? | rollover? | mouse? | scroll? | screenshot? | trace? | replay? |
|---|---|---|---|---|---|---|---|---|
| browser_use | UNTESTED | NO | NO | DECLARED, UNMEASURED | DECLARED, UNMEASURED | UNTESTED | UNTESTED | NO |
| cdp | YES | YES | YES | YES | YES | YES | UNTESTED | NO |
| playwright | YES | YES | YES | YES | YES | YES | YES | NO |
| playwright_jslane | NO (measured) | YES | NO | YES | YES | YES | YES | NO |
| puppeteer | YES | YES | YES | YES | YES | YES | YES | NO |
| rrweb | YES | NO | NO | RECORDS ONLY | RECORDS ONLY | UNTESTED | YES | YES |
| selenium_actions | YES | COARSE | NO | YES | YES | YES | UNTESTED | NO |
| selenium_bidi | YES | YES | YES | YES | YES | YES | UNTESTED | NO |

`YES` means the result files back the claim (measured keydowns, trusted events, artifacts).
`DECLARED, UNMEASURED` means the runner is written to do it but no run exercised it. `COARSE` means
the driver batches key events through a W3C action chain. Nothing here is inferred from source text. `UNTESTED` means the available result files do not establish the capability.

### Measured results

| Runner | Profile | Mode | Target | Status | Exact match | Levenshtein | Achieved WPM | IKI mean ms | IKI SD ms | IKI p95 ms | Planned WPM | Sched vs actual ms | Keystrokes | Keystrokes/char | Trusted true | Trusted false | Paste | Wall s | Events |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| cdp | careful | compose | txt-area | ok | true | 0 | 36.05 | 271.47 | 137.39 | 654.6 | 50.49 | 4043.6 | 299 | 1.014 | 1497 | 0 | 0 | 98.197 | 1497 |
| cdp | rushed | compose | txt-area | ok | true | 0 | 51.3 | 161.48 | 112.19 | 396.0 | 89.32 | 4305.4 | 319 | 1.081 | 1547 | 0 | 0 | 69.006 | 1547 |
| playwright | careful | compose | txt-area | ok | true | 0 | 35.51 | 262.37 | 140.7 | 651.5 | 50.49 | 5535.4 | 302 | 1.023728813559322 | 1495 | 0 | 0 | 99.688 | 1495 |
| playwright | rushed | compose | txt-area | ok | true | 0 | 53.21 | 145.67 | 104.7 | 351.3 | 89.32 | 1831.5 | 322 | 1.0915254237288134 | 1545 | 0 | 0 | 66.532 | 1545 |
| playwright_jslane | careful | compose | txt-area | ok | true | 0 | 36.76 | 30421.7 | 0.0 | 30421.7 | 50.49 | 2157.1 | 2 | 0.006779661016949152 | 299 | 303 | 0 | 96.31 | 602 |
| playwright_jslane | careful | compose | txt-react | failed | false | 4 | 36.18 | 30400.5 | 0.0 | 30400.5 | 50.49 | 2371.2 | 2 | 0.006779661016949152 | 296 | 307 | 0 | 96.524 | 603 |
| puppeteer | careful | compose | txt-area | ok | true | 0 | 36.59 | 313.12 | 390.37 | 656.4 | 50.49 | 2606.3 | 306 | 1.0372881355932204 | 1507 | 0 | 0 | 96.759 | 1507 |
| puppeteer | rushed | compose | txt-area | ok | true | 0 | 52.55 | 204.35 | 419.99 | 394.2 | 89.32 | 2657.7 | 326 | 1.1050847457627118 | 1557 | 0 | 0 | 67.358 | 1557 |
| rrweb | careful | compose | txt-area | ok | true | 0 | 36.06 | 265.14 | 142.7 | 652.4 | 50.49 | 4008.3 | 306 | 1.037 | 1507 | 0 | 0 | 98.161 | 1507 |
| selenium_actions | careful | compose | txt-area | ok | true | 0 | 23.23 | 439.55 | 124.47 | 856.5 | 50.49 | 58223.3 | 299 | 1.014 | 1499 | 0 | 0 | 152.376 | 1499 |
| selenium_actions | rushed | compose | txt-area | ok | true | 0 | 28.89 | 324.2 | 110.61 | 606.2 | 89.32 | 57826.9 | 319 | 1.081 | 1549 | 0 | 0 | 122.527 | 1549 |
| selenium_bidi | careful | compose | txt-area | ok | true | 0 | 35.04 | 280.81 | 138.7 | 677.0 | 50.49 | 6881.4 | 299 | 1.014 | 1499 | 0 | 0 | 101.034 | 1499 |
| selenium_bidi | rushed | compose | txt-area | ok | true | 0 | 49.19 | 170.56 | 115.38 | 418.8 | 89.32 | 7269.0 | 319 | 1.081 | 1541 | 0 | 0 | 71.969 | 1541 |

### Weighted score

Scores use a 0–10 scale only where the result schema provides direct evidence. Weighted points are `score / 10 × weight`; `UNTESTED` criteria are excluded from the denominator. Totals: cdp: 69.45 of measured weight 70; playwright: 69.56 of measured weight 70; playwright_jslane: 47.26 of measured weight 70; puppeteer: 69.66 of measured weight 70; rrweb: 69.57 of measured weight 70; selenium_actions: 62.44 of measured weight 70; selenium_bidi: 69.07 of measured weight 70.

| Runner | Criterion | Weight | Score / 10 | Weighted points | Evidence |
|---|---|---:|---:|---:|---|
| cdp | reliability | 25 | 10 | 25 | ok count / runs |
| cdp | writing scenarios | 20 | 10 | 20 | exact-match rate |
| cdp | browser/UI compatibility | 15 | 10 | 15 | page event evidence |
| cdp | navigation+mouse | 10 | UNTESTED | UNTESTED | no navigation or mouse scenario in result files |
| cdp | agent integration | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| cdp | reproducibility | 10 | 9.45 | 9.45 | schedule fidelity, mean |drift| 5.5% of plan |
| cdp | maintenance | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| cdp | Total |  |  | 69.45 of measured weight 70 | UNTESTED criteria excluded |
| playwright | reliability | 25 | 10 | 25 | ok count / runs |
| playwright | writing scenarios | 20 | 10 | 20 | exact-match rate |
| playwright | browser/UI compatibility | 15 | 10 | 15 | page event evidence |
| playwright | navigation+mouse | 10 | UNTESTED | UNTESTED | no navigation or mouse scenario in result files |
| playwright | agent integration | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| playwright | reproducibility | 10 | 9.56 | 9.56 | schedule fidelity, mean |drift| 4.4% of plan |
| playwright | maintenance | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| playwright | Total |  |  | 69.56 of measured weight 70 | UNTESTED criteria excluded |
| playwright_jslane | reliability | 25 | 5 | 12.5 | ok count / runs |
| playwright_jslane | writing scenarios | 20 | 5 | 10 | exact-match rate |
| playwright_jslane | browser/UI compatibility | 15 | 10 | 15 | page event evidence |
| playwright_jslane | navigation+mouse | 10 | UNTESTED | UNTESTED | no navigation or mouse scenario in result files |
| playwright_jslane | agent integration | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| playwright_jslane | reproducibility | 10 | 9.76 | 9.76 | schedule fidelity, mean |drift| 2.4% of plan |
| playwright_jslane | maintenance | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| playwright_jslane | Total |  |  | 47.26 of measured weight 70 | UNTESTED criteria excluded |
| puppeteer | reliability | 25 | 10 | 25 | ok count / runs |
| puppeteer | writing scenarios | 20 | 10 | 20 | exact-match rate |
| puppeteer | browser/UI compatibility | 15 | 10 | 15 | page event evidence |
| puppeteer | navigation+mouse | 10 | UNTESTED | UNTESTED | no navigation or mouse scenario in result files |
| puppeteer | agent integration | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| puppeteer | reproducibility | 10 | 9.66 | 9.66 | schedule fidelity, mean |drift| 3.4% of plan |
| puppeteer | maintenance | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| puppeteer | Total |  |  | 69.66 of measured weight 70 | UNTESTED criteria excluded |
| rrweb | reliability | 25 | 10 | 25 | ok count / runs |
| rrweb | writing scenarios | 20 | 10 | 20 | exact-match rate |
| rrweb | browser/UI compatibility | 15 | 10 | 15 | page event evidence |
| rrweb | navigation+mouse | 10 | UNTESTED | UNTESTED | no navigation or mouse scenario in result files |
| rrweb | agent integration | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| rrweb | reproducibility | 10 | 9.57 | 9.57 | schedule fidelity, mean |drift| 4.3% of plan |
| rrweb | maintenance | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| rrweb | Total |  |  | 69.57 of measured weight 70 | UNTESTED criteria excluded |
| selenium_actions | reliability | 25 | 10 | 25 | ok count / runs |
| selenium_actions | writing scenarios | 20 | 10 | 20 | exact-match rate |
| selenium_actions | browser/UI compatibility | 15 | 10 | 15 | page event evidence |
| selenium_actions | navigation+mouse | 10 | UNTESTED | UNTESTED | no navigation or mouse scenario in result files |
| selenium_actions | agent integration | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| selenium_actions | reproducibility | 10 | 2.44 | 2.44 | schedule fidelity, mean |drift| 75.6% of plan |
| selenium_actions | maintenance | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| selenium_actions | Total |  |  | 62.44 of measured weight 70 | UNTESTED criteria excluded |
| selenium_bidi | reliability | 25 | 10 | 25 | ok count / runs |
| selenium_bidi | writing scenarios | 20 | 10 | 20 | exact-match rate |
| selenium_bidi | browser/UI compatibility | 15 | 10 | 15 | page event evidence |
| selenium_bidi | navigation+mouse | 10 | UNTESTED | UNTESTED | no navigation or mouse scenario in result files |
| selenium_bidi | agent integration | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| selenium_bidi | reproducibility | 10 | 9.07 | 9.07 | schedule fidelity, mean |drift| 9.3% of plan |
| selenium_bidi | maintenance | 10 | UNTESTED | UNTESTED | no direct result measure in schema |
| selenium_bidi | Total |  |  | 69.07 of measured weight 70 | UNTESTED criteria excluded |

### What the numbers mean

- Timing fidelity: `sched_vs_actual_ms` is measured wall time minus the planned duration; zero would mean the observed session matched its schedule.
- Event fidelity: IKI fields summarize keydown timing, and aggregate IKI fidelity is achieved IKI mean divided by planned IKI mean. Keydown and keyup counts are event counts; `isTrusted_true` and `isTrusted_false` report the browser event trust flag; `paste` reports paste events.
- Accuracy: `levenshtein` is the edit distance between expected and final text; `exact_match` is the corresponding boolean result.
- Overhead: `keystrokes_per_char` shows extra key activity relative to planned characters; `wall_s`, `steps`, `steps_per_s`, event counts, and keystrokes describe measured session cost. Blank fields mean the result did not provide that optional value.

<!-- AUTOGEN:end -->
