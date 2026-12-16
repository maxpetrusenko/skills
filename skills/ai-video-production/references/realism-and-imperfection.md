# Realism: what makes generated footage read as fake, and what to do about it

Written from a teardown of reference AI videos and from vendor documentation on voice and talking-head
generation. The ORDERING rules are load-bearing; the cosmetic settings are not.

## The tells, ranked by how fast a viewer notices

| # | Tell | Load-bearing? | Fix |
|---|---|---|---|
| 1 | Digital silence between generated phrases | YES | Room tone / pink noise under the whole track at roughly -48 dBFS |
| 2 | No disfluencies | YES | Script them in before synthesis (umms, false starts, self-corrections) |
| 3 | Pacing is uniform | YES | Synthesise in uneven chunks (about 12-25 s) and cut them together |
| 4 | No breathing | YES | Breaths as their own audio events, not a filter |
| 5 | Cuts do not exist or land on audio | YES | Picture-only jump cuts; the audio bed stays continuous |
| 6 | Identity drifts between segments | YES | One generation, or a provider with a long single-take limit |
| 7 | Grain / vignette / lens character | no | A single committed grade, applied once |
| 8 | Glare / bloom / halation | no | Optional, last |
| 9 | Camera drift or micro-shake | no | Optional, last |
| 10 | Skin texture | no | Only matters at full-frame close-up |
| 11 | Lower thirds and "explainer" graphics | no | Delete them - real creators rarely use them in this format |

If items 1-6 are wrong, items 7-11 cannot save the asset. Do them in this order and stop when the
budget of effort runs out.

## Formatting targets measured from a reference set

Useful as a starting shape, not as law - these came from measuring a set of reference videos rather
than from a specification:

- median shot length around 3.3 s
- 17-18 cuts per minute for a talking-head format; demo or hype reels run 26-43
- final mixes between -13 and -19 LUFS integrated, across all references - so loudness normalisation
  to about -14 LUFS integrated with a -1 dBTP ceiling is a safe target
- essentially no lower thirds

Measure your own candidate the same way (see `video-understanding`) and compare numbers, not
impressions.

## The ordering rule that breaks silently

1. Write the performance script, including every disfluency and pause as literal content.
2. Synthesise the voice in uneven chunks.
3. Assemble the chunks with room tone, breaths and cuts into ONE locked audio file.
4. Only then generate the picture against that locked file.
5. Never level, trim or re-time the audio afterwards. Lip-sync is fitted to the exact waveform; a
   small change desyncs it and the result reads as uncanny rather than as broken, so it passes review.

## Gate you can automate

Filler tokens and hesitations are a written property of the script, so they can be asserted: transcribe
finished audio and check the tokens appear. A take whose transcript contains no disfluency at all means
step 2 dropped them, and no post step adds performance back.

## What still cannot be fixed

- Two bodies in sustained contact: weight transfer and limb overlap are the physics these models fake
  worst. Fix the APPROACH (fewer bodies, wider frame, real footage for the bodies, generated graphics
  over a real plate), not the prompt.
- Hands and faces at full-frame close-up: correct at phone size, frequently wrong on a large screen.
  Design for the delivery size.
- Group shots: more people means more limbs to get wrong. Keep the frame tight.
