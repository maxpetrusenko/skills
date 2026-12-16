# Social Poster YouTube Medium preview gates

Session-derived notes for the recurring YouTube-to-Medium article factory in `social-poster`.

## Exporter metadata contract

`npm run articles:export-public-preview` is stricter than the article markdown alone. Before export, make sure the package has eval metadata for the exact article file being exported.

Required title gate shape, usually `evals/title-vN.json`:

```json
{
  "articleFile": "article-vN.md",
  "candidateCount": 10,
  "chosenTitleScore": 9.5,
  "chosenSubtitleScore": 9.5,
  "candidates": []
}
```

Required prepublish gate shape, usually `evals/prepublish-vN.json`:

```json
{
  "articleFile": "article-vN.md",
  "status": "passed",
  "qualityReviewerVetoCleared": true,
  "requiredTarget": 9.5,
  "dimensions": {
    "sourceFaithfulStoryline": 9.5,
    "storyEngine": 9.5,
    "title": 9.5,
    "subtitle": 9.5,
    "bodyContent": 9.5,
    "standaloneVoice": 9.5,
    "aiSlop": 9.5,
    "shareability": 9.5,
    "currentTechniqueUsage": 9.5,
    "researchDepth": 9.5,
    "visualEvidence": 9.5,
    "mediumFormatting": 9.5
  }
}
```

Also keep `version.json.articleFile`, `workflow.status`, and `version.json.consensusStatus` aligned with the final article. The exporter checks that gate metadata belongs to the same article file, not merely that scores exist somewhere in the package.

## Production preview proof sequence

For the weekly cron, local export is not enough. The phase is only review-ready after:

1. Export local preview under `maxpetrusenko.com/nextjs/public/medium/<slug>/`.
2. Deploy the public site or otherwise publish that exact folder.
3. Verify the clean phone URL, not only a Cloudflare preview deployment URL:
   `https://www.maxpetrusenko.com/medium/<slug>/`
4. Confirm HTTP 200, `noindex`, final title, and one unique source/research marker.
5. Only then send Matrix review notification and update `workflow.json`.

If a deploy command emits unrelated site QA noise, separate the layers in the report: build/deploy proof, exact production URL proof, and Matrix proof are different gates. Do not claim the preview phase complete until the exact production URL passes.

## Approved Medium drafts

Before Medium mutation, scan local packages for hard approval evidence such as `approvedAt`, `approval.status = approved`, or an explicit approved flag. `needs_review_notified` plus Matrix reply instructions is not approval unless a proven watcher or signed approval link wrote a durable decision. If there is no hard approval, do not open Medium or schedule anything.