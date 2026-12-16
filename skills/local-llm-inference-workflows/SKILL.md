---
name: local-llm-inference-workflows
description: "Use when running or controlling local/structured LLM inference, including GGUF/llama.cpp quantization and grammar/regex constrained generation with Guidance. Umbrella for consumer-hardware deployment, quantization, and guaranteed structured output."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [mlops, inference, gguf, llama-cpp, quantization, structured-output, guidance]
    related_skills: [llama-cpp, outlines]
---

# Local LLM Inference Workflows

## Overview

Use this umbrella for local LLM inference and output-control workflows: efficient GGUF/llama.cpp deployment and constrained generation via Guidance.

## When to Use

- Deploying models on consumer hardware, Apple Silicon, CPU, or small GPUs.
- Converting HuggingFace checkpoints to GGUF and quantizing them.
- Running local inference without a Python runtime via llama.cpp-compatible tools.
- Guaranteeing JSON/XML/code/regex/grammar-constrained LLM output.
- Building multi-step structured generation flows with local or API backends.

## Lanes

### GGUF quantization and llama.cpp deployment

Use when the core problem is model packaging and efficient local inference. Convert to GGUF, choose quantization level, verify hardware backend, and run a small inference test.

Legacy details: `references/gguf-quantization.md`.

### Ollama GGUF imports behind gateways

Use when importing a downloaded GGUF into Ollama and exposing it through an OpenAI-compatible proxy/public tunnel. Verify the raw Ollama endpoint first, then local proxy, then public gateway; if chat output leaks ChatML/`<think>`/`<|endoftext|>`, rebuild the model with a known-good chat template from a related Ollama model and stop/restart the loaded runner before retesting. Field reference: `references/ollama-gguf-gateway-imports.md`.

### Guidance constrained generation

Use when the core problem is controlling syntax or schema: valid JSON/XML/code, regex-constrained fields, or Pythonic multi-step generation. Choose backend support deliberately.

Legacy details: `references/guidance.md`.

## Common Workflow

1. Determine whether the bottleneck is inference performance/packaging or output validity.
2. For packaging, convert/quantize and benchmark a tiny prompt.
3. For output validity, define a grammar/schema and run adversarial prompts.
4. Measure latency and correctness before integrating into an app.

## Common Pitfalls

1. **Confusing quantization with output control.** GGUF improves deployment; Guidance constrains generation.
2. **Picking too aggressive a quantization.** Smoke-test quality before committing; on 16GB-class Apple Silicon, a smaller MoE GGUF may be the operationally correct choice over a theoretically better Q4 variant.
3. **Treating `ollama create` as enough verification.** Imported GGUFs can use a bad default prompt template; smoke-test chat formatting and rebuild with a known-good template/stop-token block if special tokens leak.
4. **Assuming all backends support all constraints.** Verify Guidance backend capabilities.
5. **Skipping schema validation.** Constrained output should still be parsed/validated.

## Verification Checklist

- [ ] Correct lane selected.
- [ ] Minimal inference/constrained-generation test passed.
- [ ] Output was parsed or benchmarked as appropriate.
- [ ] Hardware/backend assumptions documented.
