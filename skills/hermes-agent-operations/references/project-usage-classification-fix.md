# Project Usage Classification Fix — eApp Case Study

**Date:** 2026-06-08
**Symptom:** `review_later` bucket had 111M tokens (45 sessions) and `max_enablement` had 80M tokens (21 sessions), both dominated by "Filling eApp Form from Local Data #N" sessions. These were real work, not "review later" learning loops.

**Root cause:** The classification rules in `project_rules.json` had no rule matching government form work. Sessions fell through to the `default` bucket (`review_later`) or matched `max_enablement` via broad keywords like `writing` and `notes` in the user text.

**Fix:**
```json
{
  "name": "gov_forms",
  "pattern": "(?i)\\b(eapp|nbis|government form|school choice|broward county|fearless wallet|polkadot|staking|filling.*form)\\b",
  "project_key": "gov_forms",
  "project_name": "Government / Financial Forms",
  "purpose": "project",
  "axes": ["improves_max"]
}
```

This rule was placed BEFORE `max_enablement` in the rules array. Since rules are evaluated in order (first match wins), the `gov_forms` rule catches these sessions before they can match the broader `max_enablement` keywords.

**Verification:**
```
python3 ~/.hermes/scripts/project_usage_report.py --days 7 --label test-fix --json
```

**Result:**
| Bucket | Before | After |
|---|---|---|
| `gov_forms` (new) | — | 42 sessions, 157M tokens |
| `review_later` | 45 sessions, 111M | 21 sessions, 40M |
| `max_enablement` | 21 sessions, 80M | 3 sessions, 2.3M |

**Lesson:** When adding a new project category, place the rule BEFORE any broad-matching rules that might capture those sessions. Specific rules first, general rules last, `default` (`review_later`) as the final fallback.
