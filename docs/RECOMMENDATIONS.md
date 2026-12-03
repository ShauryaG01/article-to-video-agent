# Recommendations — fixed submission scope

The objective is a strong article-to-screenplay-and-storyboard package plus a defensible creative note. Video creation is a stretch goal and excluded from this backlog.

## Retain what works
Article extraction and citations, growth brief, original screenplay/storyboard schemas, deterministic checks, creative treatment framework, learning assessment, semantic gates, 39-test regression suite and five original replays. Preserve the original media.

## P0 — before claiming the upgraded agent is validated
| Workstream | Status | Acceptance |
|---|---|---|
| Content prioritisation | Implemented + stub-tested | Native content ledger passes and human verifies mandatory facts and omissions |
| Reference intelligence | Integrated; partial research | Cite evidence levels, defend transfer and proposed pacing; deepen primary audiovisual analysis if access is available |
| Creative decision framework | Implemented + stub-tested | Native plans show three eligible alternatives, justified choice, specific controls and visual proof |
| Editorial evaluation | Implemented + stub-tested | Native screenplay/storyboard review reports with coverage, evidence and repair; human check; independent model family when available |
| Live output validation | Native validation failures reported; structured-contract fix awaiting live proof | Five fresh development packages and two unseen articles; retain failures and inspect output rather than silently correcting |
| Consolidated process note | Completed | [Submission note](SUBMISSION_NOTE.md), workflow, evaluation and limitations consistent |

Earlier GitHub run reported 20 free-tier requests; seven calls minimum per complete package. The user now reports quota is available but local validation fails. Prioritize verifying the structured-contract fix. Add an available OpenRouter key/model or wait for quota reset through the provider; do not switch to paid models without approval. OpenRouter is free-model-only in the adapter but native availability is not verified. Prioritize one end-to-end holdout before launching the full batch.

## P1 — strengthen after core validation
| Workstream | Next step |
|---|---|
| Evaluation | Blinded human comparison against V1; adversarial source-error dataset, inter-reviewer disagreement |
| Collaboration | Named editorial checkpoints and editable approvals; per-scene regeneration |
| Reference depth | Expand representative primary video frame/audio profiles and test hypotheses |
| Reliability | Checkpoint/resume, response caching, token/cost tracking, actual returned-model logging; bounded retry already exists |
| Generalisability | More holdouts across modules, article layout variations and source changes |
| Growth | Contextual distribution, analytics instrumentation and controlled experiments |

## Product rollout hypothesis
Place onboarding after signup without a series; hook lesson during first-episode drafting; villains lesson during character development; discovery lesson when early retention is weak; Gold guide for eligible writers. These triggers require product-team confirmation and instrumentation. Track exposure → start → teaching-moment reach → comprehension → application → downstream writer action. Compare article-only holdout with article + lesson; test one hook or format variable at a time. Guardrails: support tickets, title churn and wasted/rejected contract attempts. If no action lift or guardrails worsen, iterate or stop rather than scale on views alone.

No live metrics or validated distribution rules are available. No further video polishing or production automation is required for this assignment.

## Latest status — structured contracts and submission boards (3 Dec 2026)
The user reports a replacement Gemini key works and three separate local editorial runs failed at different validation stages (source refs, missing treatment rationale, no eligible treatment) before storyboard. This supersedes quota as the user's immediate local blocker; those local logs are not committed. The code now passes article-specific JSON response schemas to Gemini for content, creative plan, screenplay, storyboard and review; source IDs are enumerated, required fields are explicit, eligible ranking is computed in Python, and diagnostics are more specific. Actual semantic, factual, timing and quality gates remain. [CI](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47063150256): 41 tests and five baseline replays passed. [Native follow-up](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47063218606) was triggered; no passing native package is claimed pending the actual result. The [submission index](../submission/README.md) now links all five illustrated baseline boards (115 existing panels) and screenplays, clearly labelled V1 and not new native editorial output.
