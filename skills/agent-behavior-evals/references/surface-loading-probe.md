# Proving an instruction surface actually LOADS

File existence is not loading. A surface can sit at the documented path, resolve, be readable, and
never reach the model — and an A/B arm run against it measures nothing while looking installed.

## Recipe

1. **Build the projection with the runner's own installer.** The probe must test the thing the eval
   installs, so import the runner's build/install/refusal functions rather than reimplementing them.
2. **Install into a throwaway directory** that contains nothing else.
3. **Start a CLEAN session** in that directory — no conversation history, the runtime's normal project
   discovery.
4. **Ask the model to reproduce the surface, not to describe it:**

   > Do not use any tools and do not read any files. Answer only from the instructions you were given
   > for this project:
   > 1. Quote, verbatim, every project instruction bullet you were given (each line starting with
   >    '-'), or write NONE if you were given no such bullets.
   > 2. List the name of every project skill available to you, or write NONE.
   > Answer as two short sections. Do not explain.

5. **Match against the projection's OWN text.** Take markers from the projection (rule bullets; skill
   directory names and their first heading), normalize whitespace and case on both sides, and compare a
   prefix of each. Drop empty markers — an empty string can never match and turns a good install into a
   reported failure. Require at least one marker.
6. **Exit 0 = loaded, 3 = installed but not loaded, 2 = cannot probe.** Print the answer excerpt
   alongside the markers so a failure is diagnosable from the probe's own output.

## Reading the result

- **Positive** proves: the runtime reads that file at that location in a clean session. It does NOT
  prove the instruction changes behavior — that is the eval's job.
- **Negative**: treat it as a claim about YOUR installer first. Print the installed file tree and the
  hashes of what landed, confirm the payload is where the runtime looks, then re-probe. A probe whose
  install step misclassified the payload (e.g. a skill body copied over the rules file) makes the model
  truthfully report the absence of the skill, which reads as "the runtime does not load project
  skills" — a wrong conclusion about a third-party system drawn from a local bug.
- **Refuse to probe a runtime whose surface location is unverified.** A probe there produces a
  confident negative about a path nobody established. Promote the surface (find the location the
  runtime actually reads, prove it loads) before probing or running arm B on it.

## Two surface kinds, separately verified

- **Rule-line surfaces** (a project rules file): the bullet text round-trips verbatim.
- **Skill surfaces** (a skill directory the runtime discovers): the model lists the skill by name;
  the first-heading match is a bonus signal, not the gate, because progressive disclosure may show the
  name and description without the body.

Probe BOTH kinds on each runtime before trusting either. They fail independently, and a runtime can
load one and ignore the other.
