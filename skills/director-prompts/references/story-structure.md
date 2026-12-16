# Story → shot sequence for AI video (15–60 s)

Purpose: turn a story into a shot list that a generated sequence can actually hold, so the result
reads as a scene rather than a reel of pretty clips. Written for Seedance 2.5 (Higgsfield),
Veo 3.x and Kling 3.0, one location, one to two characters, 15–60 s total.
Citations `[S#]` resolve in §7. Full page captures live in `research/refs/direction/story/`.

---

## 1. The smallest useful story unit

**A beat is a change, not an event.** Save the Cat: a beat is "a significant story moment that
changes the direction of the plot, reveals new information, or shifts the emotional stakes" [S12];
MasterClass: "a beat is a moment that propels the story forward and compels the viewer to take
stock of what could happen next" [S13]. Beats are the unit you shoot; a beat sheet is just those
beats in order as bullet points [S14].

**The diagnostic test.** Ciaro's collapse test: pause at 10, 20, 30, 45, 60 s and write what has
*changed* — "a new goal, an obstacle, a revelation, a decision, a shift in power, a new question, a
consequence. If your notes only describe new locations, camera angles, or visual spectacle, the
sequence is changing images without advancing a story" [S18].

**Write this one line first, before any prompt exists:**

```
WHO: <one character, one want>
WANTS: <a concrete, filmable want>            → must be visible as action, not narration [S18]
BLOCKED BY: <what resists, ideally in the same room>
DOES: <the decision made on screen>           → the turn [S18]
CHANGES: <the measurable state of the world at the end vs the start>
```

If `CHANGES` can't be seen in a single image, the piece is not yet a scene. For 15–60 s, one
character, one want, one change is the whole budget — shorts give you "moments", so the setup has to
be carried by "visual shorthand" rather than by scenes of exposition [S17]. Structure proportion,
if you need a default for 30–60 s: roughly 25% setup / 50% confrontation / 25% resolution [S17] —
a guideline from short-film craft, not a rule (§7).

**Why a mini-unit rather than an act.** Gulino's sequence approach: each sequence "is a short film
which mirrors the structure of a complete film", but sequences only *partly* resolve their conflict
— and the partial resolution is what makes the audience want the next one [S15]. The original
practice came from one-reel distribution, where every reel needed its own climax [S16]. A 30 s AI
piece is one sequence: it needs a beginning, a middle and a partial (not total) resolution.

---

## 2. Beats → shots

Rules that decide shot count and shot order:

1. **Start with the script, not the camera.** "Break down the scene for emotional beats and story
   purpose before deciding on shot types" [S2].
2. **A beat needs at least one shot; a shot with no beat change is decoration.** "Think in coverage,
   not just hero shots" [S2].
3. **Cover each beat with up to three kinds of material**: *orientation* (where are we / what is
   happening), *evidence* (the detail that proves the change), *response* (how a character reacts or
   decides). "A revelation without evidence feels arbitrary. Evidence without a response feels
   emotionally empty. A response without orientation can be confusing." [S18]
4. **Coverage order is wide → tight** (master, then mediums, then singles, then inserts/cutaways)
   [S25], the "V" strategy: "start with the widest shots, then progressively move closer and closer
   to the subjects" [S1], "shooting a wide or master shot of the scene, then getting close-ups on
   each character" [S26]. The order exists so that each subsequent setup *removes* elements from an
   already-solved room instead of relighting from scratch [S25] — in AI terms, so that every later
   shot inherits the geometry and light you established in shot 1.

**Shot vocabulary and the job each size does** — establishing shot: "a shot at the head of a scene
that clearly shows us the location of the action" [S4]; master: "establishes geography, blocking, and
performance continuity… often the foundation of any coverage plan" [S5]; close-up: "highlights
emotional performance" [S5]; insert: "a close-up of a prop or action… helps tell story details and
allow editors to bridge cuts or compress time" [S5]; reaction: "a shot of a character responding to
something said or done" [S5].

### Worked example — 30 s, 7 shots, one location, one character, one prop

