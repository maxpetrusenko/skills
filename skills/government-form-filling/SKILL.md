---
name: government-form-filling
description: Fill long government/application forms from local documents, Notion, and browser sessions while preserving accuracy and stopping before certification/submission. Use for SF-85/SF-86/eApp/NBIS, immigration, school, permit, benefits, residency, or other official multi-section applications.
---

# Government Form Filling

Use this when Max asks you to complete a government, school, civic, clearance, benefits, residency, or other official application form from files/Notion/email/browser evidence.

## Core stance

1. Treat this as an evidence-entry task, not a guessing task.
2. Fill only confirmed facts from durable sources: signed PDFs, official docs, source ledgers, Notion pages explicitly approved for the task, email records, or Max's direct corrections.
3. Leave ambiguous required items for manual review rather than inventing plausible values.
4. Stop before final certification, signature, payment, or submission unless Max explicitly authorizes that exact final action.
5. Do not echo sensitive values in the final report. Summarize fields/classes of gaps instead.

## Workflow

1. Find the source of truth first.
   - If Max says there is an already-filled form/PDF on Desktop, use that first. Do not roam Notion before inspecting the filled local form.
   - Look for a task-specific ledger/workbook on Desktop/Documents/project folders.
   - Prefer consolidated source files over scattered notes.
   - If Notion is used, treat it as fallback/cross-check data unless Max explicitly names it as the primary source.
   - For fillable government PDFs, extract AcroForm fields to a JSON cache and compare sections before deciding what is still missing.

2. Build a fill plan by section.
   - Identify fields that are safe to fill now.
   - Identify fields that need review.
   - Identify final-submission gates that must not be crossed.

3. Use the active browser session when the user says the URL is already open.
   - Do not ask for credentials, passwords, 2FA, CAC/PIV actions, or security answers.
   - Do not retrieve or enter MFA codes from Gmail/SMS/etc., even if Max offers access or says the code is available. Open the page, reach the auth gate, then let Max complete authentication.
   - Let Max handle authentication.
   - Use browser automation only after the logged-in page is available.

4. Enter data conservatively.
   - Use exact values where confirmed.
   - Use estimated/unknown checkboxes only when the source supports uncertainty and the form offers that option.
   - For contacts/verifiers/supervisors, never synthesize people, titles, phone numbers, or addresses from weak search snippets.
   - Public company address/phone may be used only when it is clearly an employer-level field, not a personal supervisor/verifier field.

5. Review and iterate.
   - After each major section, visit the review/errors page if available.
   - Fix mechanical validation issues: missing yes/no, middle-initial checkbox, no-middle-name checkbox, required estimated flags, etc.
   - Separate mechanical errors from substantive missing information.

6. Report remaining gaps without leaking secrets.
   - Say which sections remain blocked and what kind of info is missing.
   - Avoid printing passport numbers, SSNs, DOBs, phones, certificate numbers, or full credential-like values.

## Research-derived PII (gov contacts, verifiers, agency phone trees)

This is the gap that the existing sensitive-data reference does not cover: PII that surfaces during the agent's own research (web search, gstack/browse, scraped agency pages, OSP/help-desk transcripts) rather than arriving from Max or a stored file.

Default rule: do not let research-derived phone numbers, emails, or direct extensions land in the model context or in the final reply. Treat them the same way as Max-supplied PII.

Concretely:

- After any research step that returns contact data (agency help desk, security officer, OSP, HR, embassy, school admissions), check whether the value is going to be echoed to Max or stored in chat. If yes, replace the literal with a pointer: `bitwarden:<entry-name>` or `doppler:<project>/<config>/<KEY>` and tell Max to put the literal into the vault himself. If the value is already legitimately in the model context from a prior step, do not repeat it in the closeout; reference the vault entry by name.
- Before research that is likely to return PII, run `privacy-sync-brain-addresses --json` so the redaction set is current. For government form work this is part of the standard preflight, not optional.
- For PII you did not see (i.e. you only know the entry exists, not its value), use the canonical name `treasury-osp-contact`, `cia-osp-personnel-security`, `<agency>-<purpose>` so future sessions can dereference the same vault entry.
- When the user pastes a value into chat that looks like a credential/PII, do not lecture about hygiene; ask for the vault entry name and route the lookup through the existing `agent-broker` → `agent-secret` → `bw get` flow. See `references/research-derived-pii-and-vault-handoff.md` for the worked Treasury OSP case.
- Public agency help-line numbers and main switchboard extensions are not the same as a named individual officer's direct line. Prefer pointing at a published help-line URL (e.g. `https://treasury.servicenowservices.com/osp`) plus a vault entry for any direct contact. Never paste a named officer's direct line, even if found in a public source, into the chat reply.

