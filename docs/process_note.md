# Process note: Article-to-Video Agent for Sherpa

## 1. The argument

Balaji's brief says writers watch far more than they read. The easy reading is a format problem. The growth reading is a funnel problem. Pocket FM's input is writer supply, and Sherpa is the machine that turns a sign-up into a publishing, earning writer. Its Academy articles already sit one per funnel step:

| Funnel step | Article | The one action the video must cause |
|---|---|---|
| Sign up, no series yet | Sherpa in five minutes | Type an idea into the box on Home |
| About to publish | Write an opening that hooks | Read the first 130 words aloud and time them |
| Holding listeners | Villains and rivals | Give the villain a reason the listener understands |
| Episode 1 to 2 drop-off | How listeners find your story | Pick the genre your first episodes deliver; keep publishing |
| 50K words, not earning | Apply for a Gold contract | Send the application |

A video is not a friendlier article. It is a second way for the step's instruction to reach a writer who watches instead of reads. So the agent's first job is not writing. It is deciding which step a video serves and which one action it must cause. That is step 0, the growth brief, and code enforces it.

Why an agent and not five hand-made videos: coverage and consistency are the growth play. One good video proves nothing about a funnel. An agent that can turn every article into a measured intervention lets Pocket FM find the step with the worst drop-off, point video effort there, and judge content spend like growth spend: by action rate, not views.

**What would prove this wrong.** If writers exposed to the video act at the same rate as a holdout, video is not a lever at that step, and the agent should stop making videos there. If the real bottleneck is editor capacity, Gold's guardrail (editor rejections) shows it before the main metric does. Each video carries its own kill rule.

## 2. Decisions, and what I rejected

| Decision | Chosen | Rejected, and why |
|---|---|---|
| Who guarantees "no invention" | Code. The article is cut into cited blocks; a checker rejects numbers, quotes and claims that are not in them | Prompting the model to be careful. A model is good at craft and unreliable at restraint, so restraint cannot live in the prompt |
| Where the model works | Growth brief, screenplay, storyboard, one repair round fed the exact failures | A single "write me a video" call. It hides which part failed |
| What a video is for | One action, quoted from the article, with a metric and a guardrail | "Explain the article". Views would be the only metric, and views are not growth |
| Hooks | Three variants from verbatim article lines, same body, only the first 15 s differ | Writing hooks freely. A test could not isolate the hook, and invented hooks break the faithfulness rule |
| Visuals | Per shot: code-drawn art by default, a real article screenshot or an openly licensed photo only where it genuinely fits; licence recorded per asset | AI-generated imagery (no key, and it can show things the article never says). Stock-for-stock's-sake (it decorates, it does not explain) |
| Render | HyperFrames, driven by the storyboard JSON, so the same file that was checked is the file that is rendered | A separate hand-made edit. Checked content and shipped content could drift apart |
| Captions | Calm sentence captions on real word times from forced alignment | Bold pop-in captions and a jumping highlight pill. I built both; the user said they looked bad, so I removed them |

## 3. Pipeline

![pipeline](flowchart.png)

Extract (code) → growth brief (model, code-checked) → screenplay (model) → checks (code) → one repair round → storyboard (model) → checks (code) → narration → alignment (code) → HyperFrames export → video. Flags of type `uncertain`, `omitted`, `ambiguous`, `external_context` and `visual_license` are first-class outputs, so "flag anything you are not sure about" is a field a reviewer reads first, not a hope.

## 4. The growth brief (what separates this from a content tool)

1. One next action per video, quoted from the article. A check reports how much of it the last two scenes say.
2. A named segment and stage. No invented demographics.
3. A metric and a guardrail. Gold's guardrail is editor rejections, because pushing unready writers spends their three attempts. Grow's is title churn, because the article says changing a title again and again hurts discovery.
4. Three hook variants. Funnel stage picks the default: a quality-bar quote for writers who qualify but doubt, an example for writers about to publish, a picture of an idea for blank-page writers.
5. A feedback loop in scene-sized edits: retention drop at a scene, high watch with low action, high action with a worse guardrail each map to one edit.
6. Decision rules. No lift over holdout: kill or re-hook. Lift but a worse guardrail: net negative, fix the qualifier. Both move: scale the pattern to every article at that step.
7. Stated unknowns. No Sherpa traffic or logs exist here. The plan assumes Sherpa can tell who watched and log the action, with a deep link in the CTA as fallback. The code rejects a brief with no stated unknowns.

## 5. Evidence (what was measured, not asserted)

