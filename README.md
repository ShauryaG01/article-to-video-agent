# Article-to-Video Agent for Sherpa Academy

Turns a Sherpa Academy article URL into a video-ready package: screenplay (VO, BGM, SFX, visual notes), storyboard (shots, timing, transitions), reviewer flags and automatic faithfulness checks.

```
URL -> extract (code) -> growth brief (LLM + checks: who, which action, metric, hook variants) -> screenplay (LLM) -> checks (code) -> [repair x1] -> storyboard (LLM) -> checks (code) -> files
```
Flowchart: `docs/flowchart.png`. Decisions and honest limits: `docs/process_note.md`.

## Run
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...        # or OPENAI_API_KEY / GEMINI_API_KEY
python -m sherpa2video https://sherpa.pocketfm.com/academy/write-your-episodes/write-an-opening-that-hooks \
       --provider anthropic --model <model-name> --out outputs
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

## Integrated creative mode (V1 + selected V2 improvements)

Use the existing command with `--creative` to add a structured creative plan after the validated growth brief, then semantic checks of both screenplay and storyboard. The original schemas and production tools remain unchanged. The five saved V1 examples remain the baseline; this mode does not regenerate or overwrite their narration.

```bash
python -m sherpa2video tests/fixtures/outline-your-first-10-episodes.html \
  --provider anthropic --model YOUR_WRITER_MODEL \
  --creative --review-provider gemini --review-model YOUR_REVIEW_MODEL \
  --out integrated-output
python -m unittest discover -s tests -v
```

Configure the two provider API keys in your environment; do not commit keys. Omitting the reviewer options uses the configured writing model for a separate review call (not independent-model evidence). A different reviewer provider needs its own model. The original `--provider replay` remains unchanged; creative mode intentionally does not claim replay as a live model test.

New sidecars: `creative_plan.json` (three treatments, rationale, references, controls and rejected alternatives), `learning_assessment.json` (proposed recall and transfer), `creative_review.json` (source fingerprint, review attempts, provenance and final status). A failed or unavailable reviewer blocks the candidate. A successful review means pending human review, not publication approval. The renderer does not enforce this manifest; the operator must verify it before rendering. Use a fresh output directory per run, not the original sample or production directories. Do not pair revised scripts with the old audio.

Decision rationale: [integration supplement](docs/integration_decisions.md). Original [process note](docs/process_note.md) remains the main narrative. The native live-provider path remains unverified; CI uses stubbed model responses and real fixture replays, not paid API calls. External experiments are retained separately in `research/holdout/` and do not count as successful native runs.
