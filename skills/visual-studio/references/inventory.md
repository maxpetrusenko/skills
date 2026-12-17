# Inventory and consolidation status

`visual-studio` is the sole loaded visual skill across all runtime skill folders. All other visual skills remain archived on disk inside `~/Desktop/Projects/skills/skills/` as backend tools or historical references only and do not get loaded into runtime skill directories.

## Loaded runtime skill

| Skill | Location | Role |
| --- | --- | --- |
| `visual-studio` | `~/Desktop/Projects/skills/skills/visual-studio/` (synced to runtime dirs) | Sole front door, 4-line director pass, Mode 1 (Editorial Cutaway + Educator Whiteboard), Mode 2 (`epic-infographics` Cutaway HTML+SVG + HyperFrames), 5-point review gate |

## On-disk backend tools (invoked directly in Mode 2, not loaded separately)

| Tool | Disk path | Used for |
| --- | --- | --- |
| `epic-infographics` | `~/Desktop/Projects/skills/skills/epic-infographics/scripts/{check,render,animate}.mjs` | HTML/SVG scene-native stills and deterministic CSS-animated MP4/GIF renders |
| `post-media` | `~/Desktop/Projects/skills/skills/post-media/` and `/Users/maxpetrusenko/.local/bin/post-media` | `post.json` to `1080x1350`, `1080x1920`, `1920x1080` MP4s and PNG stills |
| `hyperframes` (v0.9.33) | `~/Desktop/Projects/skills/skills/post-media/template/node_modules/.bin/hyperframes` | Hand-built HTML/GSAP video timelines, `check --json`, `snapshot --at`, `render` |
| `hyperframes-cli`, `hyperframes-registry`, `media-use` | `~/Desktop/Projects/skills/skills/` and Hermes `~/.hermes/skills/` | Upstream HyperFrames reference docs, component blocks, local audio/grade tools |
| `explainer-visuals` | `~/Desktop/Projects/skills/skills/explainer-visuals/` and `earshot/src/explain-*.ts` | Retired under `visuals.mode: visual-studio` (never used for Orca chats, `earshot`, user visual asks, or shareable graphics) |

## Hermes-owned media skills (maxiclaw `~/.hermes/skills/`)

| Skill | Path on maxiclaw | Used for |
| --- | --- | --- |
| `post-video-director` | `~/.hermes/skills/content-publishing/post-video-director` | X video brief, visual ledger, 28/40 scorecard |
| `director-prompts` | `~/.hermes/skills/media/director-prompts` | Shot angle, camera move, look block for AI footage |
| `ai-video-production` | `~/.hermes/skills/media/ai-video-production` | Seedance/Veo provider routing and realism checks |
| `narrated-story-video` | `~/.hermes/skills/media/narrated-story-video` | First-person narrated stories over stills |
| `duo-motion-direction` | `~/.hermes/skills/duo-motion-direction` | Two-body AI dance direction |

## Archived on disk (not loaded into runtime dirs)

These directories stay untouched inside `~/Desktop/Projects/skills/skills/` on disk for legacy compatibility or reference only.

- Diagrams and charts - `eraser-diagrams`, `mermaid-diagrams`, `data-visualization`, `data-storytelling`, `diagramming`, `visual-design-foundations`.
- Legacy video and raster generators - `remotion`, `remotion-render`, `remotion-best-practices` (superseded by HyperFrames), `video-downloader`, `reverse-any-video`, `canvas-design`, `baoyu-cover-image`, `imagen`, `html-to-image-automation`.
- External prompt/reference repos (never install API-key scripts or duplicate top-level skills) - `OrRon/EpicInfographics`, `ericblue/visual-explainer-skill`, `nicobailon/visual-explainer`, `heygen-com/hyperframes`, `antvis/Infographic`, `d2lang/d2`, `coleam00/excalidraw-diagram-skill`, `DayuanJiang/next-ai-draw-io`, `JimLiu/baoyu-skills`, `zarazhangrui/frontend-slides`.
