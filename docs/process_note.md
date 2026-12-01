# Process note: Article-to-Video Agent for Sherpa

## The argument (read this first)
Balaji's brief says writers watch far more than they read. The obvious reading is a format problem; the growth reading is a funnel problem. Pocket FM's input is writer supply, and Sherpa is the machine that turns a sign-up into a publishing, earning writer. That machine has known steps, and the Academy's articles already sit one per step:

| Funnel step | Article | The action the video must cause |
|---|---|---|
| Sign up, no series yet | Sherpa in five minutes | Type an idea into the box on Home |
| About to publish | Write an opening that hooks | Read the first 130 words aloud and time them |
| Holding listeners | Villains and rivals | Give the villain a reason the listener understands |
| Ep 1 to Ep 2 drop-off | How listeners find your story | Pick the genre your first episodes deliver; keep publishing |
| 50K words, not earning | Apply for a Gold contract | Send the application |

If writers never finish the article, the instruction at that step never lands, and the funnel leaks at that step. **So a video is not a friendlier article. It is how the instruction reaches a writer who watches.** The agent's first job is to decide which step a video serves and what one action it must cause, before it writes a word. That is step 0 in the pipeline (the growth brief), and the code enforces it.

Why an agent and not five hand-made videos: **coverage and consistency are the growth play.** Hand-making one good video proves nothing about the funnel. An agent that turns every article into a measured intervention makes the whole Academy addressable by funnel step: find the step with the worst drop-off, point video effort there, and judge content spend like growth spend, by action rate, not views. Manual production cannot cover the library; the agent can, and every video it ships carries its own metric.

The discipline that keeps this from being fluff:

1. **One next action per video, quoted from the article itself.** The ending has to say it; a check reports how much of the CTA the last two scenes actually say.
2. **A named segment and stage per video.** No invented demographics: Gold is for writers at or near 50,000 words who have not applied; Getting started is for sign-ups without a series.
3. **A metric and a guardrail.** Metric: share of viewers who act within a window. Guardrail: the quality check that stops a bad win. Gold's guardrail is editor rejections (pushing unready writers spends their three attempts). Grow's guardrail is title churn, because the article itself says changing a title again and again hurts discovery.
4. **Three hook variants, same body.** Verbatim article lines of different types (story, stat, mistake, process, question); only the first 15 seconds change, so a test isolates the hook. The shipped cut uses the default and the brief says why.
5. **A feedback loop with scene-sized edits.** Retention drop at a scene, high watch with low action, high action with a worse guardrail: each maps to one specific edit, one scene wide.
6. **Decision rules, not dashboards.** If exposed writers do not act more than the holdout, the video is a cost, kill or re-hook it. If action rises but the guardrail worsens, it is net-negative, fix the qualifier, not the hook. If both move, scale the pattern to every article at that funnel step.
7. **Stated unknowns.** No Sherpa traffic, baselines or logs exist here. The plan assumes Sherpa can tell who watched and log the action, and falls back to a deep link in the CTA if it cannot. The windows (1, 7, 14, 30 days) are proposals. The code rejects a brief with no stated unknowns, and rejects hook lines or CTAs that are not in the article.

**How the agent chooses creative direction.** Funnel stage decides the default hook. Writers who qualify but doubt (Gold) get the quality-bar quote. Writers about to publish (hooks, Grow) get an example. Blank-page writers (Getting started) get a picture of what an idea looks like. The challenger hook attacks the likeliest blocker at that step (process unclear, plan needed, numbers worry). One hypothesis per video, and the A/B test is how it gets settled.

**What would prove this wrong.** If held-out writers act at the same rate, video is not a lever at that step and the agent should stop making them there. If the real bottleneck is editor capacity, Gold's guardrail (editor rejections) shows it before the metric does. The argument is falsifiable per video, which is what makes it a growth plan and not a content preference.

Where this lives in the code: `sherpa2video/growth.py`, `prompts/growth_brief_system.md`, `samples/<slug>/growth_brief.json`, `outputs/<slug>/growth_brief.md`, tests in `tests/test_growth.py`. These briefs were authored in-session like the screenplays, so they are samples of the format and not model output.

## What I built
A small Python agent (`sherpa2video`) that takes one Sherpa Academy URL and produces: a growth brief, a 3 to 4 minute screenplay (voiceover, BGM, SFX, visual notes per scene), a storyboard (shots, timing, framing, motion, transitions), a list of reviewer flags, and an automatic check report. Five screenplays from five different modules are in `outputs/`, each with a fully authored storyboard (18 to 32 shots) and a narrated, illustrated video (code-drawn flat frames, synthesized music and SFX, generated voiceover, word-by-word captions).

## The one decision that shaped everything
**Faithfulness is enforced by code, not by asking the model nicely.** An LLM is good at craft (hook, rhythm, visuals) and bad at "never invent anything". So the pipeline splits the job:

