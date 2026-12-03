# Evaluation — evidence and limits

Updated 3 December 2026. Distinguish baseline fixtures, simulated model tests and native calls. No editorial-mode package has yet passed a full native run.

## Verified results

| Evidence | Result | Interpretation |
|---|---|---|
| [Integrated CI, 9746032f](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47059317143) | 39/39 Python tests; 5/5 V1 replays, zero errors/warnings | Structural, regression and stubbed editorial tests; no live LLM quality score |
| [Earlier native creative run](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47054014516) | Live URL parsed; two attempts hit Gemini 503 | Credential available; generation blocked |
| [Native editorial attempt 1](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47058005092) | Live URL; three JSON responses; content-plan gate blocked | Required fields/IDs and five In-short bullets missing; canonical source IDs and summary insertion added afterward |
| [Native editorial attempt 2](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47058453300) | Live URL; HTTP 429; free-tier request limit reported as 20 | No generated screenplay/storyboard; hard quota fail-fast added afterward |
| OpenRouter | Stubbed adapter tests passed | No real key/model response verified |
| Held-out external experiment | Draft then editorial repair retained under research/holdout/ | Not a native agent run, reviewer identity unspecified |

Seven-article batch: five development samples and two holdouts. At least 7 model calls per complete editorial run (49 across seven, before repair/retry); default batch cap 20 logical calls. Quota was the earlier GitHub blocker; the user reports a replacement key works, but local validation failures now block the run. Native semantic and editorial score reliability is not measured.

## Baseline sample measurements (V1, historical)

The following original lexical-overlap report is preserved as a diagnostic, not the editorial scorecard or proof of fidelity. Source: original EVAL.md and sherpa2video.eval_all.

| Sample | Validator errors | Grounding mean | Sentences <0.6 | Claim support mean | VO wpm | Avg sentence words | Sentences <=12 words |
|---|---|---|---|---|---|---|---|
| how-listeners-find-your-story | 0 | 0.957 | 2 | 1.0 | 147 | 13.6 | 51% |
| how-to-apply-for-a-gold-contract | 0 | 0.898 | 1 | 1.0 | 119 | 9.0 | 77% |
| sherpa-in-five-minutes | 0 | 0.973 | 1 | 1.0 | 131 | 10.2 | 67% |
| villains-and-rivals-listeners-love-to-hate | 0 | 0.918 | 1 | 1.0 | 132 | 10.8 | 67% |
| write-an-opening-that-hooks | 0 | 0.99 | 0 | 0.99 | 122 | 9.8 | 71% |
Reference videos (TED-Ed, measured): 143 wpm, 15.9-word sentences, 34% of sentences <=12 words.

Low-overlap sentences can be accurate paraphrases or connective narration; high overlap can conceal reversed negation, changed attribution or qualifiers. The 119/122 WPM baseline samples would not satisfy the new 125–145 overall target without editorial revision. Replays do not apply the new editorial gates.

## Current editorial evaluation

| Layer | What is checked | Consequence |
|---|---|---|
| Content plan | Valid ledger IDs/refs, exact mandatory summary bullets, delivery, scope and runtime/word budget | Block after bounded repair |
| Creative plan | Required decisions, 3 treatments, scores 1–5, highest eligible weighted score, references, rationale | Block after bounded repair |
| Screenplay deterministic | V1 citations/numbers/quotes/flags and runtime; 125–145 overall WPM; 100–155 scene WPM; ledger assignments and visual direction | Errors prevent semantic review until repaired |
| Storyboard deterministic | Timing, gaps, overlaps, duplicate shot IDs, complete chronological VO excerpts (normalized), shot-range exception reasons, state/asset fields | Errors prevent semantic review until repaired |
| Semantic | Accuracy, qualifiers, omissions, visual claims, learning, narrative, feasibility; review every scene/shot; mandatory ledger coverage | Material error, missing report or failed criterion blocks |
| Editorial quality | Seven scored criteria with evidence and improvements | Below 85/100 blocks; one repair default |

Quality rubric: factual accuracy 25, instructional effectiveness 20, narrative 15, visual storytelling 15, audio direction 10, consistency 10, actionability 5. Scores from 1–5 weighted to 100. Threshold 85 is a chosen editorial gate, not a statistically calibrated threshold; a high total cannot override source/coverage failures. The score assesses the written specification, not actual engagement, comprehension, audio or rendering.

## Acceptance and next experiment
Run five development and two held-out articles with explicitly recorded generator/reviewer IDs. Record attempts, completion and blocker rates, word counts, source discrepancies and reviewer disagreements; inspect candidate handoffs manually. Include deliberately corrupted qualifiers, negation, attribution and missing conditions in a future benchmark. Compare against V1 using the same human rubric, blind to generation path where feasible. Report actual sample size and failures; don't turn fixture replay success into a production accuracy percentage.

See [REVIEW](REVIEW.md) for manual checks and [recommendations](RECOMMENDATIONS.md) for priorities.

## Latest status — structured contracts and submission boards (3 Dec 2026)
The user reports a replacement Gemini key works and three separate local editorial runs failed at different validation stages (source refs, missing treatment rationale, no eligible treatment) before storyboard. This supersedes quota as the user's immediate local blocker; those local logs are not committed. The code now passes article-specific JSON response schemas to Gemini for content, creative plan, screenplay, storyboard and review; source IDs are enumerated, required fields are explicit, eligible ranking is computed in Python, and diagnostics are more specific. Actual semantic, factual, timing and quality gates remain. [CI](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47063150256): 41 tests and five baseline replays passed. [Native follow-up](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47063218606) was triggered; no passing native package is claimed pending the actual result. The [submission index](../submission/README.md) now links all five illustrated baseline boards (115 existing panels) and screenplays, clearly labelled V1 and not new native editorial output.

## Reliability update (3 December 2026)
Editorial mode uses dedicated creative, screenplay and storyboard prompts; exact article ID enums and bounded score contracts; safe ID/score formatting normalization; targeted content-item and selection-detail repair; narration-derived scene timing; and exact shot excerpts from cumulative word offsets. The code does not invent references, promote failed treatments or bypass review. Use `--resume` with the same output directory, model and inputs to reuse validated checkpoints. Checkpoints are keyed by code version and full request; changed inputs invalidate them. Drafts that pass deterministic checks may be cached before their separate semantic review; review must still pass. Provider failures stop rather than triggering creative repairs. The earlier native GitHub run stopped at HTTP 429, and the user reported fresh-key local runs failing pre-storyboard validation on old code. No fresh native pass is claimed for this revision. [Regression evidence](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47065251030) passed 44 tests and five V1 replays; the subsequent winner-details refinement is covered by the next CI run.
