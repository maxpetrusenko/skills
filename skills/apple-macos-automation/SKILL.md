---
name: apple-macos-automation
description: "Umbrella for Apple/macOS personal automation: Notes, Reminders, iMessage/SMS, Find My, and macOS computer-use workflows. Use when operating Apple apps or local macOS automation on a Mac host."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [apple, macos, notes, reminders, imessage, findmy, computer-use]
---

# Apple / macOS Automation

Use this class-level skill when the user asks Hermes to operate Apple ecosystem apps or macOS-only local automation: Apple Notes, Reminders, iMessage/SMS, Find My device tracking, or background desktop control.

## First checks

1. Confirm the host is macOS and the relevant local CLI/app is available.
2. Prefer the least invasive interface: dedicated CLI wrapper first, AppleScript/Shortcuts second, GUI/computer-use only when the app has no safe CLI path.
3. Never expose private message contents, note bodies, locations, or reminder metadata beyond what the user requested.
4. For outbound messages or location-sensitive actions, verify recipient/device names before side effects.

## Lanes

### Apple Notes
Use the memo/notes CLI lane for creating, searching, and editing notes. Search before creating duplicates; summarize matches rather than dumping private note contents.

### Apple Reminders
Use reminder CLI control for listing, adding, completing, and scheduling reminders. Preserve list names, due dates, and recurrence exactly when the user provides them.

### iMessage / SMS
Use the iMessage CLI lane for sending or inspecting Apple Messages. Confirm ambiguous recipients; avoid sending large or sensitive content without explicit target verification.

When `imsg` is unavailable, fall back to the local `chat.db` SQLite — see `references/imessage--absorbed-skill.md` for the read-only recipe and the pitfalls around unnamed group chats and the Cocoa-epoch date divisor.

### Mail.app (read-only)
When AppleScript automation is denied and the user wants email content searched locally, the Envelope Index + per-account `.emlx` files under `~/Library/Mail/V10/` give you full read access without permissions prompts. See `references/mail-app-readonly-recipe.md` for the recipe and the gotchas (`.partial.emlx`, account UUIDs, PII in provisioning threads).

### Find My
Use the Find My lane only for the user's own devices/AirTags or explicitly authorized family devices. Report approximate status without over-sharing exact location traces unless asked.

### macOS computer use
Use GUI/computer-use when direct APIs are absent. Prefer screenshots and explicit visual verification before clicks; avoid password/2FA handling.

## Verification checklist

- [ ] Correct local host and app/CLI availability checked.
- [ ] Target note/list/contact/device disambiguated.
- [ ] Side effects verified by readback or visible confirmation.
- [ ] Private contents redacted in final reply unless user requested exact text.


## Absorbed narrow skills

- `apple-notes` → see `references/apple-notes--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `apple-reminders` → see `references/apple-reminders--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `findmy` → see `references/findmy--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `imessage` → see `references/imessage--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `macos-computer-use` → see `references/macos-computer-use--absorbed-skill.md`; use this umbrella for the class-level workflow.
