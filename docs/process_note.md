# Process note: Article-to-Video Agent for Sherpa

## The argument (read this first)
Balaji's brief says the problem is that writers watch far more than they read. A video that explains an article is a better format and still top of funnel: it changes what a writer sees, not what they do. The Sherpa funnel is a writer's own path: start a series, publish Episode 1, hold listeners past Episode 2, reach 50,000 words, apply for Gold. Each article sits at one step. **So the agent's first job is to decide what the video is for, before it writes anything.**

1. **One next action per video.** Taken from the article's own instruction, quoted verbatim (hooks: "Read your first 130 words aloud and time them."; Gold: "A great application is what gets you there."; Getting started: type your idea into the box on Home). The ending has to say it. A check reports how much of the CTA the last two scenes actually say.
2. **A named segment and stage.** For example Gold is for writers at or near 50,000 words who have not applied. Getting started is for sign-ups without a series. No invented demographics.
3. **A metric and a guardrail.** The metric is the share of viewers who take the action within a window. The guardrail stops a win that hurts quality. For Gold the metric is application rate, and the guardrail is editor rejections (more applications that editors reject spend writers' three attempts). For Grow the guardrail is title churn, because the article itself says changing a title again and again hurts discovery.
4. **Three hook variants, same body.** Each is a verbatim line from the article of a different type (story, stat, mistake, process, question). Only the first 15 seconds change, so a test shows the hook's effect and nothing else. The shipped screenplay uses the default and the brief says why.
5. **A feedback loop.** Retention drop at a scene, high watch with low action, or high action with a worse guardrail each map to one specific edit. Scenes are the unit of editing, so a fix is one scene wide.
6. **What we do not know.** Every brief ends with its unknowns. I have no Sherpa traffic, baselines or logs. The plan assumes Sherpa can tell who watched and log the action, and uses a deep link in the CTA if it cannot. The windows (1, 7, 14, 30 days) are proposals. The code rejects a brief with no stated unknowns, and rejects hook lines or CTAs that are not in the article.

**How the agent chooses creative direction.** Stage decides the default hook. Writers who qualify but doubt (Gold) get the quality-bar quote first. Writers about to publish (hooks, Grow) get an example. Blank-page writers (Getting started) get a picture of what an idea looks like. The challenger is the hook that attacks the likeliest blocker (process unclear, plan needed, numbers worry). That is a hypothesis per video, and the test is how it gets checked.

**How it would be measured.** Exposed writers against a held-out group of the same stage who only get the article. Same action, same window. Read action rate, then the guardrail, then retention by scene. Size the test once a baseline for the action exists. Ship a hook only if it wins on action rate and holds the guardrail.

Where this lives in the code: `sherpa2video/growth.py`, `prompts/growth_brief_system.md`, `samples/<slug>/growth_brief.json`, `outputs/<slug>/growth_brief.md`, tests in `tests/test_growth.py`. These briefs were authored in-session like the screenplays, so they are samples of the format and not model output.

## What I built
A small Python agent (`sherpa2video`) that takes one Sherpa Academy URL and produces: a 3 to 4 minute screenplay (voiceover, BGM, SFX, visual notes per scene), a storyboard (shots, timing, framing, motion, transitions), a list of reviewer flags, and an automatic check report. Five screenplays from five different modules are in `outputs/`, one fully authored storyboard (32 shots), and a silent animatic for that storyboard as the stretch item.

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

## What is honest to say about the samples
- I did not have a model API key in the build environment, so the five sample screenplays and the storyboard were written by an LLM (Claude) in-session, following the same prompts and schema, and then run through the repo's own checker. They are not outputs of a hands-off API run. The code path for live API calls, including the repair round, is covered by a stubbed test (`tests/test_pipeline.py`) but **has not been exercised against a real provider**.
- The checker found real problems while I was writing (episode numbers in captions not matching extracted text, list numbering flagged as invented numbers, a voiceover 2 seconds too long). I fixed the checker or the screenplay each time.
- **Reference analysis is partly measured.** YouTube blocks yt-dlp from the build environment (bot check), so cut rate is not measured; `analyze_reference.py` works on a local file or with `S2V_COOKIES`. Transcripts of four TED-Ed videos were readable though, and `reference/analyze_transcripts.py` measured them: about 143 wpm, about 16-word sentences, 3.2 questions per video, 4.2 "you" per 100 words, and endings that call back to the opening. That is `reference/style_profile.measured.json`, which the pipeline now prefers. Shot length remains a design default (about 6 seconds). Whisper was not used (not installed; captions were available).
- The four storyboards other than the first are one frame per scene, derived by code from the screenplay (`auto_storyboard`). The LLM storyboard step is what produces the richer 1 to 3 shots per scene seen in the hero storyboard.
- Automatic checks catch invented numbers, fake quotes and bad citations. They do not catch a wrong claim worded in new words (a bad paraphrase). The claim table in each screenplay lets a reviewer check that quickly, but a human still has to.

## Not done, and what I would do next
1. Run the agent against a live model on all of Sherpa's modules and compare error rates.
2. Measure real reference videos (TED-Ed style) and let the profile steer cut rate.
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