Story line: *A widower who still sets two cups of tea at dawn does not drink the second one today.*
Location: kitchen, dawn. Axis: the table (he sits screen-right of it, the empty chair screen-left).
Light: key from the window, camera-left, in every shot. Runtime: 30 s over 7 shots = ~4.3 s/shot.

| # | TC | Beat (what changes) | Size | Angle | Movement | Why this shot exists |
|---|---|---|---|---|---|---|
| 1 | 0:00–0:05 | Orientation: alone, dawn, two cups already on the table | Wide / master | Eye level, side-on to the table | Static (or 5 cm push) | Declares place, the chair, the axis, and light direction once. Every later shot inherits it [S4, S5, S25] |
| 2 | 0:05–0:09 | Plant: the second cup is set opposite the empty chair | Insert (hands + cup) | High, 45° down the table | Static | The plant: "the plant is the introduction" [S10]; plants belong in story beats, not in stray description [S10, S11] |
| 3 | 0:09–0:13 | Response: he sits and looks at the chair | Medium (3/4) | Eye level, on his side | Static | Fixes his gaze vector frame-left so shot 4 matches it [S6, S8] |
| 4 | 0:13–0:16 | Evidence: the empty chair, steam still rising from cup 2 | Tight medium | Eye level, reverse of shot 3, camera still on one side of his eyeline | Static | The evidence half of the eyeline pair: eyeline matching "can mean clearly defining where each person is looking" [S9], and the pair is what makes a cut read as one space [S6, S8] |
| 5 | 0:16–0:21 | **The turn**: he reaches for cup 2, stops, hand returns to the table | Close-up, face + near hand | Eye level, 3/4 | Static, 8–10 s hold possible; slow 3% push | The decision beat. The turn needs the most time — the beat map allots "force a decision or escalation" and then "hold long enough for the audience to register it" [S18] |
| 6 | 0:21–0:26 | Payoff: cup 2 goes down the sink | Insert, tight | Slightly low, over the sink | Static | Visible change of state; a payoff should carry "new information about the characters" [S10], not a repeat |
| 7 | 0:26–0:30 | New state: one cup, empty chair, him standing | Wide — **same framing, lens, light as shot 1** | Eye level, side-on | Static | Repeating the opening frame makes the change legible in one glance: "a final image that completes the progression" [S18] |

Locked strings pasted into every prompt for this scene: same lens/focal length/grade, wardrobe, cup
colour, kettle, chair position, window light direction, and time of day. A working AI-film workflow
does exactly this — one "GLOBAL LOOK – LOCKED, APPLIES TO EVERY SHOT" block, shot-type headers with
explicit timecodes, and reused camera presets "so all cuts match" [S21].

**The same list as a montage** (what to avoid): drop shots 1 and 7, replace shots 3–4 with a drone
push over the kitchen, add a slow-motion milk pour. Every image is now prettier and nothing changes —
"the imagery changes, but the dramatic situation does not" [S18].

**Shot-count arithmetic.** A 2-minute AI short runs "15 to 25 shots depending on pacing" [S19] →
≈4.8–8 s/shot. Kling exposes 3–15 s control for a single shot, extendable in 4–5 s increments [S20].
Seedance 2.5 can take one 30 s generation containing 15 timed shots in a single prompt [S21]. Use
those numbers as ceilings, not targets: 7 shots in 30 s (§2 table) sits inside all three, and a
generator that loses identity after ~5 s is better served by 5–6 shots than by 15.

---

## 3. Coverage discipline: load-bearing vs decoration

**Load-bearing (must exist):**
- One **orientation** shot at the head of the location [S4, S5].
- The shot that carries each **change** — usually the response, not the action [S18].
- The **insert** that plants an object and a second that pays it off [S10, S11].
- One **reaction/response** shot at the turn. "While the information of the scene can be heard in
  the dialogue, how the audience should feel about the information is being communicated through the
  reaction shots" [S3]; reaction shots "suggest what the viewer themselves should be feeling" and
  "allow the viewer a moment to digest things as they occur" [S27]; they are "essential for emotional
  storytelling, pacing, and editorial rhythm" [S5]. Without one, the emotional beat has no landing
  place [S3].
- The **final image** that closes the change [S18].

