---
name: llm-training-workflows
description: "Use when fine-tuning or scaling LLM training, including PEFT/LoRA/QLoRA, GRPO/RL training with TRL, and PyTorch FSDP distributed training. Umbrella for choosing training strategy, reward design, sharding, and memory-efficient adaptation."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [mlops, training, fine-tuning, peft, grpo, fsdp, lora]
    related_skills: [huggingface-hub, weights-and-biases]
---

# LLM Training Workflows

## Overview

Use this umbrella to choose and implement LLM training strategies. It consolidates parameter-efficient fine-tuning, GRPO/RL training, and PyTorch FSDP distributed training into one class-level entry.

## When to Use

- The user asks to fine-tune a language model or train adapters.
- GPU memory is limited and LoRA/QLoRA/PEFT may be appropriate.
- The task involves reward functions, verifiable reasoning tasks, GRPO, PPO-like RL, or TRL.
- Training must scale across GPUs with sharding, mixed precision, or CPU offload.
- You need to decide whether to adapt a model, reinforce behavior, or distribute full training.

## Strategy Selection

### PEFT / LoRA / QLoRA

Use for efficient adaptation of 7B-70B models, multi-adapter serving, and fast iteration when training fewer than 1% of parameters is acceptable. Prefer QLoRA when memory is the bottleneck.

Legacy details: `references/peft-fine-tuning.md`.

### GRPO / RL training with TRL

Use for verifiable tasks, structured output enforcement, reasoning improvements, and domain-specific behavior shaped by reward functions. Spend most design effort on reward correctness and exploit resistance.

Legacy details: `references/grpo-rl-training.md`.

### PyTorch FSDP

Use for distributed or memory-sharded training where model/optimizer state must be spread across devices. The absorbed reference is large and documentation-derived; use it as a knowledge bank for exact APIs and patterns.

Legacy details: `references/pytorch-fsdp.md`.

## Common Workflow

1. Define the target behavior and evaluation metric.
2. Choose PEFT, RL, FSDP, or a combination based on constraints.
3. Create a tiny dataset/config smoke test.
4. Run a minimal training pass before long jobs.
5. Log metrics and artifacts.
6. Validate the trained model on held-out prompts/tasks.

## Common Pitfalls

1. **Using RL before SFT/PEFT is stable.** Start with supervised adaptation unless reward learning is clearly needed.
2. **Reward hacking.** GRPO rewards must be tested against adversarial examples.
3. **Overusing full distributed training.** PEFT may solve the task cheaper.
4. **Skipping tiny smoke tests.** Long GPU jobs should not be the first validation.
5. **Ignoring checkpoint compatibility.** Decide adapter/full checkpoint format up front.

## Verification Checklist

- [ ] Training strategy matches data, hardware, and target behavior.
- [ ] Minimal run completed.
- [ ] Metrics and artifacts logged.
- [ ] Evaluation includes held-out or adversarial examples.
