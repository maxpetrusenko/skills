# Sensitive data vaulting for civic/business applications

Use this reference when a civic, tax, license, or permit portal requires SSNs, tax IDs, partner identity fields, security answers, payment cards, or other high-risk PII.

## Core rule

Do not make chat the transport for secrets. Prefer a visible browser handoff where Max types sensitive values directly into the agency portal, while the agent fills only non-sensitive fields and documents what is missing.

If a sensitive value is already legitimately visible in the active portal DOM or an existing secure source and Max explicitly asks to retain it, store it only in approved secret stores and verify without printing the value.

## Approved storage pattern

1. Identify the minimum secret name needed.
   - Example naming: `MAX_PETRUSENKO_SSN`, `VALERIIA_MURADIAN_SSN`, `<AGENCY>_<ACCOUNT>_PIN`.
   - Do not store raw values in progress notes, screenshots, README files, terminal output, or final replies.

2. Store in Doppler when available.
   - Prefer Max's existing secrets project/config when the session has already established one.
   - For this workflow, prior Fort Lauderdale vacation-rental work used Doppler project `api_keys`, config `dev_personal`.
   - Use non-echoing input (`--value-stdin` or equivalent) when supported; if the installed Doppler CLI lacks stdin-value support, pipe the value into the interactive `doppler secrets set <KEY> --visibility restricted --silent` prompt and suppress command output.
   - Verify by checking metadata/name existence, not by printing the value.

3. Store in Bitwarden when available and unlocked.
   - Use Bitwarden CLI or an approved Bitwarden secrets interface, not GUI scraping.
   - If CLI access is not authenticated/unlocked, report the exact unlock/setup blocker and continue the application via visible handoff; do not downgrade to plaintext files.
   - Once unlocked, create/update a dedicated secure note/login item for the property/application packet and store fields as hidden/custom fields where possible.

4. Redact all artifacts.
   - Progress notes should say `saved to Doppler/Bitwarden` or `Max must enter directly`, never include the secret.
   - Screenshots should avoid showing the typed value when possible; if unavoidable, keep them out of shareable/client-safe packet folders.

## DOR Business Partners handoff pattern

For Florida DOR-style Business Partners pages:

- Safe for agent prefill: partner name, title, phone, business role, dates, and non-sensitive address only when already known from reliable non-secret context.
- Stop for Max: SSN/Visa fields, personal/home address if not already established, and any identity-verification challenge.
- If Max wants secrets retained after entry, save to Doppler/Bitwarden from the secure source without echoing, then document only the secret key/item name.

## Final status wording

Keep closeout short:

- `Saved: <SECRET_NAME> in Doppler <project>/<config>; verified without printing.`
- `Bitwarden: blocked until CLI/vault is unlocked; no plaintext fallback used.`
- `Portal: stopped at <field/page>; Max should type <specific fields> in the visible browser, then say continue.`
