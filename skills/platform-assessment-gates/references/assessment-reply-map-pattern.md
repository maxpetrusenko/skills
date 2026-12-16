# Assessment Reply Map Pattern (2026-08)

Used while auditing DataAnnotation Healthcare Operations v2.0 for Max.
Pattern: answer "do we have all replies?" for a multi-message assessment
with one message-by-message status map, and make the AI-ban boundary
visible in the same artifact.

## Status buckets

- ✅ ready-to-paste — every fact-checked/verdict question (MCQs, response
  comparisons, rubric Yes/No, field-level fixes).
- ⚠️ needs-Max-input — identity/choice fields the agent must NOT pick:
  gender, race (both allow "Prefer not to answer"), English fluency
  (Native vs Fluent), hours/week, "how did you find us", college years.
- 🚫 Max-writes — free-text prose under the LLM ban: time-travel essay,
  prompt + 2 rubrics, about me, work history. Agent gives blueprints only.
- Optional fields marked separately (e.g. "other comments").

Count each bucket; the total should equal the assessment's message count.

## Healthcare Operations v2.0 message inventory (28 messages)

- Agent-ready (factual/verdict): Target employees MCQ, Q1 GOOG open,
  Q2 verdict, Q4/Q5/Q6 verdicts, Q7 both rubrics, languages/location field
  fixes, LinkedIn, education level, major, professional status, US gov.
- Max picks (identity/choice): gender, race, English fluency, hours/week,
  how-did-you-find-us, college years (around USUFIT 2012 / WGU Oct 2026).
- Max writes (AI ban, prose): Q3 time-travel (3-5 sentences), Q8 prompt +
  2 rubrics (6-8 sentences), about me (4-5), work history years.

## Community-research grounding ("reddit + x, only based on that")

When Max asks to ground replies in community research, run TWO parallel
leaf research lanes — Reddit-only and X-only — each requiring VERIFIED post
URLs (fetch to confirm the post exists and contains the claim), direct
quotes, dates, and consensus-vs-single-report flags (min 10-15 sources
each). Integrate ONLY verified findings into coaching (answer structure,
hours/fluency picks, find-us phrasing, free-text blueprints). MCQ verdicts
stay grounded in primary sources (Yahoo/Wikipedia), not community opinion.
Tool stack on Max's machine: Brave API keys at
~/.hermes/scripts/brave-key (Google SERP blocked), scrapling for
reddit.com, xurl CLI (load the xurl skill) for X search.

## Session state (transient)

Max's working file: /Users/maxpetrusenko/Desktop/datanaotaion.md — the
filename is typo'd ("datanaotaion"); search file CONTENT for
`(?i)data.?annotation` if a Desktop filename glob misses it.
