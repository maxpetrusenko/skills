# YouTube Medium cron proof and reviewer-race notes

Session learning from a weekly YouTube-to-Medium cron run.

## Do not outrun delegated reviewers

If you spawn delegated article/title reviewers, do not mark `raterProvenance` as fully passed until their summaries return and are incorporated. It is acceptable to continue mechanical work while they run, but final review-ready metadata should say `delegatedReview: pending` or stop before Matrix if the run requires cross-review proof.

If a tool-call cap or cron budget prevents waiting for reviewer output:

- record the limitation in `workflow.json` and `version.json`
- send the review as `DONE_WITH_CONCERNS`, not clean `DONE`
- keep the public preview proof separate from editorial proof

## Export eval schema gotcha

`articles:export-public-preview` treats `dimensions` in `evals/prepublish-vN.json` as editorial scores. Do not put proof gates such as `publicPreview`, `matrixNotification`, or `mediumScheduling` in `dimensions` with score `0`, because export will reject them as failed editorial gates.

Use this split instead:

```json
{
  "articleFile": "article-v2.md",
  "status": "passed_for_public_preview_export",
  "veto": false,
  "qualityReviewerVetoCleared": true,
  "requiredTarget": 9.5,
  "dimensions": {
    "sourceFaithfulStoryline": 9.5,
    "storyEngine": 9.6,
    "title": 9.6,
    "subtitle": 9.5,
    "bodyContent": 9.5,
    "standaloneVoice": 9.6,
    "aiSlop": 9.5,
    "shareability": 9.5,
    "researchDepth": 9.5,
    "visualEvidence": 9.5,
    "mediumFormatting": 9.5,
    "seo": 9.2,
    "aeoGeo": 9.3,
    "raterProvenance": 9.5
  },
  "proofGates": {
    "publicPreview": "pending_external_200_verification_after_export",
    "matrixNotification": "pending_after_external_preview",
    "mediumScheduling": "not_started_waiting_for_Max_approval"
  }
}
```

## Public preview deploy proof sequence

When the clean custom-domain preview returns 404 after local export:

1. Commit only the preview directory under `maxpetrusenko.com/nextjs/public/medium/<slug>/`.
2. Push to `main`.
3. Trigger the manual GitHub workflow `Cloudflare Pages Fallback Deploy` if Git-triggered Pages deploy does not appear.
4. Wait for workflow success.
5. Verify the clean URL externally with `npm run articles:verify-public-preview -- --package <package> --marker "<unique marker>"`.
6. Optionally use gstack browse for page text plus console errors, but do not confuse this with Medium UI mutation proof.

## Matrix fallback

If `hermes send --to matrix:hermes` cannot resolve, list Matrix targets and send to the exact `matrix:!room:server:$THREAD_ID` id via Python/Node argv so the literal `$THREAD_ID` is preserved.

## Medium schedule blocker record

For an already-approved Medium draft, it is valid to verify the public preview and then record a current schedule blocker without inspecting Medium if cron has no permitted visible UI control. The blocker should explicitly say forbidden paths were not used and name the approved edit URL plus what Max must provide next.
