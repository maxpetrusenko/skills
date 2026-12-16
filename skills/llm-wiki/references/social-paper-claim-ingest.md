# Social post → primary paper wiki ingestion

Use this reference when a social/X post makes a strong claim about a paper, model, benchmark, or technique and Max wants it reviewed/remembered.

## Proven session pattern

1. Capture the social post as a claim object, not as truth.
   - Public X can be hard to extract directly; r.jina.ai and public tweet adapters can provide enough text/metadata for a source note.
   - Save it under `raw/articles/<social-claim>-YYYY-MM-DD.md` with raw frontmatter and sha256.
2. Resolve the primary source.
   - Prefer arXiv/DOI/project repo over the social post.
   - For arXiv PDFs on macOS, `curl -L -A 'Mozilla/5.0' -o /tmp/paper.pdf <pdf-url>` then `pdftotext /tmp/paper.pdf /tmp/paper.txt` is reliable when Python PDF libraries are absent.
   - Save extracted text under `raw/papers/<paper-slug>-YYYY-MM-DD.md` with sha256 over the body.
3. Write a `sources/` page that explicitly separates:
   - paper metadata
   - what the social post got right
   - what it overstated / compressed / sensationalized
   - operational takeaway
4. Create/update the durable `concepts/` page only if the technique or claim is central and reusable.
5. Update nearby concepts with a short backlink section when useful, then update `index.md` and `log.md`.

## Example: Verbalized Sampling session

The X claim said alignment/RLHF suppresses LLM creativity and one prompt unlocks hidden diversity. The primary paper supported the narrower mechanism: typicality bias in preference data can contribute to mode collapse; asking for multiple candidate responses plus probabilities, i.e. Verbalized Sampling, can recover diversity on creative writing, dialogue simulation, open-ended QA, and synthetic-data generation.

Good source note shape:
- `What the X post got right`
- `What the X post overstated`
- `Useful operational takeaway`

Avoid storing only the viral framing. Preserve the delta between claim and source so future wiki queries do not inherit hype as fact.
