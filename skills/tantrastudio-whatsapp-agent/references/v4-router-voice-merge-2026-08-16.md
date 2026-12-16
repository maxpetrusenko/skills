# wa-cli-loop.sh v4 — Router + Voice/Multilang Merge (2026-08-16)

Status of the live 954-275-9666 agent script as of the END of the
2026-08-16 sessions (this file exists because the SKILL.md router section
still says "v3" — v4 is the deployed truth).

## The incident: deployed router got overwritten by concurrent sessions

- 02:11-02:20: v3 ROUTER deployed to mini `~/.hermes/scripts/wa-cli-loop.sh`
  (single-agent router per Max's directive).
- Later that same day OTHER sessions (multilang 02:36, terms 03:47, memory
  20:18, thread 20:19, audio 21:02, module 21:42) iterated ON TOP OF THE v2
  conversational flow + voice notes — they did NOT branch from v3, so the
  router logic silently vanished from the live file.
- Evidence it happened: `grep -c "Qualified lead" wa-cli-loop.sh` = 0 while
  `grep -c "whisper\|classify_audio"` = 6+. The loop still cycled clean
  (`poll: cycle done` every 60s) — a healthy-looking script that no longer
  implemented the agreed architecture. Max caught it: "convo not saved?
  gbrain?" — the brain page had the later sessions' entry but NOT the
  router design; that forced the re-merge.

## Durable rules this incident teaches

1. **After deploying to a SHARED live file (mini scripts, cron payloads),
   verify CONTENT markers, not just that the file exists / syntax passes.**
   `bash -n` + "cycle done" in the log proved nothing about which logic was
   live. Grep for your feature's unique marker the same day, or a later
   session will have replaced it.
2. **Save the design to brain/GBrain AT completion, not at end-of-day.**
   The user's "convo not saved?" was a real workflow miss: the brain page
   only carried the other sessions' entry until the router design was added
   ~18h later (commit c0a3081, then f2bf14d).
3. **Keep dated backups with clear version intent** — the v3 router survived
   as `wa-cli-loop.sh.bak3-20260816` (02:13) and `.bak-v2-20260816` (02:11);
   without those the merge back would have been from memory.

## v4 = the merge (deployed 22:08, verified cycling clean)

Base: current voice-notes script (v2 conversational + whisper STT +
multilang + wa_pipeline.py) with the v3 router re-inserted. The result:

- Router behavior (from v3): pending availability pings resolved before
  candidate scan; qualified-lead detection; gender/service rotation;
  PING → YES sends lead details / NO+timeout rotates (tried-set in PINGS
  row field 6) / exhausted escalates; unqualified = ack + website nudge.
- Voice/multilang kept (from later sessions): `[AUDIO]` → wacli media
  download → ffmpeg 16k wav → whisper-multi STT; language detect →
  qwen3 `think:false` EN translation for the gate/router; reply stays in
  client language when routed.
- Policy gate kept FIRST (deterministic Bali/Indonesian sends never route).
- Session-complete flag kept.
- Backup of pre-merge voice script: `wa-cli-loop.sh.bak-voicev2-20260816`.

Component tests that must pass after ANY loop change (run on the mini):
syntax (`bash -n`), roster JSON loads with 6 active,
`wa_pipeline.classify_audio` / `detect_language` / `policy_gate_both`,
qualified-detection marker+fallback, and rotation:
female → nina / male → cosmogeniy / couples → cosmogeniy (only `couples`
service holder). See SKILL.md "Test standard" section.

## Where things live

- Script: mini `~/.hermes/scripts/wa-cli-loop.sh` (v4)
- Roster v2: mini `~/.hermes/scripts/tantra-roster.json` — see
  `references/roster-notion-router-2026-08-16.md` for the Notion source,
  the child_database data_source_id pitfall, and the masked-number →
  wacli-jid matching trick (Eugene CosmoGeniy = 6282340938711@s.whatsapp.net).
- Ping state: mini `~/.hermes/evals/tantra-whatsapp/cli-pings-v1.txt`
- Liveness watchdog: `~/.hermes/scripts/wa-loop-liveness.sh` (cron */2,
  escalates to Telegram if loop log >240s stale)
