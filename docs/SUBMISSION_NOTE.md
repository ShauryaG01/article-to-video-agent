# Sherpa Academy: article-to-screenplay and storyboard agent

Updated 3 December 2026 • Current editorial mode • [Documentation index](README.md)

## Executive summary
The problem is not to shorten an article. It is to turn one actionable writer lesson into a 3–4 minute audiovisual teaching specification while preserving the source meaning. The primary deliverables are five screenplay packages, a storyboard and the rationale behind decisions. This scope stops at screenplay/storyboard; video rendering is optional and outside the new implementation.

## Workflow
![Current editorial workflow](flowchart.svg)

Article extraction and validation are Python; generation and semantic/quality review use the configured models. Growth must pass; content and creative plans, screenplay and storyboard allow one repair each by default. Persistent errors block. Provider failures can interrupt a run. No renderer is invoked.

## Decisions that matter (and why)
| Decision | Chosen | Rejected alternative | Evidence and uncertainty |
|---|---|---|---|
| Objective | One writer action and one learning objective per lesson; growth brief includes segment, funnel stage, CTA, primary metric, guardrail and hook variants | Views as the sole metric, encyclopedic summaries | Source-specific CTA and content; actual lift unknown |
| Content | Mandatory source ledger, including exact In-short bullets and material qualifications; examples chosen for instructional value; omissions explicit | Condense every paragraph evenly | Deterministic IDs and source coverage + semantic checks; materiality still needs an editor |
| Reference | TED-Ed for explaining mechanisms, Pixar in a Box for demonstration/application, Every Frame a Painting for example-first analysis, Notion for task-led walkthrough, Sherpa for domain examples | Single visual template or copying copyrighted artwork | Official lessons/transcripts plus two supplementary frame samples; primary full video frames were unavailable |
| Teaching format | Three treatments compared; only eligible candidates can win on learning fit (30), fidelity (25), engagement potential (20), feasibility (15), audience fit (10); hard gates override scores | First plausible treatment or one universal format | Scores are explicit editorial judgments; code checks selected highest eligible score |
| Visual language | Continuity of objects, purposeful state changes, selective annotation, meaningful cuts; real verified UI where needed, otherwise labeled schematic | Generic stock imagery, decorative zooms, unverified screenshots | Signaling/coherence principles and supplementary measured frames; no audience test |
| Cadence | Starting composition ranges: craft/character 4–8s; mechanism 6–10s; policy/product 7–15s; within-shot beats respectively 2–5s, 3–5s, 3–6s; hold for readability | Hard cut on a universal interval | Proposed hypotheses, not empirical TED-Ed cut metrics; actual storyboard checks require hold rationale |
| Runtime | 180–240s planned; 125–145 effective WPM overall, 100–155 per scene, exact ordered VO coverage across shots | Padding, 220s timeline with ~94s narration, or rushing | Deterministic word/time estimate; not measured TTS duration. No new audio is created |
| Audio direction | Calm baseline narration, specified emphasis, pauses, intentional silence; BGM/SFX notes may be none or purposeful | Music/sound effects merely to fill space | Previous V1 feedback preferred clean audio; no new narration evaluation |
| Accuracy | Source citations and structural validation followed by semantic review of every scene and shot, with hard blocking for material errors | Word-overlap as proof of meaning | Review is fallible; same-model review is not independent. Independent model option exists but available quota currently constrains it |
| Quality | Weighted written-specification rubric (accuracy 25, instruction 20, narrative 15, visuals 15, audio direction 10, consistency 10, actionability 5); 85/100 threshold and mandatory coverage | Release based on length or score alone | Threshold is proposed, not validated by actual viewers. Hard factual/coverage failures cannot be compensated by score |
| Collaboration | Human editor reviews content priorities, creative treatment, claims and storyboard; candidate remains pending human review | Autonomous publishing | Code records status and rationale; editing/approval workflow is manual |
| Deployment | A/B test hook and treatment using relevant segment and writer action; measure exposure, watch, recall, application and downstream action with guardrails | Assume engagement automatically drives revenue | Product events/experiments are unavailable; distribution is a hypothesis |

