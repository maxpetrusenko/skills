# YouTube-to-Medium public preview proofread gate

Session learning from the weekly YouTube-to-Medium cron flow.

## When to use

Use after exporting and deploying a noindex public preview, before Matrix review notification and before any Medium mutation.

## Why

Local markdown scans can miss short duplicated rhetorical lines that become obvious only in the rendered/public preview text. In one run, the first live proof exposed duplicate lines like `It needs a workflow`, duplicate `institutional packet loss`, and repeated operational framing. The article passed local gates but needed a small cleanup before review.

## Required check

After public preview deployment:

1. Verify the exact public URL externally, not just local files.
2. Extract rendered text from the public URL with the browser/GStack or HTTP text fetch.
3. Scan for:
   - adjacent repeated short lines or thesis lines
   - repeated punchline phrases that appear more than once unintentionally
   - lowercase sentence starts caused by edits
   - source-recapping leftovers (`in this video`, `the episode shows`, timestamps)
4. If anything is fixed, rerun:
   - anti-slop/duplicate scan
   - preview export
   - clean worktree deploy
   - external HTTP/title/source-marker verification
   - browser/GStack console and network check
5. Only then send the Matrix review notification.

## Proof to record in workflow.json

Record both the first failed proofread and the final fixed proof:

```json
{
  "selfReviewFixes": [
    {
      "reason": "External preview text proof exposed duplicated short lines after first deploy.",
      "gatesRerun": [
        "anti-ai-slop duplicate scan",
        "preview export",
        "clean worktree deploy",
        "external HTTP/title/marker verify",
        "GStack console/network check"
      ],
      "status": "fixed_and_live"
    }
  ]
}
```
