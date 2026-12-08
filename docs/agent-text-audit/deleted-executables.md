# Executable files inside deleted skills (policy 4): all restored

Status: all 148 files are restored byte for byte (82b25dd), whole skills where the text was restored, code only with RETAINED.md otherwise. Duplicates of kept files are dedupe candidates for Max.

Total: 148 files, 965,459 bytes, 11 skills. Matched by extension (sh, py, js, mjs, ts, tsx, ps1, ...) or `/bin/`. Class notes: byte-identical copy kept elsewhere = no loss; vendored library example or generator = upstream; skill-specific = would be lost.

| skill | files | bytes | note |
|---|---|---|---|
| ai-elements | 80 | 477,876 | component examples (.tsx), vendored from ai-elements library (RESTATES group G4) |
| document-skills | 33 | 378,364 | Anthropic docx/pdf/pptx/xlsx tooling (pack.py, unpack.py, ...); commit 3 group (no SKILL.md bundle); not duplicated here; would be lost |
| microsoft-foundry | 6 | 20,335 | capacity discovery scripts (.sh/.ps1), vendor tooling (G4) |
| reka-ui | 1 | 17,133 | generate-components.ts, library generator (G4) |
| documentation-update | 1 | 16,961 | doc_generator.py; commit 3 group (dangling refs); skill-specific, would be lost |
| pi-planning-with-files | 5 | 15,388 | scripts byte-identical (same git blobs) to skills/planning-with-files, which is kept |
| artifacts-builder | 2 | 11,441 | scripts byte-identical (same git blobs) to skills/web-artifacts-builder, which is kept |
| elysiajs | 14 | 9,190 | example .ts files from framework docs (G3) |
| nestjs-best-practices | 2 | 9,030 | build-agents.ts, build.sh used to compile the rule list; skill restored in full (round 2) |
| remotion-best-practices | 3 | 8,884 | asset .tsx examples (G4) |
| resend | 1 | 857 | fetch-all-templates.mjs (G3) |

Skill-specific code with no kept twin: document-skills (33 files, 378,364 bytes) and documentation-update (1 file, 16,961 bytes), plus nestjs-best-practices build scripts (2 files, 9,030 bytes; the skill's rules/ are restored too, so the scripts are no longer orphaned). The rest are vendored upstream examples or byte-identical duplicates. Full path lists: `git diff --name-status pre-agent-text-audit-2026-12-07 HEAD` filtered by extension; paths are in the packet file list.
