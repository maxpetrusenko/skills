# Targeted Revision Edit Pass (source-of-truth pipeline)

Recipe validated 2026-08-14 on article-v1.md -> article-v2.md (review-v1.yaml findings REV-01..REV-09).
Applies reviewer findings as surgical edits: no rewrite, no claim changes beyond the listed findings, parent version preserved.

## Steps

1. Read the parent article + review YAML. Map each finding to an exact old_string/new_string pair. Merge coupled findings into one replacement (e.g. a colon-reveal inside a claim finding gets fixed in the same edit).
2. **Verify quote characters in the SOURCE file first.** Article prose often uses straight ASCII quotes (`"often minimal"`) where edit strings assume curly. Check with: `sorted(set(c for c in content if c in '\u201c\u201d"'))`. Build every replacement string from actual file bytes.
3. Apply ALL edits in ONE in-memory pass in a single script: for each (old, new), assert `content.count(old) == 1` then replace. If any assertion fails, fix the string and regenerate from the PARENT — never continue from a half-edited buffer (a failed edit leaves the file partially edited).
4. Write v2, compute sha256. Sanity checks: no `10x`, no brand-name regression, word count in contract range (~1,600-1,700 total, hard cap 1,800).
5. Re-run the anti-slop script on v2 (`python3 <skill_dir>/scripts/anti_slop_check.py article-v2.md`).
6. **Manual supplementary scan** (tool regexes are narrow — see SKILL.md pitfalls): strip markdown links, list every `:` with ~70 chars of context, classify rhetorical colon-reveal vs explanatory/appositive; count glue-adjacent pivots even if the tool reports 0.
7. Diff-verify: `difflib.unified_diff(parent_lines, v2_lines)` must contain EXACTLY the finding edits; re-hash the parent to confirm it is untouched.
8. Write writer-note-v2.yaml: version, parent (file + hash), finding_ids_fixed, changes per finding, new sha256, word counts, self_check with BOTH tool counts and manual rhetorical counts (`colon_reveals`), plus claims_changed / new_claims_added flags.
9. Return the orchestrator JSON: `{sha256, word_count, self_check{em_dashes, direct_answer_blocks, not_but_count, short_standalone_paragraphs, glue_pivots, colon_reveals}, finding_ids_fixed, blocker}`.

## Session detail (2026-08-14)

- **Quote mismatch failure:** REV-02 old_string used curly `\u201c\u201d`; the file used straight `"`. Match failed with `occurrences=0` and the script silently skipped that edit while the other 8 applied. Fix: regenerate the whole v2 from v1 with the corrected string and re-verify all 9 assertions pass.
- **Reviewer counts rhetorical patterns the tool misses:** colon-reveal setups ("Read the ... gains plainly:", "sounds negligible until it runs:") and glue-adjacent pivots ("The spawning is the easy part. The synthesis is the point.", "The checklist beside the brief tells you why.") all report 0 from the regex tooling. REV-09 exists because v1's writer-note claimed `not_but_count: 0` / `glue_pivots: 0` while the reviewer saw these. Record the manual counts and note the reconciliation in the writer-note.
- **Thesis-mandated negations are exempt:** subtitle and accuracy-required negations ("The model was never the weak point", "The model was never the bottleneck", "no structure removes the failure rate") are preserved by the reviewer — only *decorative* corrective "not X but Y" constructions are findings.
- **Self-check counts on v2:** em_dashes 1 (frozen subtitle only), direct_answer_blocks 0, not_but_count 0, short_standalone_paragraphs 0, glue_pivots 0 (tool) with 1 glue-adjacent opener retained per REV-08 required shape, colon_reveals 0 (manual; both rhetorical setups converted, remaining colons explanatory/appositive and never flagged).
