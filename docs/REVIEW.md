# Faithfulness and creative review

## Status
This is the review protocol for editorial mode plus an honest record of the earlier review. **The Dec 2 V1 pass was a second reading by the same assistant, not independent review.** The old title was misleading. The complete historical report is preserved in [archive/REVIEW_V1.md](archive/REVIEW_V1.md).

Current code supports a separate reviewer, but no native editorial package with independent model review has passed. The separate user-reported same-model demo is not independent evaluation. See [EVAL.md](EVAL.md).

## Review layers
1. Deterministic checks: source ID existence, known numbers, verbatim quotations, flagged inferences, timing and mandatory ledger assignment. These do not prove that a cited block supports a claim.
2. Semantic model review: compare every scene and shot to the actual source; check entities, numbers and units, quantifiers, negation, causality, attribution, eligibility, omissions and implied visual facts. Every required item must be present exactly once in the review report. A missing or malformed reviewer response blocks the candidate.
3. Editorial model review: mandatory ledger coverage, quality evidence by criterion and improvements, minimum 85/100; hard errors override scores. See [EVAL.md](EVAL.md).
4. Human review: no automated approval. Resolve flags, review content selection and editorial choices; verify UI/asset dependencies, then sign off outside the agent.

## Review independence labels
| Manifest value | Meaning |
|---|---|
| self_review | Same configured provider and model, separate prompt/call. Not independent |
| same_provider_different_model | Different configured model, same provider. Confirm actual model family; not independent by default |
| cross_provider | Different configured provider. Confirm the actual model family and access; a gateway could route to the same family |

No silent model substitution. OpenRouter named free models are supported, but live access remains unverified. Record configured and, when available, actual returned model identity in any external evaluation. The current manifest records configured identity, not independent certification.

## Editorial acceptance checklist
- [ ] Article snapshot and fingerprint match the source; current policy/UI owner verified where applicable.
- [ ] Every mandatory claim is spoken and source-supported; all qualifications and material conditions survive compression.
- [ ] Quotes, names and figures preserve their original context; inferences and omissions are explicit.
- [ ] The selected format serves the learning objective; rejected alternatives and evidence are specific.
- [ ] Narration fits the 180–240s planned runtime and WPM constraints; actual TTS duration is outside scope.
- [ ] Every storyboard excerpt covers the screenplay in order; no timing gaps or overlaps.
- [ ] Visual intent and state changes add meaning; no fake UI, unsupported chart data, or unrelated template copy.
- [ ] Voice/BGM/SFX are purposeful notes; no implication that audio exists or has been listened to.
- [ ] Assessment checks recall and application; CTA and guardrails match the growth objective.
- [ ] Check package status, review history, all flags and score evidence. Resolve remaining human issues before handoff.

## Original sample findings (historical)
The Dec 2 same-assistant pass reported no wrong numbers, fake quotes or meaning flips in its reviewed candidates; it identified six soft findings across Grow, Villains and Gold, including an unsupported “most”, omission of a clean author track record from a list presented as exhaustive, and the 97+ retention chart qualifier. Two wording corrections and a chart-label correction were reported. These are historical observations, not proof of current native quality or comprehensive independent accuracy. The later audit also identified the 25K visibility condition as important; the current content plan requires it. See the archived report and [article decisions](CONTENT_AND_CREATIVE_DECISIONS.md).
