# Process note: Article-to-Video Agent for Sherpa

Decisions first, since that is what this is judged on. Each one says what I chose, why, what I rejected and what supports it. Where I have no evidence I say so.

## 1. The decision that shapes the rest: what a video is for

**Chosen:** a video is an intervention at one funnel step with one action to cause, not a friendlier article. Step 0 of the agent is a growth brief (segment, stage, one action quoted from the article, metric, guardrail, three hook variants, stated unknowns). Code rejects a brief with no stated unknowns or a CTA that is not in the article.
**Why:** Pocket FM's input is writer supply. Sherpa's Academy articles already sit one per step: Sherpa in five minutes (signed up, no series), Write an opening that hooks (about to publish), Villains and rivals (holding listeners), How listeners find your story (episode 1 to 2 drop-off), Apply for a Gold contract (50K words, not earning). Views are not growth; action rate is.
**Rejected:** "explain the article". The only metric would be views.
**Would prove it wrong:** same action rate as a holdout. Each video carries that kill rule.

## 2. Style decisions

| Decision | Chosen | Why | Rejected | Evidence |
|---|---|---|---|---|
| **Reference to emulate** | TED-Ed style explainer **scripts**: about 143 words per minute, 16-word average sentence, about 3 questions per video, a concrete fact or story first | Closest well-known format to "teach one idea in 3 to 4 minutes" for a non-expert audience | Short-form creator style as the base (fast, shouty, hard to keep faithful to an article). I borrow only its hook rule: a cold open inside the first 3 seconds | Four TED-Ed transcripts measured (`reference/style_profile.measured.json`: 130, 133, 145, 164 wpm). **Not measured: their cut rate or visuals.** YouTube blocked video download from my environment, so I copied their script pacing and no visual style. Shot length below is my own call |
| **Visual style** | Flat, code-drawn vector scenes in one palette per deck, one idea per shot. Real Sherpa screenshots only where the article is about the product (Gold, 7 shots). One public-domain photo (stopwatch) | Each shot has to explain a claim from the script. Drawn art cannot show something the article never says | AI-generated imagery (no key, and it can invent things). Stock footage for decoration. Bold kinetic typography | Per-asset licence in `provenance.json`. Bold caps and pop-in captions were built and the user rejected them on sight |
| **Shot changes** | A new scene card every 6 to 18 s (median 10 s in Grow and Villains, 6 s in Gold, which is screenshot-heavy). Inside each card a slow punch-in resets every 2.6 s, so something on screen moves at least every 2.6 s | Medium-length shots let a drawing be read. The 2.6 s punch-in keeps motion without a hard cut every few seconds | Cutting every 2 to 3 s (frantic, hard to read a chart). One static card per scene (flat, in the user's words) | Counted from the built projects: Grow 21 shots, Villains 18, Gold 25. My design default was a 6 s median shot; engage mode lengthened it and added the punch-in. **No retention data yet** that either is better |
| **Cut transition** | Straight cut, no fade or flash, clips overlap by 0.05 s | A flash or fade at every cut read as flicker to the user | Flash and fade-in on each cut (first version), transition sound effects | User: "there is a flicker with screen change". Brightness measured frame by frame on Grow: spikes before, none after. A second bug found in review of Gold: screenshots faded in from an empty frame; fixed |
| **Captions** | Sentence case, soft white, the spoken word in amber, lower third, timed to real word times | Quiet and readable; the user said the first calm version was right | Bold caps with pop-in and a moving highlight pill | User: "subtitles look really bad. i liked the earlier calm one". Word times from faster-whisper alignment |
| **Audio** | Narration only, one TTS voice (Charon, calm explainer) at about 150 words per minute. No music, no effects | The brief is about explaining; sound effects competed with the voice | Background music and transition effects | User: "hmmmph sound in between". Narration checked against the script with Whisper: 90 to 100% word match per scene |
| **Opening and ending** | 2.7 s cold-open hook taken from an article line, then the body; the last line calls back to the hook | Retention is decided in the first seconds, and the callback gives the video a close | A title card first | Design choice. **Unproven**: the A/B plan in section 4 is how it gets tested |
| **Engagement layer (open question)** | Two looks were built: the first HyperFrames cut (one slow zoom per shot, whole-sentence calm captions with the spoken word in amber, no overlays) and an "engage" cut on top of it (cold-open hook, punch-in every 2.6 s, next-up teaser pills, outro callback). The user preferred the first look: "I still liked these set of videos the most" | The engage layer is my guess at retention. The user's eye, the only evidence so far, says it adds noise | Keeping engage as the default because it is "more engaging" without data | User feedback, Dec 2. Which look wins retention is untested; the A/B plan in section 4 is the test. The repo ships both as render modes |
| **Length** | 2:36 to 3:38 across decks. The check allows 180 to 240 s of script | Brief asked for 3 to 4 minutes | Padding to hit 3:00 | Gold runs short (2:36) after TTS timing; the check measures script time, not audio. Flagged, not padded |

## 3. Decisions about how the agent works

| Decision | Chosen | Rejected, and why |
|---|---|---|
| Who guarantees "no invention" | Code. The article is cut into cited blocks; a checker rejects numbers, quotes and claims not in them, and unflagged inference | Prompting the model to be careful. A model is good at craft and unreliable at restraint |
| Where the model works | Growth brief, screenplay, storyboard, one repair round fed the exact failures | One "write me a video" call. It hides which part failed |
| Hooks | Three variants from verbatim article lines, same body | Free-written hooks. A test could not isolate the hook and invented hooks break faithfulness |
| Render | HyperFrames, driven by the storyboard JSON, so the checked file is the rendered file | A hand-made edit that could drift from the checked content |
| Uncertainty | First-class flags (`uncertain`, `omitted`, `ambiguous`, `external_context`, `visual_license`) that a reviewer reads first | Silent best guesses |

## 4. Feedback loop (what makes it growth and not content)

Retention drop at a scene, high watch with low action, and high action with a worse guardrail each map to one edit. No lift over holdout means kill or re-hook; lift with a worse guardrail is a net loss (Gold's guardrail is editor rejections, because unready writers spend their three attempts); both moving means scale the pattern to every article at that step. Hook variants A/B/C are the first test. No Sherpa logs exist here, so the plan assumes Sherpa can tell who watched and log the action, with a deep link as fallback.

## 5. What was measured

| Check | Result |
|---|---|
| Automatic checks, 5 screenplays | 0 errors, 0 warnings (the repair round was not exercised; the samples were written in-session and fixed against the checker) |
| Independent re-read of every sentence (`docs/REVIEW.md`) | 0 wrong numbers, 0 fake quotes, 0 meaning flips; 3 wording issues found and fixed (two lines re-recorded, one chart label) |
| Narration vs script (Whisper) | 90 to 100% per scene on all 5 decks |
| Cut flicker | none in Grow v5 after the fix; frames inspected around cuts on all shipped videos |

## 6. Where this breaks

- **The review was by the same assistant** that wrote the scripts, with the opposite brief. A second model or a human is the stronger check.
- **No live model run.** No API key, so the screenplays were written by Claude in-session through the same prompts, schema and checks. The live path is stub-tested only. Error rates against a real provider are unmeasured.
- **Reference is half measured** (scripts yes, visuals and cut rate no).
- **No retention data**, so pacing and hook choices are judgment.
- **No brand look.** The palette is generic until Pocket FM's guidelines are available.
- Pocket FM screenshots in Gold are fine for this application, not for public redistribution.

## 7. Elements you control

Prompts (`prompts/`), schema (`schema.py`), checks (`validate.py`, `evaluate.py`), growth rules (`growth.py`), style profile (`reference/`), per-shot visual mapping and licence (`assets.json`), render mode (`hf_export.py --engage --style C`, hook, outro, cut rhythm, captions, audio), model and provider as arguments, and human review of the flags.

## 8. Not done, in order of value

1. Run the agent on a live model across all Sherpa modules and compare error rates.
2. A second-model claim check that runs on every article.
3. Measure the cut rate and visuals of the reference videos.
4. Retention test of two hook variants on one video.
5. Pull Pocket FM brand font, palette and logo.

See `docs/RECOMMENDATIONS.md`. Reproduce: `python -m sherpa2video.align ...` then `python -m sherpa2video.hf_export ... --engage --style C`, then `--render` (README).
