# Independent faithfulness review (Dec 2)

A fresh, adversarial re-read of every spoken sentence in the five screenplays against the extracted article text (`outputs/<slug>/article.json`), after the checker and grounding score had already passed. It is a second pass by the same assistant that wrote the samples, with a different brief (find what is wrong), not a different model. A human or a second model check is still the stronger test.

## What was checked
1. **Numbers.** Every digit and spelled-out number in each voiceover and on-screen text, searched in the article text (mechanical), then read in context.
2. **Quotes.** Every quoted string in the voiceover, searched verbatim in the article (mechanical), then read in context.
3. **Claims and meaning flips.** Every sentence read for added or dropped quantifiers (every, most, at least, up to, only), direction (more or less, before or after), negation, conditions, who does what to whom, and anything stated as article fact that the article only implies.
4. **Visuals.** The one data visual (the Grow retention chart) checked against the article's figures.

## Result
| Deck | Wrong numbers | Fake quotes | Meaning flips | Soft issues |
|---|---|---|---|---|
| Sherpa in five minutes | 0 | 0 | 0 | 0 |
| Write an opening that hooks | 0 | 0 | 0 | 0 |
| How listeners find your story | 0 | 0 | 0 | 2 (below) |
| Villains and rivals | 0 | 0 | 0 | 2 (below) |
| Gold contract | 0 | 0 | 0 | 2 (below) |

Soft issues (nothing false, but the wording says more or less than the article):
- **Villains, scene 8:** "Most weak villains fail in the same few ways." The article lists six "Mistakes to avoid" and says nothing about how common they are. "Most" is the script's wording. Now flagged in the screenplay; fix on re-record is "Avoid six mistakes".
- **Villains, scene 9:** "She was there to be paid back where everyone could see it" applies the article's small-villain principle to Ms. Gray. Reasonable, was already flagged as inference.
- **Gold, scene 4:** reads six of eight "what editors look for" items and calls them "the standards". It drops "A clean author track record" (the 50,000-word item is covered in scenes 1 and 3). Now flagged as omitted.
- **Gold, scene 6:** "Three of them ask you to write about the story itself." Counts three long-text fields; the article does not say it that way. Was already flagged.
- **Grow, scene 10:** the callback "those few dozen strangers are who is about to read them" ties the intro to the closing advice. Inference, was already flagged.
- **Grow, chart:** the Ep 10+ bar was drawn at 97 with the label "Ep 10+", but the article says "at least 97". Label is now "Ep 10+ (97+)" in `samples/how-listeners-find-your-story/art.json`. The approved video has to be re-rendered to show it.

## What this does not prove
Word-level and sentence-level meaning only. It does not check that the structure and emphasis of a whole script match the article's priorities, and it has no live-model error rate to compare against.

## Fixes applied (Dec 2)
- Villains scene 8 re-recorded: "Avoid six mistakes: ..." (was "Most weak villains fail in the same few ways").
- Gold scene 4 re-recorded: "Here is some of what our editorial team looks for in Gold today" (was "the standards").
- Grow chart label "Ep 10+ (97+)" in the re-rendered Grow video.
- The two new clips are TTS (Charon), level-matched, and checked against the script with Whisper (Villains 8: 98%, Gold 4: 100%).
