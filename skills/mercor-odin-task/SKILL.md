---
name: mercor-odin-task
description: Prepare a Mercor Project Odin (Mac screen-recording) task — idea, prep/narration script, submission checklist. Canonical content lives in Notion (Mercor → Skills); this file only loads it. Use for "mercor", "odin task", "odin idea", "odin recording", "metadata.rtf".
---

# Mercor Odin task (loader)

The source of truth is Notion, which Max edits at any time. Always load the pages fresh; never answer from memory.

1. Load the canonical page, then the sub-skills it lists that apply to this step:
   ```bash
   P() { HTTPS_PROXY= HTTP_PROXY= https_proxy= http_proxy= ntn pages get "$1" </dev/null; }
   P 40a272b5679781a1a9b2c081f4eaad48   # Odin Task · Canonical Skill
   P 40a272b5679781b69fd1cd539cbcf100   # Odin · Rules (always)
   P 40a272b5679781bfb05efe0e810bc221   # Odin · Idea
   P 40a272b56797813587dbf2bf02e5445e   # Odin · Prep & Recording
   P 40a272b5679781d48992cd1719fb557f   # Odin · Before Recording (Task Plan): after approval, before record
   P 40a272b567978181bd86c975c4faa6c1   # Odin · Narration (what, where, why)
   P 40a272b56797818680b6c85c7ca8ba01   # Odin · PII & Copyright
   P 40a272b5679781e8abc7dd410319dddb   # Examples (golden dataset): list child pages and read them
   P 40a272b5679781679c36d2e168df8caf   # Odin · Metadata.rtf
   P 40a272b567978199b58cd5784a82716c   # Odin · File uploads
   P 40a272b56797817cb1b9cae93ba7ae5b   # Odin · Upload files & run AutoQC
   P 40a272b5679781b08697def973584513   # Odin · AutoQC checks
   P 40a272b5679781658150e5d956be7547   # Odin · Studio submit gate (full checklist)
   P 40a272b5679781bcaeb8fee88be3c322   # Odin · Submit & Review
   P 40a272b56797811192cfd08fd9c71430   # Odin · Sources
   ```
   Parent: Mercor → Skills (40a272b567978016a26ad215124a4798). If the canonical page lists new sub-pages, load those too.
2. Follow the canonical page's workflow.
3. If Notion is unreachable, use `fallback.md` in this folder (snapshot from 2026-10-31, may be stale) and say so.
4. To change rules, edit the Notion page (`ntn pages edit <id>`) only when Max asks. Don't fork content into this file.
