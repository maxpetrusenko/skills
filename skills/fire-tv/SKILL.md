---
name: fire-tv
description: Use when Max asks by text or voice to control the living-room Toshiba Fire TV or SmartTube, such as search YouTube, open a channel, play, pause, navigate, go back or home, or turn the TV on or off.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [smart-home, tv, fire-tv, smarttube, adb, voice]
    related_skills: [lights]
---

# Fire TV

Run `/Users/maxpetrusenko/.local/bin/tv`. It sends the command over ADB on the home network and prints what the TV reports afterward.

| Request | Command |
| --- | --- |
| What's on, is it playing | `tv status` |
| Search YouTube for X | `tv search X` |
| Open a favorite channel | `tv channel NAME` |
| List favorites | `tv channels` |
| Save a favorite | `tv channel-add NAME URL` |
| Play, pause, toggle | `tv play`, `tv pause`, `tv toggle` |
| Move, optionally N times | `tv up`, `tv down`, `tv left`, `tv right` with optional N |
| OK, select | `tv select` |
| Back, home | `tv back`, `tv home` |
| Open SmartTube | `tv app` |
| Turn on, turn off | `tv wake`, `tv sleep` |

## Rules

- Run the one command that matches and reply in one short line with the result.
- Voice transcripts can be wrong. If a search or channel name looks garbled, use the most likely text and say what you searched for.
- Report `"verified": false` or a `tv:` error as a failure. `"verified": null` means the key was sent but cannot be confirmed from TV state.
- Screenshots of video come out black, so a black capture does not prove playback failed.
- Use only the `tv` command. Do not run raw `adb`, install, uninstall or disable apps, change TV settings, or factory-reset from a chat or voice request.
- If `tv` says the TV is unreachable, run `tv wake` once, because deep standby drops ADB. If that fails or the TV asks for approval, tell Max. He may need to wake it with the remote or accept the prompt on screen.