**Decoration (cut without loss):** a second wide that repeats the first; extra angles on a beat that
already has one; "hero shots" [S2]; beauty coverage of the location with no beat attached; any shot
whose justification is "looks good" — that is the definition of the montage problem (§5).

**Reaction-shot triggers** — add a response shot when: information lands on a character, a decision
is made, a power shift occurs, or the audience needs a beat of digest time [S18, S27]. In a 30 s
piece that is usually 1–2 reaction shots, and one of them should be the last thing before the turn
resolves [S18].

---

## 4. Continuity and spatial rules that stop the AI look

1. **Establish the axis, then stay on one side of it.** "We need to imagine a line between the two
   characters. This is called the axis of action. Then we need to keep the camera on one side of that
   line." Crossing it makes the two characters "look as if they are facing in the same direction" —
   the shot no longer cuts into the same space [S6]. Keeping the camera on one side "preserves screen
   direction… Alex will always be on the left side of the screen. Ben will always be on the right"
   [S7]. The axis can also run between a character and an object they interact with [S7] — in the §2
   example it runs between the man and the empty chair.
2. **Legitimate ways to change the line** (use one, never a hard jump across): add a long/wide shot of
   the whole scene; insert a cutaway or B-roll shot; insert a close-up detail; or let the camera
   itself track or arc *across* the line [S6]. In AI terms: make the line change a deliberate, named
   shot in the list, because the generator will not do it for you.
3. **Eyeline match.** "The gaze of the character in one shot has to line up with the person or thing
   they're looking at in the next shot"; if one character is higher, the taller looks down and the
   shorter looks up [S6]. The eyeline match is "directly connected to the 180-degree rule… staying on
   one side… ensures that Character A will always appear to be looking screen right, Character B…
   screen left" [S8].
4. **Looking space / nose room**: frame "more space in the direction they are looking" [S6].
5. **Screen direction for movement**: "If a character is moving, the axis is the direction they are
   moving" [S6] — a subject walking screen-right in shot 3 cannot walk screen-left in shot 4 without a
   line change [S6, S7].
6. **One light direction per location, written once and repeated.** Continuity is what grounds the
   viewer "in both time and space" [S9]; a wide "forces you to solve the whole room at once" and
   every later setup then removes from that solution [S25]. Generators don't do this themselves:
   "lighting flickers… characters subtly change proportions. Backgrounds shift. These issues arise
   because the system lacks persistent state" [S22], and models "have no memory between shots" [S23].
7. **Props, furniture and set dressing drift between shots unless they are stated.** Continuity
   includes "making sure that items like props or costumes stay consistent from scene to scene" [S9],
   and "narrative continuity — props, time of day, and story state that match what came before. Break
   any of these and the illusion collapses. The viewer may not name what's wrong, but they feel it"
   [S23]. Fix: freeze a location sheet (furniture listed by position, window side, time of day) and
   re-state the visible set in every shot prompt [S21]; lock characters with a reference/identity
   system trained once and reused (Higgsfield Soul ID, 20+ photos, "the step that prevents a face
   from drifting between scene one and scene ten" [S19]; Kling's All-in-One Reference / Element
   Library for the same job [S20]). Note Kling's own "102% performance improvement" figure is vendor
   marketing, not craft evidence [S20] (§7).
8. **Blocking before generation.** Storyboard the scene as a 4/6/8-frame sequence per scene first —
   "this locks the blocking, the character position, and the spatial logic before any video
   generation starts" [S19].
9. **Ground the camera.** "Every movement has motivation… AI video often ignores this, resulting in
   camera motion that feels floaty or disconnected from the scene" — pick "a single, simple movement
   that supports that intention" and repeat it across shots rather than varying it [S24].

---

## 5. Why AI video reads as a montage, and the specific fix

