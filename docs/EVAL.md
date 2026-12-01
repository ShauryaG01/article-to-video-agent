# Evaluation of the five samples

Produced by `python -m sherpa2video.eval_all`. Word-overlap scoring against the cited article blocks. It is a triage tool for a human reviewer, not a proof of faithfulness.

| Sample | Validator errors | Grounding mean | Sentences <0.6 | Claim support mean | VO wpm | Avg sentence words | Sentences <=12 words |
|---|---|---|---|---|---|---|---|
| how-listeners-find-your-story | 0 | 0.957 | 2 | 1.0 | 147 | 13.6 | 51% |
| how-to-apply-for-a-gold-contract | 0 | 0.898 | 1 | 1.0 | 119 | 9.0 | 77% |
| sherpa-in-five-minutes | 0 | 0.973 | 1 | 1.0 | 131 | 10.2 | 67% |
| villains-and-rivals-listeners-love-to-hate | 0 | 0.918 | 1 | 1.0 | 132 | 10.8 | 67% |
| write-an-opening-that-hooks | 0 | 0.99 | 0 | 0.99 | 122 | 9.8 | 71% |

Reference videos (TED-Ed, measured): 143 wpm, 15.9-word sentences, 34% of sentences <=12 words.

## Sentences the checker wants a human to look at
- how-listeners-find-your-story, scene 1 (0.0): So who are they, and how did they end up there?
- how-listeners-find-your-story, scene 10 (0.33): That's exactly who is about to read them.
- how-to-apply-for-a-gold-contract, scene 6 (0.5): Three of them ask you to write about the story itself.
- sherpa-in-five-minutes, scene 9 (0.2): So we're back at the box where we started.
- villains-and-rivals-listeners-love-to-hate, scene 5 (0.25): But villains aren't built the same everywhere.
