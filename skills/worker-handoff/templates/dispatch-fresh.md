Read <HANDOFF_PATH> first. It is the full state from the previous worker; you have no other context from it.
Verify the repo state it names (`git log --oneline -5`, `git status`) before acting. If the handoff and the repo disagree, trust the repo and say so.

Follow-up instruction from the coordinator:
<INSTRUCTION, verbatim>

Constraints: <do-not-push / paths / limits, repeated from the original task>
