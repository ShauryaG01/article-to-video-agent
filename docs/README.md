# Sherpa Academy — submission documentation

Updated 3 December 2026 • integrated-v3 / editorial mode • scope ends at screenplay and storyboard.

**Start here:** [Submission note](SUBMISSION_NOTE.md). It is the decision-first narrative for Balaji and the creative team. [Process note](process_note.md) is the operating guide, not a second competing submission.

| Read | Purpose |
|---|---|
| [Submission note](SUBMISSION_NOTE.md) | Problem, decisions, rejected alternatives, evidence, controls and limitations |
| [Workflow](flowchart.svg) · [Editable DOT](flowchart.dot) | Actual editorial-mode stages and failure paths |
| [Content and creative decisions](CONTENT_AND_CREATIVE_DECISIONS.md) | Source-specific plans for the five Academy lessons |
| [Process note](process_note.md) | Run instructions, artifacts, editor handoff |
| [Integration decisions](integration_decisions.md) | V1 → creative mode → editorial mode; implementation boundaries |
| [Evaluation](EVAL.md) | Verified tests, baseline metrics, native-run failures and quality gates |
| [Review](REVIEW.md) | Faithfulness review, independence labels, human checklist |
| [Recommendations](RECOMMENDATIONS.md) | Remaining P0, P1 and product experiment plan |
| [Reference intelligence](../reference/REFERENCE_INTELLIGENCE.md) | Research and observed versus proposed techniques |
| [Archive](archive/README.md) | Historical iterations and old diagram; not the current status |

## Current status at a glance

39 Python tests and five original fixture replays passed in [CI](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47059317143). The original five sample packages are available, but fresh native editorial-mode generation and independent review remain unverified: the live run was blocked by malformed content-plan fields, then Gemini free-tier quota exhaustion. Existing media are optional historical demos, unchanged by this iteration. No production claims are made. See [EVAL](EVAL.md) for evidence and [recommendations](RECOMMENDATIONS.md) for the next actions.

## Latest status — structured contracts and submission boards (3 Dec 2026)
The user reports a replacement Gemini key works and three separate local editorial runs failed at different validation stages (source refs, missing treatment rationale, no eligible treatment) before storyboard. This supersedes quota as the user's immediate local blocker; those local logs are not committed. The code now passes article-specific JSON response schemas to Gemini for content, creative plan, screenplay, storyboard and review; source IDs are enumerated, required fields are explicit, eligible ranking is computed in Python, and diagnostics are more specific. Actual semantic, factual, timing and quality gates remain. [CI](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47063150256): 41 tests and five baseline replays passed. [Native follow-up](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47063218606) was triggered; no passing native package is claimed pending the actual result. The [submission index](../submission/README.md) now links all five illustrated baseline boards (115 existing panels) and screenplays, clearly labelled V1 and not new native editorial output.