| Symptom | Mechanism | Fix |
|---|---|---|
| Each shot is beautiful and unrelated | Shots chosen as hero images instead of coverage about beats [S2]; "the imagery changes, but the dramatic situation does not" [S18] | Write the beat name and a why-this-exists that is not "looks good" for every row of the shot list [S2, S18] |
| Nothing accumulates; interest dies ~10 s | The first image makes a promise and "the following shots only repeat the same promise. Nothing changes, so the audience has no reason to keep watching" [S18] | Map 0–5 / 5–15 / 15–30 / 30–45 / 45–55 / 55–60 s to dramatic jobs (present / want / resistance / decision / consequence / resolution) [S18] |
| Reveals don't land | No reaction shot, so the audience is never told how to feel about information it can hear [S3]; reaction shots are also the digest time [S27] | One response shot per change, tightest framing at the turn [S5, S18, S27] |
| A planted object never returns | No payoff; "if you plant an idea you need to pay it off" [S10], and payoffs should carry new information [S10] | Tag every plant in the outline and give its payoff its own shot [S11]; in a 30 s piece, one plant, one payoff |
| The space is incoherent — people look the wrong way, rooms flip | Camera crossed the axis, or the axis was never stated [S6, S7]; eyelines don't match [S8, S9] | State the axis in the shot list, keep every camera on one side, and name any line change as an inserted wide/cutaway/insert/tracking shot [S6] |
| Lighting, wardrobe and furniture drift | Generation has no persistent state and no memory between shots [S22, S23]; props/costume continuity is exactly what the audience is most sensitive to [S9, S23] | Locked global look block + location sheet + character reference in every prompt [S19, S21] |
| Cuts feel like separate clips rather than one scene | No shared framing/grade/lens between shots; motion unmotivated and varied [S24] | Reuse the same camera presets, lens, focal length and grade in every prompt "so all cuts match" [S21]; one simple motivated move per shot, repeated [S24] |
| The piece ends without registering | No final image that completes the progression [S18] | Bookend: same framing as the opening shot, changed content [S18] |

---

## 6. Pre-generation checklist

Run this against the shot list before spending a generation.

1. [ ] The one-line `WHO / WANTS / BLOCKED BY / DOES / CHANGES` exists, and `CHANGES` is visible in one image [S18].
2. [ ] Every shot is labelled with a beat name, and the "why" is a story function — not "looks good" [S2, S18].
3. [ ] Opening shot orients the space before any close-up [S4, S5].
4. [ ] Every beat that changes what the audience knows has an evidence shot or a response shot [S18].
5. [ ] At least one reaction/response shot sits on the turn, at the tightest framing in the list [S3, S5, S27].
6. [ ] Exactly one plant with a matching payoff; the payoff shot shows a changed state [S10, S11].
7. [ ] Axis written down, and every camera position in the list is on the same side of it [S6, S7].
8. [ ] Each character's gaze points the same screen direction in all their shots; looking space present [S6, S8].
9. [ ] Screen direction of any movement is consistent, or the line change is an explicit inserted shot [S6, S7].
10. [ ] Light direction, time of day, lens, focal length and grade are one locked string pasted into every prompt [S21, S25].
11. [ ] Location sheet and character reference are frozen; every visible prop/furniture item is listed in the prompts [S19, S20, S23].
12. [ ] Camera movement is single, motivated and repeated rather than varied [S24].
13. [ ] First and last shot share framing/lens/light so the change reads as change [S18].
14. [ ] Duration arithmetic: shot durations sum to the target, and each shot is inside the model's usable single-shot length (≈3–15 s Kling [S20]; 15 timed shots in a 30 s Seedance prompt is a ceiling, not a default [S21]).
15. [ ] Read the bare shot list with the images hidden: can a stranger say what changed? If not, the montage is in the list, not the render [S18].

---

## 7. Sources

Local captures (full pages, as extracted): `research/refs/direction/story/*.md`.
Primary AI-video practitioner material already in-repo: `research/27-seedance25-higgsfield-playbook.md`
and `research/refs/rourke/transcript.txt`.

