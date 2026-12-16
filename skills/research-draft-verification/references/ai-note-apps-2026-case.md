# AI Note-Taking Apps 2026 — Verification Case Study

**Draft:** `Best_AI_note-taking_apps_in_2026:_features,_pricing,_comparison/storm_gen_article.txt`
**Verification date:** 2026-08-05

## Entities in Draft

| Entity | Draft Treatment | Verified Status |
|--------|----------------|-----------------|
| Otter.ai | Ranked #1, Pro $16.99/mo | ✅ Alive — Pro Annual $6.67/mo ($79.99/yr), Pro Monthly $13.59 |
| Notion AI | Ranked #2, AI add-on $10/mo extra | ⚠️ Alive but structure wrong — AI included in all paid plans; no separate add-on. Business $20/user/mo |
| Fireflies.ai | Ranked #3, Pro $18/seat/mo | ✅ Alive — Pro $10/seat/mo (annual), Business $19, Enterprise $39 |
| AudioPen | Ranked #4, Free 3 min/day, Pro $9/mo | ✅ Alive — Free 15 min/recording, Pro $9/mo |
| Mem | Ranked #5, Free 5MB, Pro $14.99/mo | ❌ DISQUALIFIED — getmem.ai HTTP 404; mem.ai login wall only |
| Microsoft OneNote + Copilot | Mentioned in pricing table | ✅ Alive — M365 Personal $9.99/mo includes OneNote + Copilot |
| Evernote | In pricing table, Professional $14.99/mo | ⚠️ Alive — Starter $8.25/mo, Advanced $20.83/mo. No "Professional" plan |
| Obsidian | Mentioned | ✅ Alive — Core free, Sync $4/mo, community AI plugins free |
| Google Keep | Mentioned | ✅ Alive — Free, basic transcription only |
| Slack AI | Mentioned | ✅ Alive — $10/user/mo add-on to Business+ plan |

## Key Errors Found

### Price Errors
- **Otter.ai**: Draft $16.99/mo → actual $6.67/mo annual (58% overestimate)
- **Fireflies.ai**: Draft $18/seat → actual $10/seat (44% overestimate)
- **Notion AI**: Draft described a $10/mo add-on that no longer exists. AI is bundled in all paid plans
- **AudioPen free tier**: Draft 3 min/day → actual 15 min/recording (5× more generous)

### Structural Errors
- **Mem**: Login wall (mem.ai) is not proof of life. No public pricing or product pages reachable.
  - `getmem.ai` → HTTP 404
  - `mem.ai` → HTTP 200, login wall only, no public content
  - Draft's $14.99/mo price is unverifiable and product viability is uncertain

## Pricing Page URLs (verified 2026-08-05)

| App | URL |
|-----|-----|
| Otter.ai | https://otter.ai/pricing |
| Notion | https://www.notion.com/pricing |
| Fireflies.ai | https://fireflies.ai/pricing |
| AudioPen | https://www.audiopen.ai (pricing linked from nav) |
| Evernote | https://evernote.com/compare-plans |
| Obsidian | https://obsidian.md (Sync: $4/mo annual) |

## Mem — Disqualification Evidence

```
$ curl -s -o /dev/null -w "%{http_code}" https://getmem.ai/pricing
404

$ curl -s -o /dev/null -w "%{http_code}" https://mem.ai
200 (login wall — no public content accessible)
```

## Draft Quality Score
- Raw draft: 5/10
- Verified result: 7/10 (4 of 5 ranked apps verified with corrected prices)
