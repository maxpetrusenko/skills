# Shared house rules, conflict resolution, and 2026 classifier findings

## Shared house rules

1. **Rule 1 (author raw text wins).** When the human author supplies typed or dictated prose, preserve wording, sentence order, typos, and roughness verbatim. Fix only broken technical identifiers, wrong facts, or explicit edit asks.
2. **One prose pass max.** Apply at most one edit pass (`unslop` OR `human-typing-v2` Pass 2 strip). Never chain `unslop` + `humanizer`.
3. **Punctuation bans.** Zero em dashes, zero en dashes, straight quotes only (`"` and `'`), zero mid-sentence colons, zero bold-colon inline-header bloat. Use spaced ASCII ` - ` only for informal pause cadence.
4. **Casing and contractions.** Use normal sentence casing and real contractions (`don't`, `it's`, `didn't`) unless keeping raw author input. Never plant fake typos or force all-lowercase over smooth LLM grammar.
5. **Directness and burstiness.** Open with the defect, verdict, or number. Mix 2-6w fragments with 15-25w explanations. End on a concrete fact, constraint, or diagnostic question with no summary wrap-up.
6. **Terse reporting.** Deliver the finished artifact path or link plus a 2-4 line status covering what changed, gate results, and any unverified links.

## Conflict priority and resolutions

Priority order: `Rule 1 > Platform Boundary > Long-form Framework > unslop > human-typing-v2 > human-typing`.

| Conflict | Where | Resolution |
| --- | --- | --- |
| Two-Pass Draft & Strip vs One-Pass Max | `human-typing-v2` vs `human-typing` v1 | `human-typing-v2` Pass 1 is the initial draft from raw bullet facts and Pass 2 is the single strip pass. Compliant with one prose edit pass max; never stack `unslop` + `humanizer`. |
| Raw lowercase chat vs form casing | Informal chat habits vs multi-field form checks | Lowercase habits apply only to verbatim author text. AI-drafted form fields use normal casing and real contractions to avoid triggering synthetic-casual flags. |
| Long-form editorial framework vs legacy essay skills | Active editorial framework vs older counters/templates | The active editorial framework overrides legacy word floors and templates; `unslop/references/longform-permanent-bans.md` preserves hard structural caps. |
| `humanizer` vs `unslop` | Legacy `humanizer` vs `unslop` (31 patterns) | Use `unslop` as the universal gate. Treat `humanizer` as optional reference material only. |
| Symlinks vs synced skill folders | Workspace symlinks vs multi-host `rsync` | Copy real files and directories into synced skill roots; never leave absolute symlinks inside distributed skill directories. |

## 2026 Pangram 4/4.1 and GPTZero 5.0b classifier findings

1. **Patchwriting and 512-token window pollution.** Lightly editing an LLM draft leaves token probability curves and syntactic symmetry intact. Even ~20% AI phrasing inside a paragraph pollutes Pangram's 512-token sliding windows. In multi-field evaluation portals, GPTZero concatenates all populated form boxes into a single combined check (`4/4` combined evaluation), so one templated field (for example, cloned `<topic>: weak..., strong...` decision criteria or boilerplate service overviews) flags the entire submission even if the opening prompt passed alone. Keep raw author text verbatim or draft fresh from raw bullet facts.
2. **Temperature myth (`0.8` vs `1.0`).** Lowering temperature concentrates sampling on the model's highest-probability RLHF continuations, decreasing entropy and making text easier for neural detectors to classify as AI. Pair higher sampling diversity (`temperature: 0.85-0.95` with frequency/presence penalties on OpenAI-compatible APIs, or DRY + Min-P on local models) with a single structural strip pass instead of lowering temperature.
3. **ESL / L2 false-positive protection vs RLHF house-style triggers.** Authentic human L2 engineering prose relies on concrete nouns, occasional omitted articles or subjects, and uneven clause lengths without smooth RLHF connective tissue. Classifiers and human reviewers heavily flag RLHF house-style tells (`Furthermore`/`Moreover`, `It's not just X, it's Y`, Rule-of-Three, 3/5-beat rubric arcs, trailing apposition closers like `", a small gap"`, uniform `<topic>: weak..., strong...` rows, neat wrap-up conclusions) and synthetic-casual masking (forced all-lowercase plus dropped apostrophes over polished grammar, flagged 71% vs 5% passed in `n=58` empirical audits). Preserve genuine human L2 phrasing when supplied; when drafting fresh, write plainly and concisely without faking grammar mistakes or typos.
4. **Strict human-only evaluation portals (speech-to-text & grammar rewriters).** On strict human-only evaluation portals, platform enforcement indicates that both speech-to-text dictation tools and automated grammar rewriters (browser grammar extensions or rewrite assistants) can trip un-disputable AI detection flags. Agents never draft essays, never dictate, and never paste or type into strict human-only evaluation portals; output raw verified facts and checklists only.
