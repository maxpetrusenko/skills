# Social Poster Medium Daily Audit

Use this reference when a daily agent schedule/capacity digest asks for Social Poster Medium article package quality state. This is a read-only audit lane. Do not mutate Medium from the digest.

## Preflight

- Confirm the run is on the expected Hermes host, not a Codex worker, when the job says so.
- Inspect prod Social Poster health first: `https://social.maxpetrusenko.com/api/health`.
- Treat local Social Poster SQLite as non-authoritative unless it has current rows and matches prod health. Local checkout DBs may be empty dev state while prod is healthy.
- Inspect the playlist cron state: `data/article-workspace/youtube-medium-playlist-state.json`.
- Inspect the latest `reports/medium-article-cron/*.md` before scanning packages.

## Package scan

Scan `data/article-workspace/articles/<slug>/` for:

- `version.json`
- `workflow.json`
- `metadata.json`, `medium.json`, `status.json` if present
- `evals/title-v*.json`
- article markdown headings when metadata is sparse

For each notable slug, extract:

- slug
- Medium edit URL or public Medium URL, if known
- current local package title/subtitle
- Medium-visible/copyback title/subtitle, if workflow proof captured it
- approved/proposed title/subtitle
- status, rating, approval state, and scheduling state
- title eval files present or missing

## Flags to report

Flag any article where:

- Medium-visible/copyback title/subtitle differs from approved local package metadata.
- Title is soft metaphor-only, generic poetic, source-derived, or translated-original-title-risky.
- `evals/title-vN.json` is missing for a review-ready package.
- Max reopened title/subtitle review or package status says reopened/review-pending.
- Rating is below target, especially below 9.5, even if preview exists.
- Package is duplicate/legacy for the same source video.
- Medium workflow proof is missing for a package that claims scheduling/draft readiness.

## Reporting shape

Keep the digest table tight:

```markdown
| slug | Medium URL | current title | proposed / approved title | issue | next action |
| --- | --- | --- | --- | --- | --- |
```

Use `none` for unknown Medium URLs. Do not claim a Medium mismatch without either a captured Medium copyback/proof field or a known live Medium proof URL.

## Mutations

Daily digests must not edit Medium, schedule posts, publish drafts, or repair metadata unless the user explicitly asks for that follow-up. The digest can recommend exact next actions such as:

- reconcile local metadata
- rerun title gate
- archive/merge duplicate package
- wait for Max approval
- require visible Medium UI proof before mutation
