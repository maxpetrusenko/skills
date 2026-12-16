# NBIS/eApp event and spiritual-evidence reconstruction

Use when Max asks to populate clearance/government-form facts from festivals, retreats, church ceremonies, or domestic trips where the evidence is scattered across Desktop ledgers, Notion mirrors, Gmail/Apple Mail, and local notes.

## Pattern

1. Start with the local source-of-truth and unresolved-question files.
   - Prefer `~/Desktop/sf86_life_history_source_of_truth.md`, `~/Desktop/GovApplication/*`, and `~/Desktop/unresolved_questions.txt` when present.
   - Patch those files with new evidence/gaps before relying on chat history as the only record.

2. Separate ticket/order evidence from actual attendance.
   - A ticket confirmation proves access/purchase, not necessarily attendance.
   - Look for travel, rides, RFID/wristband/top-up activity, account follow-up, check-in, lodging, flight, or post-event messages before marking attendance high-confidence.
   - If there is contradictory evidence (e.g. ticket acquired then cancellation), keep the row as `REVIEW` with the contradiction stated; do not silently promote it to confirmed.

3. Search both Notion exports and local mail caches with event aliases.
   - Use official and informal names: `Luz Do Vegetal`, `UDV`, `hoasca`, `ayahuasca`, `Cura Session`, `Burning Man`, `BRC`, `Black Rock City`, `Reno`, `Electric Forest`, `Forest HQ`, `Lyte`, `Sunset Music Festival`, `SMF`, `Okeechobee`, `SXSW`, `ACL`.
   - For Apple Mail `.emlx`, parse message bodies/headers and retain stable identifiers or filenames in the evidence ledger.

4. Classify by form relevance.
   - Domestic festivals usually belong in domestic/activity/substance context, not foreign travel.
   - Spiritual/controlled-substance ceremonies may affect Section 23 even when domestic.
   - Foreign travel rows require country/date/purpose evidence; do not enter Notion-only planned event titles as travel without corroboration or Max confirmation.

5. Use boring, factual disclosure language.
   - Prefer the organization's own term when official evidence uses it, e.g. `hoasca` for Centro Espiritualista/Luz Do Vegetal communications.
   - Keep wording minimal: event/church name, location, date/date range, substance if directly requested, no current/future intent and compliance with federal law when relevant.
   - Avoid extra narrative about healing, coping, legality theories, sacrament arguments, or personal meaning unless the form asks and Max confirms.

6. Preserve unresolved factual questions explicitly.
   - If attendance or consumption is not proven, write a specific question in `~/Desktop/unresolved_questions.txt` instead of entering a guessed answer.
   - Phrase blockers as confirmable facts: `Did consumption actually occur on Oct 23–25, 2020, Apr 22, 2023, both, or neither?`

## Confidence labels

- `READY`: confirmed by multiple strong artifacts, or one direct authoritative artifact plus contextual support.
- `REVIEW`: plausible but has contradictions or only purchase/registration evidence.
- `HOLD`: marketing-only, planned-only, or no Max-specific evidence.

## Final handoff

Report the concise evidence ledger path, which source-of-truth files were updated, the confirmed rows, the review rows, and remaining confirmatory questions. Never claim the government form was submitted; stop before certification/submission unless Max gives explicit final authorization.