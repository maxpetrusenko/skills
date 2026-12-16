---
name: install
description: Deprecated GBrain install skill. Use the setup skill instead.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [gbrain, setup, deprecated]
    related_skills: [setup]
---

# Install GBrain (Deprecated)

This skill has been replaced by the **setup** skill. See `gbrain/setup`.

The setup skill provides:

- Auto-provision Supabase via CLI (< 2 min TTHW)
- Manual fallback with non-interactive init
- AGENTS.md auto-injection (upgrade-safe)
- First import and health verification

Do not load this skill for new setup work; load `setup` instead.
