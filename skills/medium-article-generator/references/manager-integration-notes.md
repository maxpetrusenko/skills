# Manager Integration Notes

Session learning: a Hermes skill being available is not the same as an app-side article manager knowing the workflow.

## Distinction

- Hermes / CLI manager: can discover and load `medium-article-generator` after a fresh session/reset or explicit `/skill medium-article-generator`.
- Product/app article manager: only knows the workflow if its own prompt/rules include it or it reads Hermes skills directly.

## SMM Agent app-side shape observed

The completed SMM Agent implementation added article generation under dashboard routes and rules under:

- `article-agent/prompt.md`
- `article-agent/skills/source-of-truth.md`
- `article-agent/skills/medium-format.md`

For app-side reliability, mirror the Hermes skill into the app as a workflow rule such as:

- `article-agent/skills/article-generation-workflow.md`

That rule should explicitly encode:

1. Accept URL or dense text blob as input.
2. Extract source-of-truth facts before drafting.
3. Use Medium formatting rules.
4. Save durable findings to the LLM Wiki when applicable.
5. Use subagents/review passes for dense or multi-source content if the runtime supports it.
6. Return publish-ready Markdown plus title/subtitle/tags/source metadata.

## Pitfall

Do not answer "yes, the manager knows" without identifying which manager is meant. Hermes skill discovery and the app's internal article-agent rule loading are separate systems unless wired together.
