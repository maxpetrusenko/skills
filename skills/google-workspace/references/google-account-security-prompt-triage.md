# Google account recovery/security prompt triage

Use when Max sends a Google security/recovery prompt screenshot or asks who is hacking Gmail.

## Immediate response pattern

1. If the prompt is for an action Max did not initiate, tell him to choose **No, don't allow** / deny the request immediately.
2. Do not ask for or accept verification codes, backup codes, reset links, or passwords.
3. State clearly what is known from the prompt and what is not known:
   - Google may show account, device class, rough location, and time.
   - It usually does not identify the human attacker.
   - A recovery prompt does not by itself prove mailbox access; it means someone reached an account recovery or sign-in challenge step.
4. Prefer official Google surfaces. Use direct URLs, not links from messages:
   - Security Checkup: https://myaccount.google.com/security-checkup
   - Recent security activity: https://myaccount.google.com/notifications
   - Devices: https://myaccount.google.com/device-activity
   - Password: https://myaccount.google.com/signinoptions/password
   - Passkeys/security keys: https://myaccount.google.com/signinoptions/passkeys
   - Third-party access: https://myaccount.google.com/permissions
5. If Hermes is not authenticated to Google, say so plainly and give the user the shortest safe self-check path instead of pretending to inspect the account.

## Screenshot cues

- If the status bar/back affordance shows the prompt is being viewed inside Telegram, mention that this is context only; it does not prove phishing or legitimacy by itself.
- Treat unknown Windows + just-now recovery prompts as suspicious unless Max confirms he initiated them.

## Follow-up checks

Ask Max to inspect, or inspect with authenticated tooling only if already authorized:

- Recent security activity for unfamiliar recovery/sign-in attempts.
- Your devices for unfamiliar Windows/browser sessions; sign them out if unknown.
- Recovery email and phone for unauthorized changes.
- 2-Step Verification, passkeys, and backup codes.
- Third-party app access for unfamiliar OAuth grants.

## Safety boundaries

- Never click **Yes, it's me** for Max.
- Never initiate password reset flows unless Max explicitly asks and scope is clear.
- Never send account emails or contact Google support impersonating Max without approval.
