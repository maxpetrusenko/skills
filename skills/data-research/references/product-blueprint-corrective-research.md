# Product blueprint corrective research pattern

Captured from the LabelCheck/alcohol-label verifier corrective pass on 2026-05-12.

Use when Max challenges whether research/spec work is “good enough,” asks for product/app direction from research, or a presearch pass risks becoming a generic summary instead of a buildable product blueprint.

## Pattern

1. **Score the existing work honestly**
   - Give a blunt presearch/product-definition score.
   - Name what was missing: user stories, edge cases, agent/workflow framing, batch semantics, UI artifacts, source anchors, wiki capture, etc.
   - Do not defend a shallow first pass.

2. **Re-anchor on official/primary sources**
   - Pull direct authoritative snippets/API docs/regulatory sections, not only broad guidance pages.
   - Convert them into a compact source spine for future rules/specs.
   - Every durable requirement should map to a source ref (`requirementRef`, CFR section, API endpoint, doc section, etc.).

3. **Turn research into a product architecture**
   - Define the actual system roles and boundaries.
   - Separate probabilistic extraction/summarization from deterministic judgment/rules.
   - Define where human authority lives.
   - For agentic products, explicitly name the agent pipeline instead of leaving it as an “app with AI.”

4. **Audit user-story coverage**
   - For each important user story, mark `satisfied`, `partial`, or `not satisfied`.
   - Name missing acceptance criteria.
   - Include scale/pathological cases, not only the happy path.

5. **Enumerate edge cases before implementation**
   - Product/domain edge cases.
   - Input/document/image/API failure cases.
   - Workflow/security/compliance cases.
   - Distinguish prototype limitations from production requirements.

6. **Create a visual artifact when the product shape matters**
   - A dense HTML artifact is often better than prose for Max-facing product/design review.
   - Include architecture diagram, workflow, UI mockup, story audit, and implementation contract.
   - Verify in browser and check console errors.

7. **Patch project docs and durable knowledge**
   - Add/update project docs so the blueprint becomes the new entry point.
   - Update wiki/source notes when research should compound.
   - Commit code/docs if working inside a repo.

## Acceptance checklist

- [ ] Existing work is scored honestly.
- [ ] Official/primary source anchors are captured.
- [ ] Product/agent architecture is explicit.
- [ ] User stories and missing acceptance criteria are covered.
- [ ] Edge cases are listed by class.
- [ ] Design/UI artifact exists when useful.
- [ ] Project docs point to the blueprint first.
- [ ] Wiki/brain/manager updated when durable.
- [ ] Tests/lint/artifact render checks run where applicable.

## Pitfall

A research report that says “reviewed sources” but does not change the spec, artifacts, or durable skill/wiki state is usually not done for Max. Research should collapse into a buildable product direction or a clear “not worth building” verdict.
