# Process note — how to run and operate the editorial agent

**Current mode:** `--editorial` on integrated-v3. For the evaluation narrative and creative rationale, start with [SUBMISSION_NOTE.md](SUBMISSION_NOTE.md). This document covers operations. Earlier notes are preserved in [archive](archive/README.md).

## 1. Scope and workflow
An Academy URL becomes an editor-ready screenplay and storyboard for a 3–4 minute explainer. No TTS, rendered video or automatic publication is part of this mode. See [workflow](flowchart.svg). The original five packages and media remain unchanged.

| Stage | Responsibility | Artifact |
|---|---|---|
| Extract | Deterministic article parsing, block IDs, In-short bullets | article.json |
| Growth | One audience, action, primary metric, guardrail and three sourced hooks; validate | growth_brief.json |
| Content | Mandatory summary bullets plus source-ledger items, omissions, prerequisites, misconception, budget | content_plan.json |
| Creative | Three alternatives, weighted eligible choice, reference evidence, controls and learning assessment | creative_plan.json, learning_assessment.json |
| Screenplay | Source-cited VO, BGM/SFX notes, timing, visual purpose and objects | screenplay.json/.md, checks.json, growth_brief.md |
| Review | Code checks then semantic and quality review; repair once if needed | creative_review.json |
| Storyboard | Timed shots, exact VO coverage, composition, state changes and asset evidence | storyboard.json/.md/.html |
| Review & handoff | Code + semantic/quality gates; repair once; no approval by model | package_status.json, editorial_handoff.md on pass |

Growth validation failure stops the editorial path. Content and creative plan may be repaired once. Screenplay and storyboard each have one repair by default; persistent errors block. Provider errors may interrupt before final status; inspect the run log and manifest, not just file existence. Use fresh output directories to avoid stale files.

## 2. Run

From the repo root, with Python and dependencies installed:

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m sherpa2video https://sherpa.pocketfm.com/academy/plan-your-story/outline-your-first-10-episodes \
  --provider gemini --model gemini-3-flash-preview \
  --editorial --review-provider gemini --review-model gemini-3-flash-preview \
  --out editorial-output
```

Set GEMINI_API_KEY securely in the environment or GitHub Actions secret. Do not commit credentials. The command uses same-model review, not independent verification. To use a separate family, set OPENROUTER_API_KEY and explicitly choose an available named :free model via --review-provider openrouter --review-model. Availability, quota and data policies vary; public Academy content only. No implicit model fallback. See root README for examples and [EVAL](EVAL.md) for actual run status.

`--editorial` implies `--creative`; legacy replay is a separate path for existing V1 fixtures. `python -m sherpa2video.editorial_batch` attempts two holdouts then five development articles; default 20 logical model calls, minimum seven per complete article before repair/retry. EDITORIAL_START is a zero-based offset, not a true checkpoint resume. EDITORIAL_OUT must point to a fresh folder. No full batch has passed. Transient API retries are bounded; hard Gemini free-tier request quota stops immediately.

## 3. Controls and ownership
| Owner | Controls / intervention | Current mechanism |
|---|---|---|
| Growth | Segment, objective, CTA, metrics, hook test | growth brief and manual feedback |
| Content editor | Mandatory claims, qualifiers, examples, omissions | content plan and source evidence; review manually |
| Creative lead | Reference, treatment, cut/beat ranges, narrative, style, voice and asset needs | creative plan and handoff; select/override via editing inputs and regenerating |
| Editor | Shot timings, exact VO, objects, state changes, framing and transitions | storyboard JSON/HTML/MD and editorial_handoff.md |
| Reviewer | Source accuracy, coverage, quality, flags | creative_review.json, checks.json, package_status.json |

The code validates structured fields and certain relationships, not actual visual execution. Per-scene regeneration, interactive approvals and downstream rendering enforcement are not implemented. The handoff is a specification for discussion, not a claim that assets already exist.

## 4. Handoff acceptance
Read [REVIEW.md](REVIEW.md) for editorial acceptance. Require status pending_human_review and fresh artifact set; check reviewer independence and unresolved flags. A self-review may aid iteration but cannot be represented as independent. Human approval is external to the code. No automated publication.

## 5. Where to go next
Use [Recommendations](RECOMMENDATIONS.md) for fixed P0/P1 scope. For optional older rendering work, see the archived notes, not the current workflow.
