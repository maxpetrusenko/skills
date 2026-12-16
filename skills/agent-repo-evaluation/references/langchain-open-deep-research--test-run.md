# Reference: Testing langchain-ai/open_deep_research

Testing a langchain-ai/open_deep_research clone with DeepSeek LLM + no paid search.

## Cloning and install

```bash
mkdir -p /tmp/dr-test-odr && cd /tmp/dr-test-odr
git clone --depth 1 https://github.com/langchain-ai/open_deep_research.git .
python3 -m venv venv && source venv/bin/activate && pip install --quiet -e .
```

## Entry point

The graph is **already compiled** at import time. Do NOT call `.compile()` again:

```python
from open_deep_research.deep_researcher import deep_researcher
graph = deep_researcher  # NOT: deep_researcher.compile()
```

## Model: langchain-deepseek via `deepseek:` prefix

Use the `deepseek:` prefix in model config strings — this routes to `langchain_deepseek.ChatDeepSeek`:

```python
MODEL = "deepseek:deepseek-chat"
```

This works because `init_chat_model("deepseek:deepseek-chat")` → `langchain_deepseek.chat_models.ChatDeepSeek`.

## API key routing

`get_api_key_for_model()` in the codebase only handles `openai:`, `anthropic:`, `google:` prefixes — not `deepseek:`. The fix: use `GET_API_KEYS_FROM_CONFIG=true` with an explicit `apiKeys` dict:

```python
config = {
    "configurable": {
        # ... model settings ...
        "GET_API_KEYS_FROM_CONFIG": True,
        "apiKeys": {
            "DEEPSEEK_API_KEY": DEEPSEEK_API_KEY,
        },
    }
}
```

Set `DEEPSEEK_API_KEY` in the process env before importing the agent module.

## Search config

For zero-cost testing with no paid API keys:

```python
"search_api": "none",  # disables web search; agent uses only LLM knowledge + think_tool
```

Other valid values: `"tavily"`, `"openai"`, `"anthropic"`.

## Full runner pattern

```python
import asyncio, os
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")

from open_deep_research.deep_researcher import deep_researcher
import uuid

QUERY = "..."

MODEL = "deepseek:deepseek-chat"

async def main():
    graph = deep_researcher  # already compiled
    result = await graph.ainvoke(
        {"messages": [{"role": "user", "content": QUERY}]},
        config={
            "configurable": {
                "research_model": MODEL,
                "research_model_max_tokens": 8192,
                "summarization_model": MODEL,
                "compression_model": MODEL,
                "final_report_model": MODEL,
                "search_api": "none",
                "max_concurrent_research_units": 3,
                "max_researcher_iterations": 4,
                "max_react_tool_calls": 8,
                "allow_clarification": False,
                "thread_id": str(uuid.uuid4()),
                "GET_API_KEYS_FROM_CONFIG": True,
                "apiKeys": {"DEEPSEEK_API_KEY": DEEPSEEK_API_KEY},
            }
        },
    )
    return result["final_report"]

report = asyncio.run(main())
```

## Common errors

| Error | Cause | Fix |
|-------|-------|-----|
| `'CompiledStateGraph' object has no attribute 'compile'` | Called `.compile()` on already-compiled graph | Use `deep_researcher` directly |
| `invalid_request_error: response_format type unavailable` | OpenAI client sends `json_schema` format — DeepSeek only accepts `json_object` | Use `deepseek:` prefix (langchain_deepseek handles this) |
| `Authentication Fails` (deepseek key rejected) | `get_api_key_for_model` doesn't know `deepseek:` prefix | Use `GET_API_KEYS_FROM_CONFIG=true` + `apiKeys` dict |

## On `SearchAPI.NONE`

With `search_api: "none"`, the researcher has no web search tool — it relies entirely on the LLM's trained knowledge. Useful for testing the graph structure and report quality from LLM knowledge. Real research queries require a live search provider (Tavily, DuckDuckGo, etc.).

## Timing

A self-knowledge query (no search) completes in ~2 min with `max_researcher_iterations=4`, `max_react_tool_calls=8`. Live search runs will be longer; timebox at 13 min.
