# Agent-first marketplace design research pattern

Use when a user asks to think through or design a marketplace/service-booking app where an agent mediates demand, supply, booking, payments, and operations.

## Proven workflow

1. Inspect local product context first:
   - repo structure and package scripts
   - schema/store/API files
   - existing docs, mocks, task lists
   - local seed/store data for real demand/supply shape
2. Load product-thinking and planning skills before synthesizing:
   - office-hours / startup forcing questions
   - writing-plans
   - agent-research-workflows
   - subagent-driven-development if parallel research is useful
3. Spawn focused research lanes instead of one giant generic pass:
   - marketplace/product wedge and risks
   - repo/data/API/UI gap inspection
   - messaging/agent operations and channel constraints
   - GTM/channel research for the target geography/audience
4. Synthesize into an execution artifact, not just advice:
   - hard product stance
   - existing context summary
   - MVP wedge
   - core journeys
   - data model gaps
   - state machine
   - UI sequencing
   - GTM plan
   - metrics
   - vertical build plan
   - improved master prompt for subagents
5. Update the project task list so the artifact affects future work.

## Pattern learned from Tantra Studio

For sensitive/regulated-ish service marketplaces, do not default to a broad public directory. Often the correct v1 is a managed, agent-assisted concierge that proves one complete transaction loop:

inbound message -> structured intake -> vetted match -> private offer -> slot hold/recheck -> on-platform payment -> practitioner confirmation -> prep -> follow-up/safety feedback.

The first success metric should be transaction completion, not browsing or profile views.

## Pitfalls

- Building public search/map UI before the booking/payment loop works.
- Letting freeform service markdown become booking truth. Use structured packages/inventory.
- Ignoring payment processor/category risk until late.
- Treating safety/consent as copy instead of product state.
- Forgetting disintermediation risk when conversations happen on WhatsApp/Telegram.
- Producing research without saving a working brief in the repo.
