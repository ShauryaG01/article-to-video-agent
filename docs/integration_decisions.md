# Integration decisions — V1 foundation + selected V2 changes

This supplement updates the technical status in the existing process note, not its creative observations. V1 audio, rendered cuts, captions, HyperFrames/GSAP, source extraction, growth brief, screenplay and storyboard contracts remain the baseline. Existing five samples are not relabelled as integrated live generations.

| Decision | Chosen / why | Rejected / trade-off | Control |
|---|---|---|---|
| Agent shape | Add a creative plan after the growth brief. Compare three teaching treatments, not three more hooks. A writer's next action stays the anchor. | A separate V2 pipeline loses the growth brief and renderer contract. | Selected index, reasons, rejected alternatives, format. |
| Reference | TED-Ed transcript pacing for explanation; Pixar in a Box for craft demonstration; Notion for product guidance; Sherpa examples for story hooks. | Copying a single channel's artwork or inventing its visual measurements. | Catalog IDs, evidence level, treatment-specific reason. |
| Visual system | V1 flat illustrations, calm captions and actual verified UI where needed. Choose the teaching mechanism by article; distinguish shots from information changes. | Generic kinetic slides, decorative stock or fabricated UI. | Palette, framing, asset dependency, visual proof, shot and beat ranges, exceptions. |
| Pacing | Proposed ranges: craft 4–8s per composition, concept 6–10s, product/policy 7–15s; shorter meaningful reveals inside a shot. Hold for reading. | One universal cut interval; continuous zoom solely for motion. | Shot and beat ranges, rationale, hold exceptions. No causal retention claim. |
| Audio | Keep Charon, real word alignment, straight cuts and narration-only baseline; specify BGM/SFX in the screenplay but allow none. | Scratch TTS or obligatory music. | Voice, audio policy, transition, editor approval. |
| Accuracy | Keep deterministic V1 checks; add semantic review of screenplay AND storyboard, bounded repair, coverage of every scene/shot. | Word overlap alone; replacing rules with a model. A model review is fallible. | Source fingerprint, reviewer provider/model, issue severity and repair history. |
| Learning | Record a sourced question, expected answer and application exercise. | Treat watch time as learning. | Objective, assessment and transfer tied to growth brief. |
| Production | Preserve original audio and render infrastructure. New scripts require new matching narration and alignment, and human signoff. | Import V2 scratch videos or simplified storyboard format. | V1 renderer unchanged; approval is an operational gate, not automatically enforced by renderer. |

## Reference evidence
- Four TED-Ed transcript measurements: mean 143 WPM and 15.9 words/sentence (existing measured profile). YouTube blocked full frame retrieval. Do not claim their shot rate was measured.
- Two supplemental Commons references successfully decoded using FFmpeg in the prior [open-reference run](https://github.com/ShauryaG01/article-to-video-agent/actions/runs/46849121721): How to Tell a Story (176.983s, 7.8 candidate changes/min, median interval 5.92s, 44 sampled frames) and Motion Graphics Animation (48.003s, 7.5/min, 2.67s, 24 frames). Candidate changes are threshold-based, not editorial cuts. Neither proves an optimal cadence.
- Reference links and proposed ranges in `reference/creative_reference_catalog.json`. Scripts `frame_analysis_v2.py` and `open_reference_study.py` allow repeat measurements.

## Verification boundaries
Automated integrated tests use a stubbed LLM and the existing screenplay/storyboard fixtures. The unseen article fixture is real but not a fresh native-model run. The external page-grounded holdout experiment in `research/holdout/` generated a 586-word draft despite claiming 382; it also confused causal knowledge and genre qualifiers. A later editorial repair is retained, not represented as autonomous or approved. Its external reviewer identity is unspecified. Separate configured writer/reviewer providers are supported by the code, but native live-provider performance is unmeasured.

The original note remains valid for the V1 render measurements. No new audio/video was created in this integration. Existing outputs may represent earlier edits; use samples as current replay inputs and generate new outputs into a fresh directory. The Gold sample claim annotation was corrected from verbatim to paraphrase, with no spoken text change.