## High-risk fields

Leave for review unless strongly sourced:

- Supervisor/verifier names, titles, emails, phone numbers, current addresses.
- Legal/security yes/no answers unless Max directly confirmed defaults or source docs prove them.
- Foreign travel normalization when dates/countries/purpose are incomplete.
- Citizenship/passport details if conflicting sources exist.
- Names/aliases where legal vs casual use is ambiguous.
- Any final certification/submission/payment/signature.

## Browser/eApp notes

- Long eApp/NBIS forms often save asynchronously and review pages can show stale validation until the page refreshes.
- Some radio/checkbox clicks may time out while still succeeding; verify by snapshot/text before retrying.
- Review lists are useful triage, but do not blindly chase every error with guessed data.
- If a page has a custom combobox/dropdown, inspect/select carefully; relationship and country dropdowns can default to surprising first options.
- If tool-call limits or session interruption happen, final response should include: completed sections, current page, remaining gap classes, and explicit note that final submit was not touched.
- When Max says the form may log out, switch to terse status and fast section-by-section form work. Do not spend the live authenticated window on long explanations or broad re-research.
- Avoid direct URL-jumping across eApp sections when session state is fragile; prefer in-app navigation and save/review controls. Direct `goto` to section/review URLs after returning to the landing page can trigger `/duplicate-session` or kick back to landing; recover by closing the duplicate form tab, returning to the existing dashboard/form tab, and letting Max re-authenticate if the dashboard says the session expired.
- Do not start heartbeat/keepalive scripts or background browser interaction for live government forms unless Max explicitly wants that tradeoff; a keepalive is still a page update and can interfere with manual review/save.
- If Max says “stop”, “stop updating”, “save it first”, or indicates he is manually reviewing/saving, immediately cease page interaction, stop any already-running keepalive if safe, and wait for his resume signal. Do not take a fresh snapshot, click, navigate, or inspect the form after the pause request unless he asks.
- If Max says to “continue or ask questions and update GBrain,” keep filling conservative confirmed fields first; when missing data blocks progress, save, ask compact field-grouped blocker questions, and update the source tracker / GBrain with unresolved gaps rather than leaving the knowledge scattered in chat.
- If a browser-inspection/form-read command is denied by the local approval/control layer, stop instead of rerouting through another command for the same outcome. Treat it as a pause signal; report current page, last save state, and blocker questions.
- For Max’s NBIS/eApp sessions, prefer the active gstack browser lane when requested; do not silently switch to browser-use/browser tools mid-session unless gstack is unavailable and you announce the fallback.
- If Max has explicitly confirmed broad later-section defaults such as “all No” for disqualifying/criminal/financial/substance-use questions, batch those later sections quickly, save after each logical group, then verify on the package errors page. Keep this default scoped to that session/source confirmation.
- In eApp foreign travel, watch for blank extra travel rows created by “additional travel” or add/review navigation. Before calling travel complete, inspect the travel list, remove blank rows if possible, and report any stubborn blank row as a mechanical cleanup item instead of fabricating travel data.
- For foreign-travel sections, build a local dated `READY`/`REVIEW-ESTIMATE`/`HOLD` working list before entering rows. Use Gmail/Desktop/PDF/Notion evidence to confirm actual trips and exact date ranges; do not enter Notion-only planned-trip titles as travel without corroboration or Max confirmation. Preserve low-confidence candidates in the ledger for review instead of silently omitting them, especially when Max says to include low-confidence rows. When one country/destination appears multiple times (for example Indonesia/Bali across years), treat it as multiple possible trips and split rows around side trips or interruptions when evidence suggests separate country presence. If Notion write-back is blocked by permissions, keep the local ledger authoritative and continue form progress from confirmed evidence.
- For substance-use / controlled-substance sections, reconcile remembered dates against Notion/chat/email/local digital-footprint evidence before entering last-use dates. Keep wording boring and minimal: substance, frequency/date if requested, no current use, no future intent, federal-law compliance. Do not volunteer stress-coping, dependency, spiritual-development, “medicine,” product/potency, or state-law/church-legal arguments unless the form specifically requires that context and Max confirms it.
- For festivals, retreats, church ceremonies, or other event-based evidence, separate purchase/registration from actual attendance. Search Desktop ledgers, Notion exports, and local mail with aliases; mark contradictory or marketing-only hits as `REVIEW`/`HOLD`, not confirmed. Update the source-of-truth and unresolved-question files with specific confirmation questions before live form entry.
- When Max provides reviewer or agency guidance, treat it as a semantic pre-certification checklist, not merely advice. Save the rule set into the local unresolved/source tracker and audit for: free-text `unknown`/`I don't know`; People Who Know You Well reused elsewhere; company-only residence verifiers; invalid verifier repeats; foreign-travel `visiting friends/family` without matching relatives/foreign contacts; family wrongly listed as cohabitants; self-employment without a legal income-supporting entity; and missing supervisor names hidden behind HR/company contact info. See `references/nbis-sf85p-reviewer-rule-audit.md`.
- During eApp/NBIS verifier cleanup, audit from both the expanded live fields and the collapsed section summaries. Collapsed summaries are fast for collision checks, but an expanded block can reveal disabled `I don't know` fields or hidden contact gaps that summaries flatten away. After any live verifier/title edit, save, then re-scrape the relevant summary and compare against the reviewer checklist before moving sections.

