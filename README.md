# Article-to-Video Agent for Sherpa Academy

Turns a Sherpa Academy article URL into a video-ready package: screenplay (VO, BGM, SFX, visual notes), storyboard (shots, timing, transitions), reviewer flags and automatic faithfulness checks.

**Submission:** [Five screenplays and visual storyboards](submission/README.md) · [Process and creative decisions](docs/SUBMISSION_NOTE.md) · [Workflow](docs/flowchart.svg).

```
URL -> extract (code) -> growth brief (LLM + checks: who, which action, metric, hook variants) -> screenplay (LLM) -> checks (code) -> [repair x1] -> storyboard (LLM) -> checks (code) -> files
```
Current editorial workflow: [docs/flowchart.svg](docs/flowchart.svg). Start with [docs/README.md](docs/README.md) and [submission note](docs/SUBMISSION_NOTE.md). The old V1 PNG is in docs/archive.

## Run
```bash
pip install -r requirements.txt
export GEMINI_API_KEY=...         # set locally, never commit the value
python -m sherpa2video https://sherpa.pocketfm.com/academy/write-your-episodes/write-an-opening-that-hooks \
       --provider gemini --model gemini-3-flash-preview --out outputs
# offline, replays the saved LLM responses in samples/:
python -m sherpa2video https://sherpa.pocketfm.com/academy/earn/how-to-apply-for-a-gold-contract --provider replay
python -m sherpa2video.eval_all   # grounding/pacing report per sample, writes outputs/*/eval.json
python -m sherpa2video.render_video samples/write-an-opening-that-hooks/screenplay.json outputs/write-an-opening-that-hooks/storyboard.json narration/hooks out.mp4
python -m sherpa2video.animatic outputs/write-an-opening-that-hooks/storyboard.json outputs/write-an-opening-that-hooks/animatic.mp4
python -m unittest discover tests -v
```

## Layout
- `sherpa2video/extract.py` article to ids-annotated blocks (paragraphs, lists, examples with source, tables, image alt text)
- `sherpa2video/validate.py` deterministic checks (numbers, verbatim quotes, citations, inference flags, runtime, pacing, coverage)
- `prompts/` system prompts; `schema.py` output shapes; `llm.py` provider layer (stdlib only)
- `samples/` the LLM responses used for the five sample runs; `outputs/<slug>/` rendered results
- `sherpa2video/art.py` code-drawn illustration per storyboard shot (stills in `outputs/write-an-opening-that-hooks/frames/` and `outputs/how-to-apply-for-a-gold-contract/frames/`)
- `narration/hooks/` the 11 TTS narration clips for the hooks sample (Charon voice); `outputs/write-an-opening-that-hooks/narrated.mp4` is the narrated typography cut
- `reference/analyze_transcripts.py` pacing/wording stats from reference-video transcripts (measured); `reference/analyze_reference.py` yt-dlp + ffmpeg pacing analysis for reference videos

## Samples (5 modules)
| Module | Article | Runtime | Output |
|---|---|---|---|
| Write your episodes | Hook a new listener in your first 130 words | 3:51 | `outputs/write-an-opening-that-hooks/` (full 32-shot storyboard + animatic) |
| Earn | How do I apply for a Gold contract? | 3:14 | `outputs/how-to-apply-for-a-gold-contract/` |
| Grow your audience | How does Pocket FM decide who hears my story? | 3:59 | `outputs/how-listeners-find-your-story/` |
| Build characters | Villains and rivals listeners love to hate | 3:46 | `outputs/villains-and-rivals-listeners-love-to-hate/` |
| Getting started | How to use Sherpa in 5 minutes | 3:34 | `outputs/sherpa-in-five-minutes/` |

The sample responses were authored by an LLM in-session (no API key was available) and verified with the repo's own checks; see the process note. Offline replay uses saved article pages in `tests/fixtures/`: `python -m sherpa2video tests/fixtures/<slug>.html --provider replay`.

## HyperFrames export
`python -m sherpa2video.hf_export <deck>` builds build/hf/<deck>/ (HTML composition, assets, mix.wav, provenance.json). Render with `npx hyperframes render build/hf/<deck> out.mp4 -f 24 -q draft`, in chunks with `--start/--end` for long decks.

## Narration check and alignment
`python -m sherpa2video.align samples/<slug>/screenplay.json narration/<deck>` transcribes each narration clip with faster-whisper, matches it to the script, prints the match % per scene, and writes word times used by the captions and cuts.
`hf_export --engage --style C` = hook overlay, closing callback, punch-in cuts, calm captions, narration-only audio.

## Recommendations
What to do next, in order of value: [docs/RECOMMENDATIONS.md](docs/RECOMMENDATIONS.md). Process note: docs/process_note.md. Faithfulness review: docs/REVIEW.md.

## Editorial mode — assignment scope (screenplay and storyboard)
Use this command on a fresh directory. It requires the Gemini API key in the environment (GitHub Actions uses the encrypted GEMINI_API_KEY secret).