| # | Source | URL | Supported in this doc |
|---|---|---|---|
| S1 | StudioBinder, *A Beginner's Guide to Film Coverage* | https://www.studiobinder.com/blog/film-coverage/ | Coverage definition; the "V" strategy (wide → tight); 180-degree rule as the rule uniting coverage types |
| S2 | StudioBinder, *What is a Shot List?* | https://www.studiobinder.com/blog/what-is-a-shot-list-example/ | "Start with the script, not the camera"; "Think in coverage, not just hero shots"; shot list translates story into execution |
| S3 | StudioBinder, *The Reaction Shot* | https://www.studiobinder.com/blog/what-is-a-reaction-shot-definition/ | Reaction shots communicate how the audience should feel about information |
| S4 | StudioBinder, *Guide to Camera Shots: Shot Sizes* | https://www.studiobinder.com/blog/types-of-camera-shots-sizes-in-film/ | Establishing shot definition and job |
| S5 | HowToFilmSchool, *Coverage* | https://howtofilmschool.com/dictionary/coverage-film/ | Coverage definition; master/OTS/insert/reaction jobs; reaction "essential for emotional storytelling" |
| S6 | Learn About Film (Tom Barrance), *The 180 Degree Rule, Looking Space and Eyeline Match* | https://learnaboutfilm.com/film-language/sequence/180-degree-rule/ | Axis of action; crossing the line; the four legitimate ways to change the line; eyeline match; nose room; moving-subject axis |
| S7 | Filmmakers Academy, *180-Degree Rule* | https://www.filmmakersacademy.com/glossary/180-degree-rule/ | Rule preserves screen direction and left/right positions; axis can connect a character and an object |
| S8 | Filmmakers Academy, *Eyeline Match* | https://www.filmmakersacademy.com/glossary/eyeline-match/ | Eyeline match is directly connected to the 180-degree rule; consistent look directions screen-left/right |
| S9 | Adobe, *What is continuity editing in film?* | https://www.adobe.com/creativecloud/video/hub/ideas/what-is-continuity-editing-in-film.html | Continuity as grounding in time and space; eyeline matching; props/costumes consistent scene to scene |
| S10 | No Film School, *Plant and Payoff* | https://nofilmschool.com/plant-and-payoff-in-screenwriting | Plant = introduction, payoff = what happens later; plants belong in story beats; payoffs carry new information |
| S11 | Final Draft, *How to Put Setups and Payoffs in Your Scripts* | https://www.finaldraft.com/blog/how-to-put-setups-and-payoffs-in-your-scripts | Insert setups/payoffs at the outline/beat-sheet stage; balance setups against payoffs |
| S12 | Save the Cat, *A Writer's Guide to Beats and Beat Sheets* | https://savethecat.com/about-the-beats/a-writers-guide-to-beats-and-beat-sheets | Beat definition (changes direction, reveals information, shifts stakes); beats build scenes/sequences |
| S13 | MasterClass, *What Is a Beat in Screenwriting* | https://www.masterclass.com/articles/what-is-a-beat-in-screenwriting | Second, independent definition of a beat as forward propulsion |
| S14 | John August, *WTF is a beat sheet?* | https://johnaugust.com/2010/wtf-is-a-beat-sheet | Beat sheet = outline, one bullet per major plot point |
| S15 | The Story Department, *The Sequence Approach* | https://www.thestorydepartment.com/the-sequence-approach/ | Gulino: 8 sequences; each sequence mirrors a complete film but only partly resolves; audience-experience framing |
| S16 | Film Courage interview with Paul Joseph Gulino (Chapman) | https://filmcourage.com/2019/04/09/8-sequence-approach-to-writing-a-screenplay-by-chapman-professor-paul-joseph-gulino/ | Origin of sequences in one-reel distribution; each reel needed a climax |
| S17 | Story-boards.ai, *Writing a Short Film Script in Three Acts* | https://www.story-boards.ai/content-hub/blog/writing-a-short-film-script-in-three-acts | 25/50/25 proportion; shorts get "moments", so use visual shorthand |
| S18 | Ciaro, *Why AI Films Collapse After 10 Seconds—and How to Fix the Next 50* | https://ciaro.pro/blog/10-second-collapse-problem-ai-films | Collapse diagnosis; the "write what changed" test; 60 s beat map; orientation/evidence/response coverage triad; weak-vs-structured montage example; bookend final image |
| S19 | Higgsfield, *How to Make a Short Film With AI* | https://higgsfield.ai/blog/ai-short-film-pipeline | 15–25 shots per 2-minute short; storyboard-first locks blocking/position/spatial logic; Soul ID identity lock; set genre/lighting/lens per shot instead of Auto |
| S20 | Kling AI, *8 Common Text-to-Video Mistakes* | https://kling.ai/blog/ai-video-troubleshooting-guide-mistakes | "Fragmented clips create a jarring experience"; 3–15 s single-shot duration; extension in 4–5 s steps with "Zero Model Drift"; All-in-One Reference for subject stability |
| S21 | Rourke Heath, *Seedance 2.5 Tutorial: My Full Cinematic AI Film Workflow* (YouTube `MY6f9xnYOwU`; captured in-repo, see playbook above) | https://www.youtube.com/watch?v=MY6f9xnYOwU | One 30 s Seedance prompt holding 15 timed shots; locked global look block; shot-type headers + timecodes; reused presets/lens/grade "so all cuts match" |
| S22 | GMI Cloud, *Why AI video generation breaks without structured workflows* | https://www.gmicloud.ai/en/blog/why-ai-video-generation-breaks-without-structured-workflows | Loss of continuity = characters change proportions, backgrounds shift, lighting flickers; cause is absent persistent state |
| S23 | Induce AI, *Why AI Video Breaks Continuity and How to Fix It* | https://getinduce.com/blog/why-ai-video-breaks-continuity-and-how-to-fix-it/ | Narrative continuity (props, time of day, story state); models have no memory between shots; the viewer feels the break |
| S24 | BudgetPixel, *Why AI Videos Feel Fake—and How Consistency Changes Everything* | https://budgetpixel.com/blog/why-ai-videos-feel-fakeand-how-consistency-changes-everything | "Every movement has motivation"; unmotivated AI camera motion feels floaty; pick one simple movement and repeat |
| S25 | Soundstripe, *Master Shot* | https://www.soundstripe.com/blogs/master-shot | Wide → tight coverage order (master, mediums, singles, inserts/cutaways); a wide forces you to solve the whole room at once |
| S26 | PremiumBeat, *A Beginner's Guide to Shooting Coverage* | https://www.premiumbeat.com/blog/shooting-coverage-film-project/ | "V Coverage": wide/master first, then close-ups, used in most two-person dialogue scenes |
| S27 | Film Editing Pro, *Why Reaction Shots Do More Than Convey Emotion* | https://www.filmeditingpro.com/why-reaction-shots-do-more-than-convey-emotion/ | Three functions of a reaction shot: suggest what the viewer should feel; give digest time; editorial flexibility |

