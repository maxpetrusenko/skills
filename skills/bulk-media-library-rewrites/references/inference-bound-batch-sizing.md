# Sizing an inference-bound media batch

For per-frame processing (face swap, upscale, matting, restoration) where cost is set by
inference per frame, not by bytes. Use when the question is "how long will the library take,
and should this run locally or on rented compute".

## Procedure

1. **Measure s/frame** on the machine that will do the work. Benchmark a few hundred frames
   and amortise model load; short-run numbers overstate per-frame cost by the load time.
2. **Count frames** by probing every file (`ffprobe` durations summed, times fps). Never
   extrapolate from total bytes and a sample bitrate — bitrate varies per file.
3. **Total hours** = `frames x passes x s/frame / 3600`.
4. Compare local capacity against the deadline. If local cannot meet it, rent.

Worked shape: a 897-file, 134.6 h 1080p25 library is ~12.1M frames. At ~1.7 s/frame that is
~5,700 h for one pass and ~11,400 h for two — hundreds of nights. The same job on rented
consumer GPUs is roughly 950-1,800 GPU-hours.

## Throughput reference (third-party; verify with a pilot)

| GPU | 1080p video face swap | s/frame |
|---|---|---|
| RTX 3090 | ~3.7 FPS | ~0.27 |
| RTX 4090 | roughly 2x a 3090 | ~0.13-0.15 |
| Apple M4, CoreML | measured | ~1.7 |

## Prices (verified Aug-Sep 2026 — rates drift, re-check before committing)

| provider | card | $/hr | notes |
|---|---|---|---|
| Vast.ai interruptible | 4090 | 0.29-0.31 | marketplace, ~15 s reclaim notice |
| Vast.ai on-demand | 4090 | 0.33-0.39 | host-dependent reliability |
| RunPod Community | 4090 | 0.34 | managed, 99% uptime, but few vCPU / little RAM |
| TensorDock | 4090 | 0.35 | on-demand marketplace |
| RunPod Community | 3090 | 0.50 | slower card, far more vCPU and RAM |
| RunPod Secure | 4090 | 0.74 | datacenter, 99% SLA |
| Salad | 4090 | ~0.20 | consumer distributed network, least reliable |
| Lambda | A100 40GB | 1.99 | no 4090 offering; overkill for this class |

Scratch storage is a separate line item (~$0.07/GB/month on network volumes). Marketplace
tiers bill per second, which favours short and interrupted runs.

## The arithmetic that defeats intuition

**Box count buys wall-clock, not savings.** You pay for GPU-hours either way, so 10 boxes and
40 boxes cost the *same* for the same job — only the deadline moves. Choose a deadline and
size the fleet to it; there is no cheaper-by-being-slower option.

## Two ways the plan fails

1. **The GPU box can be CPU-starved.** The pipeline floor — decode, detect, encode, with no
   swapping at all — is largely CPU-side and can dominate the total. Cheap GPU instances ship
   few vCPUs, so a nominally ~12x-faster card gets throttled by decode. Mitigate with hardware
   encode/decode (NVENC/NVDEC), or prefer a slower card with more vCPU and RAM: a 3090 box
   with many vCPU can beat a 4090 box with few.
2. **The speedup is extrapolated, not measured.** Published FPS figures do not include your
   settings, resolution, footage, or enhancer. Treat them as an order of magnitude, not a plan.

## Spend ~$1 before committing ~$700

Rent ONE GPU for ONE hour, install the toolchain, and benchmark a few hundred frames with the
real settings on a real file. That converts an extrapolation into a measurement and reveals
whether the budget is a few hundred dollars or the plan is unviable — before any commitment.
Benchmark the CPU-rich slower card in the same session, since the pipeline floor may make it
the better buy.

## Data movement

Size the transfer against the **measured uplink of the machine that holds the drive**, not a
laptop on the same LAN. Input plus output (output can exceed input at high quality) is the
round trip. At a few hundred Mbps this is hours, not days — but confirm it rather than assume,
because a slow link inverts the whole cost model.

## Interruption

Marketplace interruptible tiers reclaim with ~15 s notice. That is acceptable here because
every file in a library is independent: record completion **per file** (the JSONL manifest of
`bulk-media-library-rewrites`), and an interruption becomes a requeue instead of a lost run.
This is what makes the cheap tier usable, so prefer it over paying for uptime the job does not
need.
