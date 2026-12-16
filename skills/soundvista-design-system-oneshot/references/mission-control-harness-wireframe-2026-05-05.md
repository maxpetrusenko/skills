# Mission Control Harness Wireframe — SoundVista Reference

Date: 2026-05-05

## Trigger

Max corrected a design direction during a Mission Control/Hermes harness wireframe session:

- Use SoundVista designs as the visual source.
- Do not start from a fresh generic set of “9 views.”
- Improve the existing information architecture instead of replacing it.

## Reusable lesson

When Max asks for a wireframe/prototype and references SoundVista, the right move is:

1. Load `soundvista-design-system-oneshot` and inspect current SoundVista tokens/components/diffs.
2. Keep the existing product/IA thinking if it is useful.
3. Restyle and restructure using SoundVista primitives instead of generic SaaS/dashboard chrome.
4. Make the artifact editable and iteratable.
5. Preserve real controls and context/state concepts; do not make decorative overlays.

## SoundVista visual vocabulary used

- Dark green shell background.
- Radial green/gold glows.
- Glass panels with soft inner shadow.
- Neue Regrade typography from SoundVista font assets.
- Pill/state badges with green/gold/red/cyan status colors.
- Route/workbench framing rather than page-dashboard framing.

## Harness object model captured

```text
Harness
  -> selected project
    -> selected view/lens
      -> preview / files / tasks / wiki / agents / access
        -> chat receives selected context
          -> controller creates scoped task packet
            -> worker host executes inside allowed paths
              -> proof returns to Mission Control
```

## Important UI/product requirements from session

- Top harness/controller stays visible above workers/projects.
- Chat is not detached; it knows the selected project, route, files, task, screenshot/DOM/log context, and permission scope.
- Center pane can run a live project preview, not just static tasks.
- Project-specific modules mount into the workbench. For `social-poster`, first-class modules include post generation, reply triage, X evidence logs, Medium/article artifacts.
- Filesystem tree is a first-class lens; Notion-style menus are insufficient alone.
- Agent/host topology must be visible: main/Hermes, maxiclaw, uniclaw, Contabo/Coolify.
- Permissions/ownership must be visible: owner, host, allowed paths, write scope, gate, proof path, blocked reason.
- Production/external actions remain request-only until adapters, rollback/proof, and explicit approval exist.

## Artifact created in session

`/Users/maxpetrusenko/Desktop/Projects/mission-control/artifacts/wireframes/harness-soundvista-v1/index.html`

README:

`/Users/maxpetrusenko/Desktop/Projects/mission-control/artifacts/wireframes/harness-soundvista-v1/README.md`

Factory run:

`/Users/maxpetrusenko/Desktop/Projects/mission-control/runs/run_20260505T200543830Z_mission-control-harness-ui.md`

## Pitfall

Do not respond to “generate me a wireframe” by producing unrelated variants if Max has already given a preferred design source. The task is not visual brainstorming; it is design-system application plus IA improvement.