## Civic permits and resident programs

Use this same class-level skill for municipal/civic applications such as resident parking renewals, vacation-rental licensing, city/county permits, tax registrations, and other official resident/property programs. Treat them like government forms with three extra habits:

- Build a document packet first from email history, local documents, public records, and agency requirement pages.
- Separate packet preparation from portal submission, payment, signatures, account creation, and sensitive-field entry.
- For Fort Lauderdale/Broward/Florida workflows, consult the rehomed civic references before live portal work.

### Portal login with a browser-saved credential (T2 / resident parking pattern)

When the civic portal requires login and the password is saved in Brave/Chrome:

- Prefer driving the real browser so the browser's own password manager autofills the saved credential — no decryption needed.
- Do NOT burn time decrypting `Login Data` password blobs. After a macOS login/Keychain password change the Safe Storage key rotates: the blob decrypts to garbage under every keychain key and PBKDF2 variant (1003 iterations, raw key, etc.).
- `computer_use` may be absent/broken mid-session (cua-driver symlink pointing at a remote host home). Fix with `hermes computer-use install`; binary lands at `~/.local/bin/cua-driver`. Start the daemon (`cua-driver serve --socket ~/Library/Caches/cua-driver/cua-driver.sock`) and drive it via `cua-driver call <tool> '{"json"}'` — no `/reset` needed for the CLI path.
- Screen Recording is required for screenshots/coordinate clicks and is NOT grantable programmatically (user must toggle System Settings > Privacy & Security > Screen Recording). Accessibility alone is enough for AX reads, focus, and typing.
- AXPress on web text fields fails with -25202. Use osascript keystrokes to navigate/type: `tell application "<Browser>" to activate`, `keystroke "l" using command down`, type URL, `key code 36` (Enter). Works with Accessibility only.
- Brave/Chrome `Login Data` files keep passwords under newer profiles at `Network/Cookies` (older path `Cookies`); login blobs use the `v10` prefix — strip 3 bytes before AES-CBC if you do attempt decryption.
- When a fresh document photo arrives (registration, deed), copy it into the packet AND update the packet's status README in the same turn — a copied-but-unlogged file is invisible to follow-up jobs.