| Step | Who does it | Why |
|---|---|---|
| Extract article into blocks with ids (`S3.L2`, `IS1`) | Code | The source of truth must be fixed and citable. No model paraphrase upstream. |
| Write screenplay | LLM | Creative work. Must cite block ids per scene and type every claim as verbatim / paraphrase / inference. |
| Check screenplay | Code | Rejects: numbers not in the article, quotation marks around text that is not verbatim, unknown citations, unflagged inferences, runtime outside 180-240s, voiceover too long for its scene at 150 wpm, any "In short" bullet neither covered nor flagged as omitted. |
| Repair | LLM, once | Gets the exact failures back and must fix content, not delete citations. |
| Storyboard | LLM | Shots must sit inside scene times and quote real VO substrings. |
| Check storyboard | Code | Timing and VO-excerpt checks. |

"Flag anything it isn't sure about" becomes a first-class output: `flags` of type `uncertain`, `omitted`, `ambiguous`, `external_context`, `visual_license`. The reviewer reads those first.

## Elements I control (the dials)
- **Prompts** (`prompts/`): hard rules vs craft guidance are separate. Change the rules there.
- **Schema** (`schema.py`): what a scene must contain. Add fields (for example a B-roll list) and the checker enforces them.
- **Checks** (`validate.py`): thresholds (runtime window, 150 wpm), what counts as invented (numbers, quotes, name-like words).
- **Style profile** (`reference/`): pacing hints from reference videos. Hints only, never content.
- **Model**: provider and model are arguments (`--provider anthropic|openai|gemini --model ...`). Nothing is hard-coded.
- **Human review**: flags and warnings are printed in every screenplay file.

## What I learned from the articles (and designed around)
- Every article has an "In short" box. The agent uses it as the coverage checklist, so the video always includes what the writers of the article themselves rank highest.
- Articles carry facts that live in tables and screenshot alt text (the 10-episode outline table, the Gold form fields). A plain text scrape misses them; the extractor reads tables and image alt text.
- Some pages repeat content (a screenshot carousel plus the same steps in prose) and end with related-article links. The extractor stops at "Was this article helpful?" and the screenplays cite the prose version. This is flagged where it matters.
- Show examples are the best material (Sophia, Kevin and Ms. Gray, the Dragon King line), so the prompt says to open with the article's own example. Quotes from them must be verbatim, and the checker enforces that.
- Some details are sensitive (a dead kitten in one example, an R-rated detail in another). The screenplays leave them out and flag it for a human.

## The four suggested tools, one by one
- **FFmpeg** is used throughout: scene-cut detection in reference analysis, and all video assembly in `render_video.py`.
- **yt-dlp** is implemented in `reference/analyze_reference.py` (with an `S2V_COOKIES` route) but YouTube's bot check blocked it from the build environment, so cut rate is unmeasured.
- **Whisper** is wired in as the automatic fallback when a reference video has no captions; it was not needed for the four measured references, which had caption tracks.
- **HyperFrames** works as an alternative render backend, proven on a real scene: `examples/hyperframes/gold_scene1.html` rebuilds Gold scene 1 (quote, animated 50,000-word counter, Gold badge, phrase captions, narration) as a HyperFrames composition, rendered with `npx hyperframes render`. The main pipeline still uses the repo's own renderer (`art.py` / `art_dsl.py` flat frames, FFmpeg assembly, loudness-normalized mix), because every frame is then deterministic, checked against the storyboard JSON, and free of external assets. The POC shows the storyboard JSON carries everything a HyperFrames composition needs; a full JSON-to-HTML converter is the clear next step if richer motion graphics are wanted.

## What is honest to say about the samples
- I did not have a model API key in the build environment, so the five sample screenplays and the storyboard were written by an LLM (Claude) in-session, following the same prompts and schema, and then run through the repo's own checker. They are not outputs of a hands-off API run. The code path for live API calls, including the repair round, is covered by a stubbed test (`tests/test_pipeline.py`) but **has not been exercised against a real provider**.
- The checker found real problems while I was writing (episode numbers in captions not matching extracted text, list numbering flagged as invented numbers, a voiceover 2 seconds too long). I fixed the checker or the screenplay each time.
- **Reference analysis is partly measured.** YouTube blocks yt-dlp from the build environment (bot check), so cut rate is not measured; `analyze_reference.py` works on a local file or with `S2V_COOKIES`. Transcripts of four TED-Ed videos were readable though, and `reference/analyze_transcripts.py` measured them: about 143 wpm, about 16-word sentences, 3.2 questions per video, 4.2 "you" per 100 words, and endings that call back to the opening. That is `reference/style_profile.measured.json`, which the pipeline now prefers. Shot length remains a design default (about 6 seconds). Whisper was not used for these measurements (not installed; captions were available), but `analyze_reference.py` now falls back to the whisper CLI automatically when a reference video has no caption track.
- All videos are loudness-normalized to about -17 LUFS (EBU R128, -16 LUFS target) in the final mix.
- All illustrations are drawn in code (`art.py`, `art_dsl.py`): flat geometric frames, no external imagery, so there is no licensing question. Music and SFX are also synthesized in code (`sound.py`: a pad ducked under the narration, a tick per shot change, a whoosh per scene change), for the same reason. Voiceover is generated TTS, spot-checked but not fully listened to.
- All five storyboards are authored (18 to 32 shots each) and validated. The earlier one-frame-per-scene fallback (`auto_storyboard`) remains for the live path.
- Automatic checks catch invented numbers, fake quotes and bad citations. They do not catch a wrong claim worded in new words (a bad paraphrase). The claim table in each screenplay lets a reviewer check that quickly, but a human still has to.

