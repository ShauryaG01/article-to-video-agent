# Integration decisions — V1 foundation, creative mode and editorial mode

Updated 3 December 2026. This is the technical change record, not a second creative submission. See [Submission note](SUBMISSION_NOTE.md) for the decisions and why.

| Capability | V1 baseline | Creative V3 | Editorial mode |
|---|---|---|---|
| Extraction and growth | Source blocks, audience, action, metrics, hooks | Retained | Retained; invalid growth blocks |
| Content selection | Implicit in script | Learning objective | Explicit ledger, exact mandatory In-short items, canonical IDs, scope/word budget |
| Reference | Four measured TED-Ed transcripts | Catalog and format-specific hypotheses | Expanded catalog + reference intelligence injected |
| Treatments | General style direction | Three alternatives, selected/rejected rationale | Weighted scores, eligibility, highest passing treatment, narrative beats |
| Screenplay | Rich source-cited scene schema | Creative plan context | Adds ledger IDs, voice direction, visual intent/objects/state change/reason, strict WPM |
| Storyboard | Timing/framing/VO excerpts | Timing gaps and semantic review | Exact normalized VO coverage, object states, asset evidence, cut/hold reason |
| Review | Deterministic + lexical/manual | Semantic checks for both specs, bounded repair | Mandatory content coverage + weighted quality scorecard; 85 threshold |
| Handoff | JSON/MD/HTML | Review manifest | Status and editorial_handoff.md after all gates; human approval external |
| API | Provider abstraction | Configurable reviewer | Transient retries, hard quota stop, named free OpenRouter adapter, bounded batch |
| Rendering | Existing V1 sample tools/media | Preserved | Explicitly out of scope; unchanged |

## Why retain V1
The source extraction, growth brief, rich screenplay/storyboard contracts and original media provide the foundation. Replacing them with a simplified second schema would discard working behavior. The upgraded mode is opt-in (`--editorial` implies `--creative`), so the legacy replay remains intact. The original V1 videos and narration are historical demonstrations, not new editorial-mode evidence.

## Code map
- sherpa2video/extract.py, growth.py: source and purpose.
- sherpa2video/creative.py: treatment plan, semantic reviewer, reference IDs and timing checks.
- sherpa2video/editorial.py: content ledger, scoring, written-spec checks, handoff.
- sherpa2video/pipeline.py: stage order, repairs, manifests and outputs.
- sherpa2video/llm.py: provider calls, bounded retry, free-only named OpenRouter.
- sherpa2video/editorial_batch.py: five development + two holdouts; bounded model calls.
- tests/test_editorial.py, tests/test_creative_integration.py: simulated generation and failure-path checks.
- reference/REFERENCE_INTELLIGENCE.md and creative_reference_catalog.json: evidence levels and proposals.

## Boundaries
39 tests and five V1 replays passed; native editorial output and independent evaluation remain unverified. Model scores and asset claims need human review. WPM is a planning estimate, not synthesized audio length. Shot range exceptions are justified in text, not validated for effectiveness. API failures can interrupt before a terminal manifest; use fresh output directories and inspect run logs. No automatic editor approval, scene-specific regeneration, real writer metrics or downstream renderer control. See [EVAL](EVAL.md) for actual evidence.