```bash
python -m sherpa2video https://sherpa.pocketfm.com/academy/plan-your-story/outline-your-first-10-episodes \
  --provider gemini --model gemini-3-flash-preview \
  --editorial --review-provider gemini --review-model gemini-3-flash-preview \
  --out editorial-output
python -m unittest discover -s tests -v
```

This is an explicit same-model review, **not independent**. Supply another accessible model and provider for cross-model/cross-provider review; the pipeline never silently switches models. API 429/5xx and network failures receive bounded retries. Eligibility, quotas and billing depend on your API project. Do not commit keys. The earlier Gemini 3.8 Flash attempt returned 503; the user reported that gemini-3-flash-preview worked in a separate run. Check the current live workflow for actual native results.

`--editorial` implies `--creative` and adds: source-grounded content priorities and word budget; full reference research supplied to planning; weighted treatment scoring; specific visual, audio and pacing direction; stricter screenplay duration and VO checks; shot continuity and exact VO coverage; 85/100 editorial scorecard and coverage checks. Review scores are model judgments about written specifications, not evidence of actual comprehension or video quality. The existing `--creative` mode and legacy replay commands remain available. Use separate output folders, not original samples.

Outputs: article.json, growth_brief.json/.md, content_plan.json, creative_plan.json, learning_assessment.json, screenplay.json/.md, storyboard.json/.md/.html, checks.json, creative_review.json, package_status.json, editorial_handoff.md (only when all written-specification gates pass). A blocked candidate is diagnostic only. Successful checks mean pending human review, not publication approval. Review independence is explicitly labelled cross_provider, same_provider_different_model or self_review.

Read [the consolidated assignment note](docs/SUBMISSION_NOTE.md), [reference intelligence](reference/REFERENCE_INTELLIGENCE.md) and [article-level editorial decisions](docs/CONTENT_AND_CREATIVE_DECISIONS.md). Existing V1 videos are separate optional demos; they are not evidence of editorial-mode generation. No TTS, media creation or rendering in the editorial pipeline. A native run is only verified when the corresponding live workflow artifact and log exist.

### Seven-article verification batch
`python -m sherpa2video.editorial_batch` runs two holdouts followed by the original five development articles, without rendering. By default it permits at most 20 model calls; set EDITORIAL_CALL_BUDGET only within your available quota, EDITORIAL_START to skip already attempted articles (zero-based), and EDITORIAL_OUT to a fresh folder. A complete editorial package takes at least seven calls; the free-tier 20-request limit reported by Gemini blocks a full seven-article batch in one quota window. The batch was prepared but not launched after quota exhaustion. It stops on provider failure rather than switching models or repeatedly retrying hard quotas.

### Free cross-family alternative (credential required; live unverified)
Create an OpenRouter key at https://openrouter.ai/keys and set OPENROUTER_API_KEY securely. The adapter rejects any model ID without :free and random routers. Example (Gemini must have available quota):

```bash
python -m sherpa2video https://sherpa.pocketfm.com/academy/plan-your-story/outline-your-first-10-episodes \
  --provider gemini --model gemini-3-flash-preview \
  --editorial --review-provider openrouter --review-model nvidia/nemotron-3.5-lightning:free \
  --out independent-editorial
```
If Gemini quota is exhausted, use named free OpenRouter writer and reviewer models from different model families instead, explicitly documenting that both use the same gateway. No automatic fallback. Model availability/rate limits are not guaranteed. OpenRouter lists 50 free-variant requests/day without purchased credits (https://openrouter.ai/collections/free-models); failed requests count. Use public Academy data only, verify data policies and account limits. The OpenRouter adapter has stub tests but has not been used with real credentials.

## Submission package
[Open the submission index](submission/README.md) for five screenplays and five illustrated V1 storyboard boards (115 panels), along with the process note. These are repackaged existing samples, not newly generated editorial outputs. See [evaluation status](docs/EVAL.md) for the current structured-contract fixes and live verification.

## Reliability update (3 December 2026)
Editorial mode uses dedicated creative, screenplay and storyboard prompts; exact article ID enums and bounded score contracts; safe ID/score formatting normalization; targeted content-item and selection-detail repair; narration-derived scene timing; and exact shot excerpts from cumulative word offsets. The code does not invent references, promote failed treatments or bypass review. Use `--resume` with the same output directory, model and inputs to reuse validated checkpoints. Checkpoints are keyed by code version and full request; changed inputs invalidate them. Drafts that pass deterministic checks may be cached before their separate semantic review; review must still pass. Provider failures stop rather than triggering creative repairs. The earlier native GitHub run stopped at HTTP 429, and the user reported fresh-key local runs failing pre-storyboard validation on old code. No fresh native pass is claimed for this revision. [Regression evidence](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47065251030) passed 44 tests and five V1 replays; the subsequent winner-details refinement is covered by the next CI run.