## Not done, and what I would do next
1. Run the agent against a live model on all of Sherpa's modules and compare error rates.
2. Measure real reference videos (TED-Ed style) and let the profile steer cut rate (still blocked by YouTube's bot check from the build environment).
3. Listen to every narration clip end to end; only spot checks were done.
3. Add a semantic faithfulness check: a second model verifies each claim against its cited block.
4. Render a real video: TTS voiceover, HyperFrames or Remotion for motion graphics, FFmpeg to assemble; the storyboard JSON already has the shot timing needed.
5. Pull font, palette and logo from Pocket FM brand guidelines instead of a generic purple palette.

## Second pass: what changed and what it showed
- **Style against the references.** My first scripts ran 119-128 wpm with about 10-word sentences, slower and choppier than the references. The Grow, Villains and Getting-started screenplays were revised with connective sentences, a question where the logic turns, and a callback ending. The Gold script was rewritten to open on the editor's quote and close on it. Hooks was left alone because its narration is already recorded. Gold is still short-sentence (9 words average), so it is the weakest match.
- **Faithfulness evaluation** (`sherpa2video/evaluate.py`, report in `docs/EVAL.md`). Each spoken sentence is scored against the article blocks it cites; each claim against its cited blocks. Grounding mean is 0.90 to 0.99 and every claim scores at least 0.8 on all 5. Sentences scoring under 0.6 are the connective or inferred ones (a callback line, a transition, a count of fields). The checker surfaces these for a reviewer. They are not errors. A negative test (`tests/test_evaluate.py`) shows a drifted sentence is flagged. This is word-overlap scoring, so a fluent paraphrase that flips the meaning can still pass. A second-model check is the next step.
- **Narrated video.** `outputs/write-an-opening-that-hooks/narrated.mp4` (3:16): real TTS narration (11 clips), on-screen text, word-by-word captions, shot timing from where each shot's words fall in the audio. The word highlight is a linear estimate, not forced alignment. It has no illustrations, music or SFX. It proves the storyboard drives a render, not that the video is finished. Real speech ran about 150 wpm, faster than the 2.1 wps planned, so the audio is about 3:00 against 3:51 planned; the video pads scene ends. The ASR transcript heard "Sofia" for the script's "Sophia", which sounds the same.
- **Still not done.** Live model run (no API key), cut-rate measurement (YouTube bot check), semantic claim verification, brand look.
- **Imagery (third pass).** The first narrated cut was text only. `sherpa2video/art.py` now draws an illustration for each of the 32 hooks shots in code, following each shot's `visual` note: phones, pages with highlighted lines, a stopwatch, doors, a dragon-flame, a bed and a ring with a green stone, cracked glass, strike-through cards. No outside images, so there is nothing to license. One still per shot plus a contact sheet are in `outputs/write-an-opening-that-hooks/frames/` and serve as the storyboard's per-shot style frames. These are flat stand-ins for a designer. They do not use real Sherpa screenshots or show covers. I did not pull imagery from the reference videos: only transcripts were readable (YouTube blocks frame access), and copying their frames would not be ours to use. The four other screenplays still have text-only auto storyboards.
- **Second illustrated storyboard.** The Gold-contract sample now has a full 25-shot storyboard (`samples/.../storyboard.json`, 0 validator errors) with a code-drawn still per shot in `outputs/how-to-apply-for-a-gold-contract/frames/`. It has no narration or video yet. The Grow, Villains and Getting-started samples are still one text-only frame per scene.

## Update: HyperFrames export (sherpa2video/hf_export.py)

A converter turns any validated storyboard JSON into a HyperFrames project (index.html, per-shot assets, mixed narration, provenance.json) and renders it in 20 s chunks, then joins them. All five sample videos are now rendered this way.

Per shot, the exporter uses one of three visual sources: code-drawn art (default), an article screenshot, or an openly licensed stock photo. Every non-code asset is listed in provenance.json with source URL, licence and credit, and the credit is shown on screen. Mapping lives in samples/<slug>/assets.json. Pexels needs an API key and was not used; one public-domain Wikimedia Commons photo is used (stopwatch, StefanPohl). Gold uses 7 Sherpa article screenshots (Pocket FM's own images: fine for this application, not for public redistribution).

The zero-invention rule is unchanged: visuals never add facts that are not in the article. Limits: draft-quality 24 fps encode, linear caption timing, no AI image or video generation (needs a key).
