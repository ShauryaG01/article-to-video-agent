import copy, json, pathlib, unittest
from sherpa2video import evaluate, extract
from sherpa2video.render_video import raw_tokens, words_of

ROOT = pathlib.Path(__file__).resolve().parent.parent
SP = json.load(open(ROOT / "samples/write-an-opening-that-hooks/screenplay.json"))
ART = extract.load(str(ROOT / "tests/fixtures/write-an-opening-that-hooks.html"))


class T(unittest.TestCase):
    def test_clean_sample_scores_high(self):
        r = evaluate.evaluate(SP, ART)
        self.assertGreater(r["grounding_mean"], 0.9)
        self.assertEqual(r["sentences_below_0.6"], 0)

    def test_drifted_sentence_is_flagged(self):
        bad = copy.deepcopy(SP)
        bad["scenes"][1]["voiceover"] += " Studios pay writers bonuses whenever a cliffhanger trends overnight on social platforms."
        r = evaluate.evaluate(bad, ART)
        self.assertGreaterEqual(r["sentences_below_0.6"], 1)
        self.assertTrue(any("bonuses" in x["sentence"] for x in r["low_grounding"]))

    def test_caption_tokens_keep_case_and_align(self):
        t = "Sophia has a dream, doesn't she? Yes."
        self.assertEqual(len(raw_tokens(t)), len(words_of(t)))
        self.assertEqual(raw_tokens(t)[0], "Sophia")


class ArtT(unittest.TestCase):
    def test_every_hooks_shot_has_a_drawing(self):
        from sherpa2video import art
        sb = json.load(open(ROOT / "samples/write-an-opening-that-hooks/storyboard.json"))
        self.assertEqual([f["shot"] for f in sb["frames"] if f["shot"] not in art.DRAW], [])
