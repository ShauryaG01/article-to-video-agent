# Sherpa Video Creative Playbook — V2

## North star
Teach one useful writer behavior per lesson. A viewer should be able to perform the action without re-reading the article; the article remains the authoritative reference. A video is not a spoken summary. Optimize comprehension and application before downstream growth, not merely views.

## Evidence and reference library
This is a source-based instructional design review, not a measured audiovisual teardown. No fresh cut-rate, audio-energy or frame measurements were performed. V1's four TED-Ed transcript measurements remain in reference/style_profile.measured.json; do not infer shot timings from transcripts.

| Reference | Design principle to adapt | Avoid copying |
|---|---|---|
| [Pixar in a Box: Introduction to character](https://www.khanacademy.org/humanities/hass-storytelling/storytelling-pixar-in-a-box/ah-piab-character/v/piab-characters) | Demonstrate a practical character-development task before asking the learner to apply it. | Pixar IP and artwork |
| [Pixar in a Box: Internal vs external features](https://www.khanacademy.org/partner-content/pixar/storytelling/we-are-all-characters/v/character-1) | Separate observable behavior from motivation; useful for villains. | Studio footage |
| [Every Frame a Painting: Jackie Chan – How to Do Action Comedy](https://www.youtube.com/watch?v=Z1PCtIaM_GQ) | Example-first analysis; make the technique visible. This is a proposed adaptation based on the published lesson description, not a shot-by-shot measurement. | Film footage |
| TED-Ed (V1 transcript study) | Concrete question, narrative payoff, coherent visual language. | Treating average WPM as a quality target |
| [Brame 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5132380/) | Signaling, segmentation, removing extraneous detail, complementary audio/visual information, active learning. | Adding decoration that competes with instruction |
| [Guo, Kim & Rubin 2014](https://doi.org/10.1145/2556325.2566239) | Short, focused educational videos; engagement evidence from MOOCs, not proof of Sherpa learning impact. | Assuming watch time proves learning |

## Choose a treatment
| Intent | Best treatment | Audio | Visual proof |
|---|---|---|---|
| Craft skill | Audio demonstration, then annotated replay | Perform example with appropriate tone, switch to coach | Reveal and annotate actual lines |
| Character craft | Case study with conflict, reveal, return | Distinct character and coach delivery | Perspective split, conflict and payoff |
| System concept | Cause/effect simulation | Clear neutral narration | Animate objects, conditions, state changes; distinguish illustrative data |
| Rules and eligibility | Decision tree + verified UI | Plain, precise, no promises | Gates, qualifiers, screenshots |
| Product onboarding | Task-led walkthrough | Calm, concise coach | Actual product capture; label schematic reconstruction |

For mixed articles, pick the treatment that best serves the next action. Preserve material conditions and disclaimers even if they make the narrative less sleek. Propose three genuinely different treatments, select one on educational fit, grounding, feasibility and engagement, not novelty alone.

## Art direction
- Working identity: near-black ink, off-white paper, coral highlight, muted lavender; not an official brand kit. One type hierarchy; mobile-first safe margins. Never use unrelated stock footage.
- Each shot has one purpose: orient, demonstrate, reveal, compare, diagnose, or prompt action. Use real transformations, not constant zoom or word-by-word pop captions. Keep text short, preserve exact quotations.
- Use a sustained shot when viewer needs to inspect an example; change composition when information changes. 4–8s is a provisional beat range, not a compulsory cut rate.
- Illustrate conceptual behavior without numbers unless sourced. Do not fabricate product screenshots. Gold uses article image references; onboarding requires product-team capture or clearly marked schematic.
- A calm readable subtitle track is separate from labels. Audio must carry the explanation even if a writer looks away; captions and visuals must support muted preview, not compete with narration.

## Sound direction
Narration and sound design should teach: dramatic openings can use one subtle atmosphere and intentional silence; procedural lessons remain dry and intelligible. Separate music, SFX, narration; keep effects under VO and avoid implying invented events. Verify licenses and pronunciation. TTS is a scratch track until a human listens. No copied show audio or music.

## Review gates
1. Source: immutable extracted article, source IDs and timestamp/version; verify screenshot availability.
2. Editorial: each spoken and visual claim linked to evidence; verify negation, units, qualifiers, numbers, causal relations and material omissions. Inference labeled. Reviewer can block release.
3. Creative: learning outcome and example-first treatment, visual purpose, pause/recall/application. Reject generic recap.
4. Technical: scene and shot timing, complete narration, no overlap/gaps, caption readability, verified assets, sound mix, mobile preview. Run actual render QA.
5. Human signoff: editorial + creative editor, product owner for UI/policy, growth owner for placement and outcome.
Suggested score (not validated): accuracy 25, learning 20, narrative 15, visuals 15, audio 10, production 10, actionability 5. 85/100 proposed threshold; hard fail overrides. No automated score is an approval.

## Measurement
Map exposure → start → teaching moment reached → comprehension → application → downstream outcome. Randomize at writer level where feasible; compare equivalent eligibility/traffic, measure intent-to-treat; pre-specify metric, guardrails, analysis window and sample size based on baseline data. First test article-only vs article+video; after lift is shown test treatment/hook on same body. Examples: hook lesson → opening exercise completed, early episode retention exploratory; Gold → eligible application quality, guardrail rejection/attempt waste; onboarding → first draft, guardrail support tickets. No baseline or lift asserted.

## Collaboration / controls
Growth owns audience, placement and experiment; editorial approves article meaning, examples and omissions; creative editor owns treatment, art and audio; product verifies UI and current policy. Asset license and source hash live in review manifest. Agent proposes; editor can edit scene or reject. Regenerate only affected scenes, then re-review dependent claims and rerender. Track revisions and compare versioned outputs. Use human feedback before wider rollout.