| Check | Result |
|---|---|
| Automatic checks on 5 screenplays | 0 errors and 0 warnings on all 5 (checks.json). The repair round was not exercised, because these were authored in-session and fixed by hand against the checker. Rejects numbers and quotes not in the article, unknown citations, unflagged inference, runtime outside 180 to 240 s, voiceover too long for its scene at 150 wpm, uncovered "In short" bullets |
| Grounding score per spoken sentence (`docs/EVAL.md`) | Mean 0.90 to 0.99; every claim at least 0.8 on all 5. Sentences under 0.6 are transitions and callbacks, surfaced for a reviewer. A negative test shows a drifted sentence is flagged |
| Narration against script (new): TTS audio transcribed with Whisper and matched word by word | Gold 91 to 100% by scene, Hooks 92 to 100%, Villains 95 to 100%, Grow 95 to 100%, Sherpa5 90 to 100% |
| Independent re-read of every sentence (new, `docs/REVIEW.md`) | 0 wrong numbers, 0 fake quotes, 0 meaning flips; 2 soft wording issues and 1 chart label found and flagged or fixed |
| Cut flicker (new) | Frame-by-frame brightness over the full Grow video. The earlier cut had a spike or dip at every cut; the current cut has none |
| Frames inspected | Contact strips per deck in the delivery; frames around cuts viewed directly |

On the narration row: the unmatched words I listed for the lowest scenes are mostly number formatting ("Step one" vs "1", "10,000" vs "ten thousand"), which is Whisper's spelling and not a wrong word. I did not listen to every clip, so a few unmatched words (for example "four too many" in Hooks scene 10, where Whisper may have heard the numeral 4) are unconfirmed.

## 6. Where this breaks (so you do not have to find it)

- **Subtle paraphrase.** Checks catch invented numbers, fake quotes and bad citations. Grounding is word overlap, so a fluent sentence that flips the meaning can pass. To test that, I re-read every spoken sentence in all five scripts against the article, looking for flipped meaning, added or dropped quantifiers, and unflagged inference (`docs/REVIEW.md`). Result: 0 wrong numbers, 0 fake quotes, 0 meaning flips. It found 2 wording issues that said more or less than the article (a "most" with no source in the Villains script, and a Gold list of editor standards that dropped one item while calling it "the standards"), plus a chart bar labelled "Ep 10+" where the article says "at least 97". All three are now flagged or fixed in the repo. That pass was by the same assistant that wrote the scripts, with the opposite brief, so a different model or a human is still the stronger check.
- **No live model run.** There was no API key. The five screenplays and storyboards were written by Claude in-session through the same prompts and schema, then run through the repo's checks. The live path, including repair, is covered by a stubbed test only. Error rates against a real provider are unmeasured.
- **Reference style is half measured.** YouTube's bot check blocked yt-dlp, so cut rate is not measured. Four TED-Ed transcripts were measured (about 143 wpm, 16-word sentences, 3.2 questions per video). Shot length is a design default.
- **Images.** Only the Gold article has images, so only Gold has real screenshots (7 shots); they are Pocket FM's own, fine for this application, not for public redistribution. One public-domain Wikimedia photo (stopwatch) is used on three shots. The rest is code-drawn. Pexels needs a key.
- **No brand look.** The palette is generic until Pocket FM's guidelines are pulled in.
- **Engagement is judged by eye so far.** I have no retention data. Fast cuts, a cold-open hook and a callback ending are design choices, not proven lifts. That is exactly what the A/B plan in section 4 is for.

## 7. Elements you control

- Prompts (`prompts/`): hard rules and craft guidance are separate files.
- Schema (`schema.py`): what a scene must contain. Add a field and the checker enforces it.
- Checks (`validate.py`, `evaluate.py`): runtime window, wpm, what counts as invented.
- Growth brief fields and rules (`growth.py`).
- Style profile (`reference/`): hints only, never content.
- Visual mapping (`samples/<slug>/assets.json`): which shot uses a screenshot or stock photo, with licence.
- Render mode (`hf_export.py --engage --style C`): hook, outro, cut rhythm, caption style, audio.
- Model: provider and model are arguments.
- Human review: flags and warnings are printed in every output.

## 8. Not done, in order of value

1. Run the agent against a live model on all Sherpa modules and compare error rates.
2. Add an automated semantic faithfulness check (a second model verifies each claim against its cited block), so the re-read I did by hand runs on every article.
3. Measure real retention on two hook variants of one video.
4. Listen to every narration clip; pull brand font, palette and logo.

## Reproduce

`python -m sherpa2video.align samples/<slug>/screenplay.json narration/<deck>` then `python -m sherpa2video.hf_export samples/<slug> narration/<deck> build/hf/<slug> --engage --style C` then `--render`. See README.
