# Workshop/share-pack decks pattern

Use when a user asks for a presentation plus files to share with a team, especially for a workshop or enablement session.

## Deliverables

Create a folder with a shareable bundle, not just a `.pptx`:

- `Deck-Name.pptx` — primary editable deck.
- `Deck-Name.html` — browser-viewable backup when PowerPoint sharing is awkward.
- `Deck-Name-Share-Pack.zip` — compact bundle for team distribution.
- `assets/` — generated or sourced slide images/diagrams.
- `team-share/README.md` — what to send and in what order.
- `team-share/participant-setup.md` — preflight installs/accounts.
- `team-share/invite-message.md` — copy/paste invite.
- Domain-specific operational docs, e.g. recording checklist, Discord/Slack workspace plan, collab-board template.

## Workflow

1. Search for the referenced prior deck/style before creating a new deck. Extract palette/layout motifs from existing HTML/PPTX when available.
2. Generate or collect slide images in `assets/`; keep them high contrast and topic-specific.
3. Build the `.pptx` from script when practical so it is reproducible.
4. Build an `.html` version when the deck is meant to be shared asynchronously or viewed without PowerPoint.
5. Add team-share support docs when the ask includes follow-up collaboration, meeting recording, Discord/Slack, setup instructions, or invite copy.
6. Zip only the useful share files, excluding `node_modules`, QA scratch, and build scripts unless the user explicitly wants source.

## QA

- Validate slide count and embedded media by inspecting the PPTX zip.
- Render a thumbnail/preview when possible, e.g. macOS QuickLook: `qlmanage -t -s 1600 -o qa Deck.pptx`.
- Open the HTML in browser and run visual QA for broken images, overlap, contrast, and margins.
- If QA finds a visual issue, patch and re-run at least the affected checks before final response.

## External actions

If the user asks for Google Meet recording or Discord channels, prepare checklists/templates by default. Do not create actual calendar events, recordings, or Discord channels unless the calendar time, target server, and permissions/scope are clear.
