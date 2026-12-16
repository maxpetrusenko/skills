# Local Article Corpus and Brain Policy Notes

## Current corpus status

As of 2026-04-29 resume, this Hermes runtime is `/Users/maxsmacmini/Desktop/Projects`, not the older `/Users/maxpetrusenko/Desktop/Projects` path.

User-corrected canonical source paths for historical article logic:

- `/Users/maxpetrusenko/Desktop/Projects/medium-automation`
- `/Users/maxpetrusenko/Desktop/Projects/medium-social-distributor`
- `/Users/maxpetrusenko/Desktop/Projects/Medium`

Use those exact folders first if they are visible in the current runtime. They are expected to contain the stronger historical article-generation logic, article memory, and image-generation workflow/API-key conventions.

Current maxsmacmini runtime status checked on 2026-04-29:

- This runtime has `/Users/maxsmacmini`, `/Users/maxsagent`, and `/Users/Shared`; it does not expose `/Users/maxpetrusenko`.
- `/Users/maxsmacmini/Desktop/Projects/Medium` exists as a symlink to `/Users/maxsmacmini/Library/CloudStorage/GoogleDrive-max.petrusenko.turkey@gmail.com/Other computers/My Mac/Desktop/Medium`; useful as historical Medium topic/visual/assets context.
- `/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com` is cloned from `https://github.com/maxpetrusenko/maxpetrusenko.com.git`; contains current website/blog/article precedent such as `nextjs/data/articles/*.md`, `nextjs/app/tech/articles/**`, `nextjs/app/spirituality/blog/**`, and CMS article utilities.
- `/Users/maxsmacmini/.hermes/state/medium-article-corpus-manifest.md` maps the currently visible corpus paths and article/content candidates.
- `/Users/maxsmacmini/Desktop/Projects/medium-automation` and `/Users/maxsmacmini/Desktop/Projects/medium-social-distributor` are absent; GitHub/Doppler access was blocked by local credential/keyring errors.

Do not claim access to `medium-automation` or `medium-social-distributor` unless they are cloned, mounted, or symlinked into the current runtime. If they become visible, inspect them before using the fallback framework.

## Useful local writing precedent found

The useful local precedent is process guidance, not a corpus of finished articles:

- `/Users/maxsmacmini/Desktop/Projects/skills/skills/medium-writing/SKILL.md`
- `/Users/maxsmacmini/Desktop/Projects/skills/skills/medium-writing/subskills/medium-risk-essay.md`

Key rules to borrow:

1. No drafting before pre-draft artifacts and verification targets exist.
2. Choose one frame: fair reconstruction, persuasion, narrative, or explainer.
3. Extract and verify proper nouns, dates, numbers, URLs, quotes, statistics, affiliations, and causal links.
4. Use two scores: `writingScore` and `trustScore`.
5. Hard verification failures cap quality claims.
6. Persist artifacts and verification state with the article/project, not inside the skill.
7. For risk/technical essays: use fair reconstruction, calibrated language, steelman critique, concrete anchor in title, and one ending image.

## Brain-first policy found

The requested manager brain path was absent, but GBrain conventions existed at:

- `/Users/maxsmacmini/Desktop/Projects/gbrain/skills/conventions/brain-first.md`
- `/Users/maxsmacmini/Desktop/Projects/gbrain/skills/brain-ops/SKILL.md`

Applicable rule:

Before external research on a person, company, product, or topic, check the brain first:

1. `gbrain search "name"`
2. `gbrain query "natural question about name"`
3. `gbrain get <slug>` when known
4. Check backlinks
5. Check timeline

External APIs/web research fill gaps; they should not start from scratch when brain context exists. User direct statements are highest-authority data.

## Desired future state

If the Medium project repos become available, update this reference with:

- actual article directories
- examples of high-performing drafts
- article metadata/schema
- house voice notes
- recurring title/opening patterns
- links to article ratings or performance data

Until then, use the local `medium-writing` framework plus source-of-truth extraction and brain/wiki lookup rather than pretending an article-history corpus exists.