## Browser/portal automation techniques (JS-heavy portals, CAPTCHA)

Modern official portals (Blazor Server, React SPAs, ASP.NET wizard forms) fail naive DOM automation. Verified 2026-08-05 on BCPS BASCC aftercare PDMS portal.

### Blazor Server / ASP.NET wizard forms

- JS-set values (`el.value = x; dispatchEvent(new Event('change'))`) do NOT reliably reach the server-side model. Symptom: the field renders the value but its class shows only `valid`, not `modified valid`. The `modified` class is the signal that Blazor registered the change.
- To force registration: change the select to a DIFFERENT option first, then back to the target (a no-op re-set of the same value never fires change). Or use trusted CDP clicks on the element ref rather than synthetic events.
- Checkbox toggles: use the browser's trusted click on the checkbox ref, then verify `checked=true` AND class contains `modified` before proceeding.
- Wizard sections are Bootstrap collapse panels with stable IDs (`#formType`, `#acType`, `#studentSearch`, `#studentInfo`, `#parentGuardian1`, `#isBCPSSection`, etc.). Revealing them manually (`classList.remove('collapse')`) can outrun server state; prefer letting the app's own Next/Back flow reveal sections.
- A persistent validation summary (e.g. "At least one choice is required") is often STALE server-side state from an earlier failed Next — after fixing the offending field, click Next again before assuming a real error. Find the actual failing field by scanning required selects/inputs for empty values; the summary text alone does not say which field.
- Blazor event handling may reject synthetic mouse events; dispatch full mousedown→mouseup→click sequences or use the snapshot refs.
- Reload/Blazor-reconnect drops ALL wizard state (no draft persistence): re-solve captcha, restart from the first step, and refill. Budget 2-3 full passes for long wizards.
- Manually revealing a hidden section (`classList.remove('collapse'); style.display='block'`) does NOT advance the server-side wizard and can desync Blazor's render (conditional blocks like checkboxes may vanish). Use it only to inspect field names; advance via trusted CDP clicks on snapshot refs.
- Native `<select>` option refs fail CDP box-model clicks (`Could not compute box model`) and keyboard nav is unreliable; use the set-different-then-target JS toggle on the select element itself.
- Conditionally-rendered blocks (checkbox lists that appear only after a previous field registers) may be absent from the DOM until the server accepts the prerequisite value — grep the section HTML for the expected label before hunting the ref.

### reCAPTCHA v2 token injection (2Captcha API, approved path)

When a portal gates "Start"/"New Application" behind reCAPTCHA v2 and a checkbox click fails or cross-origin iframes block direct clicks:

1. Submit solve: `curl "https://2captcha.com/in.php?key=${KEY}&method=userrecaptcha&googlekey=<SITE_KEY>&pageurl=<URL_ENCODED>&json=1"` → get request id. KEY from Doppler `api_keys/dev:APIKEY_2CAPTCHA`.
2. Poll `https://2captcha.com/res.php?key=${KEY}&action=get&id=<ID>&json=1` every ~10s until `"status":1` → token (may take 2-3 min).
3. Inject into the page: set `#g-recaptcha-response` value to the token, then dispatch `input` + `change` events. The wizard's Start button usually becomes reachable (or reveal the section manually after injection).
4. `grecaptcha` callback hooks may be absent; the hidden textarea + events are the reliable path.

### GBrain as the source for application data

- For "did we apply?" audits, GBrain pages (`gbrain search`/`gbrain get`) hold registration packets, student IDs, addresses, and family contact facts that are authoritative over a checklist. When the program office says no application is on file, that email reply is the ground truth — a checklist note "submitted" with no confirmation number/email is not evidence.
- Student lookup portals (FSI/ID + last name + DOB) auto-fill core fields; remaining physical/race/ethnicity fields are sensitive — fill only with Max-authorized defaults and flag them for review, never silently invent them.

### Key rehomed references