## Five article treatments
| Module | Learning objective | Treatment and reference | Essential visual mechanism |
|---|---|---|---|
| Opening hooks | Test and revise the first 130 words | Audio demonstration, Pixar/Every Frame a Painting | Sourced excerpt, reveal unanswered question, annotate lead/change/promise; exercise |
| Villains | Create believable motive and witnessed payoff | Character case, Pixar | Same conflict and differing knowledge; return to payoff |
| Discovery | Understand audience matching and conditional expansion | System simulation, TED-Ed/supplementary motion study | Story card persists, cohort expansion depends on continuation; no fake rate data |
| Gold contract | Confirm eligibility, prepare seven fields and understand next steps | Decision walkthrough, Notion | Conditional eligibility and verified form labels; 50K eligibility is not approval |
| Sherpa onboarding | Start a series, validate Storyboard and open a first draft | Guided tour, Notion | Actual verified task path or clearly labeled schematic |

Article-specific source references, prioritisation, timelines and alternatives: [CONTENT_AND_CREATIVE_DECISIONS.md](CONTENT_AND_CREATIVE_DECISIONS.md). Detailed reference evidence: [REFERENCE_INTELLIGENCE.md](../reference/REFERENCE_INTELLIGENCE.md). Original baseline samples and production history are retained separately.

## What is verified and what is not
- Five existing V1 screenplays/storyboards are available in samples/ and outputs/. They are not fresh editorial-mode native generations. The original videos are optional demos, not evidence of the current agent's written-specification quality.
- Integrated CI passed **39 tests and five original replays** on [47059317143](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47059317143), including the canonical ledger, quota fail-fast, free-only OpenRouter adapter and written handoff. Tests use simulated LLM responses; OpenRouter has not been verified with live credentials.
- Two native Gemini editorial attempts: [47058005092](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47058005092) fetched the real article and returned three JSON responses, then correctly blocked because required ledger fields/summary coverage were missing. Code now inserts exact In-short bullets and canonical IDs before checks. [47058453300](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47058453300) hit HTTP 429 reporting a free-tier request limit of 20 before any model output. No native editorial screenplay/storyboard package has yet passed.
- A reported separate same-model demo had ~94s narration for a 220s plan and a 97s video, with template visual mismatch. The user inspected frames and transcript alignment, not complete audio. It is not treated as a verified full render or independent review. The new scope excludes rendering; planned narration and storyboard completeness are checked.
- The seven-article batch runner uses two holdouts and five development articles. Each full editorial run requires at least seven model calls (49 for all seven, before repairs); current quota is insufficient for the full batch in one quota window. Default cap 20 calls per invocation, no model fallback, stop on failed provider call. No full batch success claimed.
- Gemini same-model review is explicitly labeled self_review; same provider/different model and cross-provider review are supported but require accessible models/credentials. No independent evaluation claim until actually executed.
- No retention, comprehension, cost, editorial-time-saved or production quality claims. These require real tests.

## What the team controls
The article/source ledger; growth objective and metrics; learning objective; references; treatment scores and rationale; narrative beats; voice and audio direction; palette and object continuity; shot range, pacing exceptions, cut triggers; screenplay, shot details; reviewer provider/model; quality threshold; human signoff. The final handoff includes these decisions and exact shot-level instructions. Feedback can revise upstream inputs and regenerate the candidate. No claim that downstream renderer implements these instructions automatically.

## Immediate next step
Run the native editorial workflow with available quota and inspect the candidate, its review history and handoff. Run five development articles and at least two holdouts; preserve failed outputs and compare with V1. The existing five packages and this process note are available for the assignment; do not represent them as fresh editorial generations. The remaining native-generation validation gap must be explicit. Do not delay submission to create additional videos.

## Latest status — structured contracts and submission boards (3 Dec 2026)
The user reports a replacement Gemini key works and three separate local editorial runs failed at different validation stages (source refs, missing treatment rationale, no eligible treatment) before storyboard. This supersedes quota as the user's immediate local blocker; those local logs are not committed. The code now passes article-specific JSON response schemas to Gemini for content, creative plan, screenplay, storyboard and review; source IDs are enumerated, required fields are explicit, eligible ranking is computed in Python, and diagnostics are more specific. Actual semantic, factual, timing and quality gates remain. [CI](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47063150256): 41 tests and five baseline replays passed. [Native follow-up](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/47063218606) was triggered; no passing native package is claimed pending the actual result. The [submission index](../submission/README.md) now links all five illustrated baseline boards (115 existing panels) and screenplays, clearly labelled V1 and not new native editorial output.
