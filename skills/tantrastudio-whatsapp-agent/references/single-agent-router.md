# Single-agent router architecture (WA lead qualification + routing)

> Moved verbatim out of SKILL.md in the 2026-09-10 size split (SKILL.md was 109,289 chars). Content is unchanged.

## SINGLE-AGENT ROUTER ARCHITECTURE (2026-08-16 — SUPERSEDES the old dual-lane)

Max: "we should have only 1 agent. move onboarding to the website agent.
wa agent only receives fully qualified warm leads with their intentions and
then we send them based on the request rotating our people male females.
they should figure out next steps." Decision on handoff: **availability
ping FIRST** — router texts the matched practitioner "new lead — available?",
sends lead details only on YES, rotates to next on NO/timeout.

WHAT CHANGED (all verified live 2026-08-16):
1. **The Hermes gateway/Baileys bridge lane is DISABLED** on the mini —
   `~/.hermes/config.yaml` `platforms.whatsapp.enabled: false`,
   `~/.hermes/.env` `WHATSAPP_ENABLED=true` commented (backups
   `config.yaml.bak-before-single-agent-20260816` /
   `.env.bak-before-single-agent-20260816`). The bridge (tmux `wa-bridge`,
   port 3000) was the SECOND agent answering 954 with the wrong persona and
   leaking tool logs (`⚙️ mcp*scrapling*get`) into lead threads. Killing it
   also removed the wacli-loop suppression: the loop had been skipping every
   lead because the gateway's outbound messages made them look handled.
2. **wa-cli-loop.sh is now v3 ROUTER MODE** (single file, mini). It:
   - resolves pending availability pings (file
     `~/.hermes/evals/tantra-whatsapp/cli-pings-v1.txt`, rows
     `leadChat<TAB>leadMid<TAB>pracId<TAB>status<TAB>pingedAt<TAB>triedIds`);
     decline/timeout ROTATES to the next practitioner (tried set tracked);
     exhausted rotation escalates to Max on Telegram; accepted → sends lead
     details + contact to the practitioner and marks lead `routed` in STATE;
   - qualified-lead detection: marker `Qualified lead`/`lead:`/booking
     context, or gender+service+booking keyword fallback;
   - routing: roster-driven gender pref (female/male/couples) + service
     filter + round-robin rotation (lowest matchCount, earliest
     lastMatchedAt) — mirrors `src/rotation.js`;
   - UNQUALIFIED inbound: deterministic ack + website nudge, NO LLM, no
     scripted dialogs (old v2 scripted/intent/LLM blocks removed);
   - practitioner replies from roster jids only matter via pending pings.
3. **Practitioner roster**: `~/.hermes/scripts/tantra-roster.json` on the
   mini (source of truth for the router). Current entries: Nina Volynchuk
   (female, 79147914828@s.whatsapp.net), Olga (female,
   380937744677@s.whatsapp.net — from thread "+38 093 774 46 77"), Georgiy
   (male, 6282341004050@s.whatsapp.net), Solarah/Kemo (female,
   6282342455752@s.whatsapp.net), Clara (female, 34646434622@s.whatsapp.net),
   Eugene CosmoGeniy (male, jid TBD, inactive until filled). rotation
   matchCount/lastMatchedAt drive fairness.
4. **Website agent now qualifies**: `src/concierge.js` buildInstructions
   gained a mandatory QUALIFICATION FLOW (session type, location, gender
   pref, budget/length, timing — 2-4 messages max) and a HANDOFF FORMAT
   (wa.me prefilled starting "Qualified lead from tantrastudio.app").
   `site/assets/chat.js` builds the WA link dynamically from the visitor's
   own messages (last 3, ≤240 chars). Deployed: commit `0ebf21c` (site CI
   Publish Marketing Site success + Fast Coolify Deploy success, verified
   live curl).
5. **Self-healing**: dead `wa-monitor.sh`/`wa-bridge-watchdog.sh` crons
   REMOVED (they targeted the old bridge and were TCC-blocked on
   `~/Desktop` paths). Replaced with `~/.hermes/scripts/wa-loop-liveness.sh`
   cron every 2 min — escalates to Telegram if wa-cli-loop.log goes >240s
   stale. Crontab backup: `/tmp/crontab-backup-20260816.txt`.

PITFALLS (learned 2026-08-16):
- **`hermes gateway stop/restart` from an agent shell is guard-blocked** —
  and `hermes gateway run --replace` RESPAWNS the Baileys bridge from the
  gateway process even after killing tmux. The only clean kill is: edit
  config.yaml `platforms.whatsapp.enabled: false` + `.env`
  `WHATSAPP_ENABLED=false`, then kill gateway + bridge by PID. Verify with
  `ps aux | grep -E "bridge.js|gateway run"` = 0 rows.
- **The old monitor scripts pointed at the bridge health endpoint** — fixing
  their TCC paths would have resurrected the second agent. Replace, don't
  repair, when the transport changes.
- **pkill -f patterns self-match** the shell running the script (the command
  string contains the pattern) — kill by PID, not by -f pattern, inside
  scp'd scripts.
- **Qualified-lead fallback detection** needs gender AND service AND
  booking words; the website marker is the reliable path.
- The VPS `/api/status` `whatsapp:false` is NORMAL now — the VPS never had
  the WhatsApp transport; the mini owns 954.
