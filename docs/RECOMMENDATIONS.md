# Recommendations

What I would do next, in order of value. Everything here is a recommendation, not something already built or measured.

## 1. Product (Sherpa and growth)
1. **Ship one video per funnel step first.** Sherpa in five minutes (sign-up, no series), Write an opening that hooks (about to publish), How to apply for a Gold contract (qualified writers). Each has one action to cause. See process note section 1.
2. **Test the hook before the body.** Three hook variants per video, taken verbatim from the article (growth_brief.json). Same body, so only the first 15 seconds differ. Decide on action rate (typed an idea, published, applied), with a holdout that gets no video.
3. **Judge on the guardrail too.** A lift in action rate with a worse quality signal (for example a lower approval rate on Gold applications) is a net loss. Fix the qualifier, not the hook.
4. **Keep a human on the claim check until the automated one exists.** Every video flags its own inferences; a person signs off on flags before publishing.

## 2. Agent quality
1. **Run the agent against a live model on all Sherpa modules** and compare error rates (invented numbers, fake quotes, meaning flips). Only a stub test exists today because no API key was available.
2. **Add a second-model semantic faithfulness check.** A different model verifies each spoken claim against its cited article block and flags added or dropped quantifiers (most, every, at least), negation and unflagged inference. This replaces the manual re-read in docs/REVIEW.md.
3. **Gate publication on flags.** Any "inference" or "omitted" flag needs a named reviewer, not a default pass.

## 3. Video production
1. **Listen to every narration clip.** Word-match against the script (Whisper) is 90 to 100% per scene, but tone and pronunciation were not reviewed by a person.
2. **Pull the brand font, palette and logo** from Pocket FM guidelines. The current palette is generic.
3. **Measure retention** on two hook variants of one video. Cut rate, cold-open hook and the closing callback are design choices, not proven lifts.
4. **Licensing.** Use only the writer's own or Pocket FM's images for the application. Before any public release, replace Pocket FM screenshots with licensed or owned assets and keep the per-asset provenance file.

## 4. Repo hygiene
- Keep the repo private until Pocket FM has seen it. Revoke the access token after submission.
- Do not commit rendered videos; they are rebuilt from `hf_export.py`.