**Professional consensus vs one author's opinion**

- *Long-standing craft consensus* (introduced across multiple independent sources, film-school
  standard, not attributable to one writer): the axis of action and the 180-degree rule, eyeline
  match and looking space, screen direction, establishing/master shot first, wide-to-tight coverage
  order, insert and reaction as core coverage tools, and the plant-and-payoff principle
  [S6, S7, S8, S9, S25, S26, S5, S10].
- *One author's framework, useful as a scaffold*: the 60-second beat map and the
  orientation/evidence/response triad [S18] — the author explicitly calls it "a diagnostic scaffold…
  not a mandatory formula". The 25/50/25 act split [S17] is a short-film blog guideline, not
  consensus. Gulino's eight-sequence count [S15, S16] is a template derived from one-reel-era
  practice; his own book's examples do not all use eight sequences.
- *Practitioner-specific method, not a standard*: 15 shots inside a single 30 s Seedance prompt and
  the preset-reuse "skill" that enforces it [S21] come from one creator's sponsored tutorial — the
  structure is sound and matches the continuity rules above, but treat the shot count as a ceiling.
- *Vendor material — marketing, not evidence*: Kling's reference systems and its "102% performance
  improvement" figure [S20], and Higgsfield's settings/tooling recommendations [S19], are published
  by the vendors whose products they describe. Their craft advice is consistent with the independent
  sources above; their performance numbers are not independently verified.
- *Extraction caveat*: StudioBinder's coverage article body is JavaScript-rendered; the "V" strategy
  wording in §2 comes from the page's search-indexed text and is corroborated by PremiumBeat's
  extracted "V Coverage" definition [S26].
