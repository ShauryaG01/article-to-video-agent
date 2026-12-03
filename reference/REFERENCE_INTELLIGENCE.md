# Reference intelligence — decision evidence, not style imitation

Status: research and proposed creative controls; no new production render or viewer experiment. The primary YouTube videos were not downloaded successfully. Do not describe transcript/lesson observations as complete audiovisual teardowns. All shot ranges are design hypotheses.

## Reference hierarchy
| Reference | Evidence type | Narrative/teaching mechanism | Transfer to Sherpa | What not to emulate |
|---|---|---|---|---|
| [TED-Ed: 3 tips to boost your confidence](https://www.ted.com/talks/amy_adkins_3_tips_to_boost_your_confidence?view=transcript) and [publisher's GIF companion](https://ed.ted.com/blog/2015/11/05/3-quick-tips-to-boost-your-confidence) | Existing transcript statistics; official companion describes three tips and provides animated examples; not full video inspection | Familiar uncertainty → immediate action → longer-term mindset → repeated practice → invitation to act. Each segment has a different job. | Writer craft lesson: demonstrate a problem, explain principle, give action. The last beat should be executable. | Repeating all article points or copying bespoke animation. |
| [TED-Ed: The science of spiciness](https://www.ted.com/talks/rose_eveleth_the_science_of_spiciness?view=transcript) | Transcript and official lesson description | Familiar sensation → counterintuitive explanation → mechanism → consequences. | Discovery: familiar publication event → conditional audience expansion → writer levers. Animate state changes, not numeric decoration. | Assuming its animation cadence from transcript; copying biology imagery. |
| [Pixar in a Box: Introduction to character](https://www.khanacademy.org/humanities/hass-storytelling/storytelling-pixar-in-a-box/ah-piab-character/v/piab-characters), [companion exercise](https://www.khanacademy.org/partner-content/hass-storytelling/storytelling-pixar-in-a-box/ah-piab-character/a/warmup-activity) and [internal/external features](https://www.khanacademy.org/partner-content/pixar/storytelling/we-are-all-characters/v/character-1) | Official lesson and transcript snippets; exercise directly observed in text | Put characters in a shared elevator situation and compare reactions; turn internal traits into observable behavior; then apply to your character. | Villains: same bank encounter, different knowledge/perspectives; ask what the villain wants and why. Hooks: play example, ask what happens next, reveal the mechanism. | Celebrity presenters or Pixar IP; full animation not required. |
| [Every Frame a Painting: Jackie Chan — How to Do Action Comedy](https://www.youtube.com/watch?v=Z1PCtIaM_GQ) / [timecoded transcript](https://lilys.ai/en/notes/227858) | Video description and transcript; third-party timestamps approximate, no actual frame inspection | Explain a technique with concrete examples and counterexamples; around 4:29 transcript discusses rhythmic timing, around 5:18 editing. | Show a source excerpt, freeze/highlight the moment, name the technique, return to the example. Hold when action and consequence must be seen together. | Fast cuts for their own sake or film footage. |
| [Notion: Creating a page](https://www.notion.com/en-gb/help/guides/creating-a-page) | Official 6-min guide and task steps; video not inspected | Start from a concrete task, navigate, choose page type, add content. | Gold and onboarding: real UI, cursor/annotation, show completion state, allow reading time; no invented screenshot. | Exhaustive interface tour or six-minute duration for all Sherpa videos. |
| [Sherpa Academy](https://sherpa.pocketfm.com/academy) | Stored source articles and V1 Charon audio | Source examples create an unanswered question; preserve attribution and use a calm coach after the example. | Strongest domain-specific reference for voice and story situations. | Inventing plot details or presenting TTS as the original show recording. |

## Measured frame study (supplementary, not main benchmark)
The earlier successful [CI measurement](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/46849121721) produced 68 sampled frames across two Commons videos. Re-inspected contact sheets. Approximate sample times below (4s and 2s intervals); these are sampled visual observations, not exact edits.

### How to Tell a Story — [source](https://commons.wikimedia.org/wiki/File:How_to_Tell_a_Story.webm)
176.983s; 23 thresholded changes; 7.8/min; median interval 5.92s; first detected change 24.042s. 44 sampled frames.
- ~2–22s: title, physical book, opening pages, small character emerges. The recurring book gives the next shots context.
- ~26–42s: same character moves toward another book and into a Western setting; wide view establishes geography.
- ~46–66s: close views of characters/objects followed by a wider view. Change in composition communicates attention or relation, not merely speed.
- ~70–114s: character moves into comic-book imagery and a city-like grid; recurring figure preserves continuity while setting changes.
- ~118–162s: additional settings and return to books; credits follow.
Transfer: one recurring character/object or diagram can link shots. Hold a wide frame for context, use a close-up for information, return for the consequence. Rejected: physical stop-motion as a scalable format. This is a student animation rather than a validated educational reference.

### Motion Graphics Animation — [source](https://commons.wikimedia.org/wiki/File:MotionGraphicsAnimation.webm)
48.003s; six thresholded changes; 7.5/min; median interval 2.67s; first detected change 12.253s. 24 sampled frames.
- ~1–11s: heading, moving pink square, later cube and text/image examples on a consistent field. Information changes without a large composition change.
- ~13–21s: palette and subject change, illustrated figure and text, then animals and typography. Example categories are separated visually.
- ~23–31s: horizontal timeline with blocks and markers appearing and changing. This is an especially useful visual demonstration pattern.
- ~33–43s: faces, dollar symbol, clock; icon-led transitions; credits follow.
Transfer: maintain object identity and show a state change (e.g., listener cohort expands, draft queue advances). Rejected: decorative icon succession and rapidly changing palette as the default.

FFmpeg scene detection used threshold 0.30; it detects large image differences, including credits, not all cuts or intra-shot animation. Silence threshold -35 dB/0.35s is not an emotional/prosody analysis. No full primary-reference audiovisual study, audience retention data or audio performance comparison was available. The two supplementary samples do not establish optimal shot cadence.

## Research-informed rules, not universal laws
[Brame 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5132380/): manage cognitive load, segment, signal, remove distracting elements, complement speech with visuals, encourage application.
[Guo, Kim & Rubin 2014](https://doi.org/10.1145/2556325.2566239): 6.9m viewing sessions across four edX courses; evidence of associations between production choices and engagement in a MOOC setting, not proof of Sherpa learning or a particular cut interval.
Existing [TED-Ed measured profile](style_profile.measured.json): 130, 133, 145, 164 WPM; mean about 143 WPM; mean sentence length 15.9 words. Use as starting point, not a hard claim about retention.

## Proposed controls
| Format | Composition interval | Meaningful information beat | Visual proof | Audio |
|---|---|---|---|---|
| Craft demonstration | 4–8s | 2–5s | Original line, annotation, contrast | Charon, expressive quote then coach; space for reaction |
| Character case | 4–8s | 2–5s | Goal, obstacle, knowledge gap, payoff | Charon with deliberate emphasis and pause |
| System simulation | 6–10s | 3–5s | Persistent objects, state transitions, explicit conditions | Neutral, slow slightly for numbers |
| Policy decision | 7–15s | 3–6s | Conditional branches and verified field labels | Dry, precise, no urgency manipulation |
| Guided product tour | 7–15s | 3–6s | Actual UI, cursor, confirmation state | Calm narration, hold on action |
Use longer holds when reading a quote, number or field; cut for perspective/scene/meaning change rather than elapsed time. Target 130–145 effective WPM, V1 validator remains ~150 WPM. At 195s that is about 423–471 words before extra pauses; plan 400–450 spoken words as a starting budget, time the actual WAV. Preserve narration-only baseline, quiet captions, straight cuts and original visual system; optional BGM/SFX notes are not a mandate to add noise. Treat numbers as editorial proposals and validate in real writer experiments.