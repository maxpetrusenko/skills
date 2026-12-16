---
name: mlops-evaluation-workflows
description: "Use when evaluating, benchmarking, or tracking ML/LLM experiments: lm-eval-harness benchmark runs, custom/API tasks, W&B experiment logging, sweeps, artifacts, and model-registry evidence."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [mlops, evaluation, benchmarks, lm-eval-harness, wandb, experiment-tracking]
    related_skills: [evaluating-llms-harness, weights-and-biases]
---

# MLOps Evaluation Workflows

## Overview

Use this class-level umbrella when the job is to measure model behavior or preserve experiment evidence. It absorbs the narrow `evaluating-llms-harness` and `weights-and-biases` roots into one workflow: define the evaluation question, run the benchmark or experiment, log reproducible metadata, and report grounded results.

The original packages are archived unchanged because they carry sizeable tool-specific reference banks for lm-eval-harness and W&B.

## When to Use

- Running standard LLM benchmarks such as MMLU, GSM8K, ARC, TruthfulQA, or custom lm-eval-harness tasks.
- Evaluating an OpenAI-compatible API, local vLLM/llama.cpp server, or HuggingFace model.
- Designing custom tasks, few-shot settings, distributed evaluation, or API evaluation runs.
- Logging training/eval metrics, artifacts, sweeps, tables, reports, or model registry entries in Weights & Biases.
- Comparing experiment runs and needing reproducible evidence rather than a prose-only result.

## Lanes

### lm-eval-harness benchmark lane

Use when the primary artifact is a benchmark score. Decide model backend, task list, few-shot count, batch size, seeds, output path, and whether API or local inference is the right route. Start with a one-task smoke test before a full suite.

Key checks:

- installed `lm_eval` version and model backend;
- task names resolve;
- API credentials/URLs are secret-safe and not printed;
- result JSON is saved and included in the final report;
- failures distinguish task config errors, model loading errors, and rate limits.

### W&B experiment tracking lane

Use when the primary artifact is an auditable experiment record. Initialize the project/entity, log config and metrics, attach artifacts/checkpoints/data, and link the run URL in the final answer.

Key checks:

- `wandb status` or login state verified;
- run config captures model/data/code versions;
- artifacts use stable aliases and meaningful names;
- sweeps specify search space and stop criteria;
- private/public visibility matches user intent.

## Common Workflow

1. Write the measurement question in one sentence.
2. Choose the lane: benchmark score, experiment tracking, or both.
3. Run a small smoke test and fix backend/task/auth issues.
4. Run the real job with outputs saved to deterministic paths.
5. Log or package results with config, versions, seeds, and commands.
6. Report scores with caveats and links/paths from real tool output.

## Common Pitfalls

1. Treating a benchmark run as valid without saving raw result JSON.
2. Comparing scores from different task revisions, prompt templates, few-shot counts, or tokenization settings.
3. Printing API keys or W&B tokens while debugging auth.
4. Logging metrics without config/model/data provenance.
5. Starting a full distributed run before a one-task smoke test passes.

## Verification Checklist

- [ ] Evaluation question and metric are explicit.
- [ ] Backend/model/task/config versions recorded.
- [ ] Smoke test passed before expensive full run.
- [ ] Raw result file, W&B run URL, or artifact path captured.
- [ ] Final report distinguishes measured results from interpretation.
