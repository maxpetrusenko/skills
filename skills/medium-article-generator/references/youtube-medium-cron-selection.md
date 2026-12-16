# YouTube Medium cron source selection notes

Use this when running the Hermes-owned YouTube-to-Medium article factory.

## Durable workflow rule

The monitored playlist is the primary queue:

```text
https://www.youtube.com/playlist?list=PLOgmJw9hZGS8
```

Process at most one source per cron run. Before transcript extraction or drafting, scan `data/article-workspace/articles/` for existing `workflow.json`, `version.json`, `overview.md`, and slug references to each candidate YouTube ID. If every playlist item already has an article package, do not create a duplicate package.

For scheduled silent jobs, if there is no new eligible playlist video and no explicit eligible liked-video/manual queue item is available, the correct outcome is `[SILENT]`. This avoids waking Max with “nothing changed” reports.

## Observed playlist duplicate-guard example

A Hermes cron run saw these playlist items:

- `bgyI1L1p4Nw` — `Neuroscientists Have Confirmed Our Suspicions | Pushka. Brain`
- `7clJ8IH784Q` — `WTF Is an "AI Agent Loop"? Genius or Hype?`
- `IY-UW2gmnVI` — `Something Is Very Wrong With Modern Life - Arthur Brooks`

All three already had packages under `data/article-workspace/articles/`, so the run stopped without drafting, preview export, or Matrix notification.

## Host path caveat

The older corpus manifest and skill docs may mention `/Users/maxpetrusenko/...`, while max-mini Hermes cron usually runs from `/Users/maxsmacmini/...`. Treat this as a host-path resolution step, not as a reason to abandon the workflow. Check active-home paths and the manifest before declaring source repos unavailable.