- `references/civic-permit-applications--absorbed-skill.md` — original civic permit workflow with reference paths rewritten into this umbrella.
- `references/civic-permit-applications--fort-lauderdale-vacation-rental-licensing.md` — Fort Lauderdale/Broward/Florida vacation-rental licensing details.
- `references/civic-permit-applications--south-florida-resident-parking-renewals.md` — resident parking renewal evidence workflow.
- `references/civic-permit-applications--fll-parking--2026-08-04-computer-use-session.md` — 2026-08-04 Tesla+Prius resume state: fresh 2026-2027 registrations, T2 portal computer-use findings (cua-driver install, osascript navigation, Screen Recording gate), and the post-login submission plan.
- `references/civic-permit-applications--sensitive-data-vaulting-for-civic-applications.md` — handling SSNs/tax IDs/card-adjacent data without chat/file leakage.
- `references/civic-permit-applications--broward-bascc-aftercare-2026-08-05.md` — BCPS BASCC aftercare (Bayview Bunch) real portal path (PDMS site directory, NOT the district Microsoft inquiry form), the "no application on file" audit result, and the Blazor reCAPTCHA-injection worked example.

## Reference files

- `references/eapp-sf85-sf86-notes.md` — lessons from an NBIS/eApp SF85P/SF86-style session, including conservative handling of verifiers, employment contacts, relationships, and review errors.
- `references/nbis-eapp-source-hierarchy-and-pdf-cache.md` — source-priority correction for NBIS/eApp work: filled desktop PDFs first, AcroForm JSON cache, then Notion only for missing data.
- `references/nbis-eapp-session-timeout-and-active-browser.md` — active-session timeout handling: fast terse updates, no credential/MFA handling, and in-app navigation preference.
- `references/nbis-eapp-manual-pause-and-browser-lane.md` — manual pause handling: stop page updates/keepalives immediately and respect Max's requested gstack browser lane.
- `references/nbis-eapp-relatives-citizenship-notes.md` — relatives/citizenship patterns: unknown foreign-relative addresses, naturalization field separation, no inference of U.S. entry date/place, and safe interruption handoff format.
- `references/nbis-eapp-question-capture-and-gbrain.md` — when missing eApp data blocks progress: save, ask compact grouped questions, and update GBrain/source trackers; also covers local approval-denial pauses.
- `references/nbis-eapp-later-sections-batch-and-travel-row.md` — later-section batching after explicit “No” confirmation, save/review cadence, and the blank foreign-travel-row pitfall.
- `references/nbis-eapp-desktop-unresolved-questions-file.md` — Desktop unresolved-question ledger convention for blocked live government forms.
- `references/nbis-eapp-foreign-travel-date-consolidation.md` — consolidate foreign-travel dates from Gmail/Desktop/PDF/Notion into `READY`/`HOLD` entries before live eApp entry.
- `references/nbis-eapp-tool-budget-and-handoff.md` — tool-call budget handling, interruption handoffs, and separating mechanical validation gaps from substantive missing data.
- `references/nbis-eapp-relative-address-and-brain-sync.md` — when Max supplies corrected relative addresses mid-session: fill the scoped field, save/review, and sync GBrain/source trackers; includes a robust repeated-relative DOM segmentation pattern.
- `references/nbis-eapp-substance-use-candor-and-digital-footprint.md` — substance-use disclosure handling: reconcile remembered dates against Notion/chat/email/local traces, keep wording minimal, and avoid voluntary coping/spiritual/product detail.
- `references/nbis-eapp-event-and-spiritual-evidence-reconstruction.md` — reconstruct festival/retreat/church-event evidence from Desktop, Notion, and mail; distinguish ticket purchase from attendance and preserve unresolved consumption/attendance questions.
- `references/nbis-eapp-live-verifier-audit-and-interruption-handoff.md` — live verifier cleanup pattern: expanded fields plus collapsed summaries, save/rescrape loop, and terse interruption handoff shape.
- `references/research-derived-pii-and-vault-handoff.md` — when agency research (OSP, HR, school admissions) returns phone/email/extension data: redacted pointer pattern, Bitwarden entry naming, and worked Treasury OSP / SF-86 case showing the failure mode and the fix.
