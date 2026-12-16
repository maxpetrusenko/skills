# Tantra Studio WA Router Roster — Notion Source + jid Matching (2026-08-16)

## Why this file exists

Max: "we have cosomegine the another eugenii, than e have more contacts in
notion for tantra. can use those. we dont work with hergiy yet." This
session rebuilt `~/.hermes/scripts/tantra-roster.json` (mini) from Notion
as the source of truth instead of wacli-thread guesses. The v1 roster (from
the earlier router build) listed Georgiy as an active male — WRONG per Max.
The v2 roster drops Georgiy entirely and adds the Notion contacts.

## Roster v2 (deployed 2026-08-16, verified on mini)

ACTIVE (router will ping them):
| id | name | gender | jid | notes |
|---|---|---|---|---|
| nina | Nina Volynchuk | female | 79147914828@s.whatsapp.net | Notion Team DB + wacli-verified |
| elena | Elena Ustimenko | female | 79203437024@s.whatsapp.net | Notion Contacts 7-920-343-70-24, TG @ustimenko_elena |
| olga | Olga | female | 380937744677@s.whatsapp.net | Notion Contacts (eng+russ), TG @olgavedin; jid from owner thread +38 093 774 46 77 |
| solarah | Solara / Solarah | female | 6282342455752@s.whatsapp.net | Notion Team DB (Solara) + wacli-verified |
| clara | Clara | female | 34646434622@s.whatsapp.net | wacli-verified (referred by Solarah) |
| cosmogeniy | Eugene CosmoGeniy | male | 6282340938711@s.whatsapp.net | Notion Eugene page (masked +628****8711) → matched wacli thread |

INACTIVE (present in roster, active:false — need Max go or a number):
- Susanna Beatrice (Sweden, 46760262080) — activate for Europe/global-referral leads
- Shiva - David Assael (Indonesia, 6282144300280)
- Leon (Notion Contacts teacher, NO number listed)
- Ela (Notion Team DB, NO phone)

NOT in roster: **Georgiy** (6282341004050@s.whatsapp.net — "BALI BLISS | Prem Vajra" chat) — Max: "we dont work with hergiy yet".

## Notion extraction recipe (worked 2026-08-16)

1. Search: `POST /v1/search {"query":"tantra"}` → `Tantra Studio` page id `2e2272b5-6797-8003-9144-ddf5fdb3bf81`.
2. Page children: `GET /v1/blocks/{page}/children` → child_page **Contacts** (id `2e2272b5-6797-80ac-b18f-c4a3d16bb1af`) and child_database **Team** (block id `304272b5-6797-8019-9ea9-ffb070834fb7`).
3. **PITFALL — child_database BLOCK id ≠ queryable data_source id.** Querying `/v1/data_sources/{block_id}/query` returns 404 `object_not_found` even though the page is readable. The real data_source id is on the row pages' `parent.data_source_id` — read any row page (e.g. `GET /v1/pages/304272b5-6797-800f-a514-c0c567806f0f`) and take `parent.data_source_id` (`304272b5-6797-8087-bb7f-000b9c598239`). That id queries fine.
4. Query: `POST /v1/data_sources/{real_id}/query` → 8 rows: @olgavedin tg, @ustimenko_elena tg, Susanna Beatrice (46760262080), Ela, Shiva - David Assael (6282144300280), Eugene, Solara, Nina (79147914828).
5. Contacts page children (plain blocks): Ubud Tantrics / teachers: Leon, Elena (ubud, rus, eng low lvl) 7-920-343-70-24, Olga (ubud, eng russ).

## The masked-number → jid matching trick

Notion stores Eugene's phone as literal masked text `+628****8711` (masked AT ENTRY — the API returns it verbatim, it is NOT an API redaction). To find his real WhatsApp jid:
- The masked part is only the middle 4 digits (`628****8711` → 628XXXXXXXX8711 = an Indonesian number).
- Query the wacli DB for chats matching the unmasked prefix+suffix:
  `select chat_jid from messages where chat_jid like '628%8711%' group by chat_jid;`
- Only one hit: `6282340938711@s.whatsapp.net` (10 msgs, Russian tantra-practitioner convo with Max — "Привет. Это Макс" / session reporting). Confirmed identity by content + the number pattern.

General rule: when Notion has a masked phone and you have a WhatsApp store, match on `prefix% + masked-suffix` in the store — one unambiguous hit usually falls out.

## Router behavior notes (v3, 2026-08-16)

- Router reads the roster each cycle from `~/.hermes/scripts/tantra-roster.json` (mini). No restart needed on roster edit — cron picks it up next tick.
- Active = `active:true` AND non-empty `jid`. Practitioners without a jid are skipped silently.
- Rotation: lowest `rotation.matchCount`, tie-break earliest `lastMatchedAt`. On ping NO/timeout → next in tried-set order; exhausted → Telegram escalate.
- Male-preference leads route to cosmogeniy (only active male); couples → cosmogeniy (only one with `couples` service); female → fair round-robin across the 5 females.
- The concierge (website) feeds the router via wa.me prefilled "Qualified lead from tantrastudio.app — ..." messages (commit `0ebf21c`).
