# Agent Memory & Orchestration Patterns (2026-05-03)

Extracted from high-signal builder threads on X.

## Durable Memory: The Evidence Trail
*Source: @TrentDoney (BrainCore)*

To turn "the agent remembered something" into "we can trust why it remembered it," use a structured "Evidence Trail" unit:
1. **Symptom**: What was the initial problem/trigger?
2. **Hypothesis**: What did the agent think was happening?
3. **Attempted Fixes**: What was tried?
4. **Final Fix**: What actually worked?
5. **Verification**: How was it proven?
6. **Evidence**: What artifacts/logs back this up?

**Lifecycle Intelligence**: Track metadata like salience, strength, stability, support count, and contradiction count. When a new high-salience observation contradicts a stable fact, trigger a re-eval rather than silent decay.

## Orchestration: Deterministic Boundary Memoization
*Source: @xeroaievo (Evo)*

Scaling skill counts (12-15+ concurrent skills) without "prompt melting" or high token costs:
1. **Isolation Architecture**: Maintain tight state isolation between skills.
2. **Deterministic Boundaries**: Use fixed schemas for skill handoffs where the result is a "known known."
3. **Memoization**: Memoize these handoffs to bypass reasoning passes.
4. **Lazy Reasoning**: Route only non-deterministic routing decisions through the supervisor.
5. **Impact**: Can cut token costs by ~40% and prevent "phantom context" bugs.
