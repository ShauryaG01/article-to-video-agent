# Article-to-Video Agent for Sherpa Academy

Turns a Sherpa Academy article URL into a video-ready package: screenplay (VO, BGM, SFX, visual notes), storyboard (shots, timing, transitions), reviewer flags and automatic faithfulness checks.

```
URL -> extract (code) -> screenplay (LLM) -> checks (code) -> [repair x1] -> storyboard (LLM) -> checks (code) -> files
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
python -m sherpa2video.animatic outputs/write-an-opening-that-hooks/storyboard.json outputs/write-an-opening-that-hooks/animatic.mp4
python -m unittest discover tests -v
```

## Layout
- `sherpa2video/extract.py` article to ids-annotated blocks (paragraphs, lists, examples with source, tables, image alt text)
- `sherpa2video/validate.py` deterministic checks (numbers, verbatim quotes, citations, inference flags, runtime, pacing, coverage)
- `prompts/` system prompts; `schema.py` output shapes; `llm.py` provider layer (stdlib only)
- `samples/` the LLM responses used for the five sample runs; `outputs/<slug>/` rendered results
- `reference/analyze_reference.py` yt-dlp + ffmpeg pacing analysis for reference videos

## Samples (5 modules)
| Module | Article | Runtime | Output |
|---|---|---|---|
| Write your episodes | Hook a new listener in your first 130 words | 3:51 | `outputs/write-an-opening-that-hooks/` (full 32-shot storyboard + animatic) |
| Earn | How do I apply for a Gold contract? | 3:24 | `outputs/how-to-apply-for-a-gold-contract/` |
| Grow your audience | How does Pocket FM decide who hears my story? | 3:56 | `outputs/how-listeners-find-your-story/` |
| Build characters | Villains and rivals listeners love to hate | 3:42 | `outputs/villains-and-rivals-listeners-love-to-hate/` |
| Getting started | How to use Sherpa in 5 minutes | 3:32 | `outputs/sherpa-in-five-minutes/` |

The sample responses were authored by an LLM in-session (no API key was available) and verified with the repo's own checks; see the process note.
