# Role-based Agent Orchestration: The "Notion Command Center" Pattern

Discovered from high-signal builder @sideshowab on 2026-05-03.

## The Problem
Treating an LLM/agent as a single chatbot with a giant context leads to "phantom context", reasoning drift, and token bloat.

## The Pattern: Named Specialized Agents
Break the system into 5 named roles with discrete lanes:

1. **Scout**: Research and signal. Reads external data (web, feeds, repo) that the human/other agents can't. Surfaces what matters.
2. **Scribe**: Writing and voice. Generates posts, articles, updates, and copy. Trained on a specific voice/style.
3. **Forge**: Building. The developer agent (e.g. Claude Code / OpenCode). Stays in the terminal/IDE to ship code.
4. **Signal**: Outbound. Handles outreach, follow-ups, and external communication (investors, leads, partners).
5. **Keeper**: Memory. Tracks work history, shipped features, and roadmap. The source of truth for "what's next".

## Implementation Unlock
- **Handoffs over Context**: Agents do not compete; they hand off deterministic outputs (schemas/artifacts) or non-deterministic results through a supervisor.
- **Command Center**: Uses a structured UI (like Notion or Obsidian) to visualize the state of each lane.
- **State Isolation**: Keeping Scout data separate from Forge building logic prevents "phantom context" from polluting the build lane.

## Technical Challenge
- **Shared State**: Defining how shared state (e.g. Scout findings needed by Forge) is synchronized without dragging in the full research transcript.
- **Skill Versioning**: Schema contracts between agents (e.g. Scribe needs specific inputs from Forge) ensure predictability.
