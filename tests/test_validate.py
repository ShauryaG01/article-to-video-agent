"""Run: python -m unittest discover tests -v
Proves the faithfulness checks actually bite: each test mutates a known-good screenplay and expects a specific error."""
import copy, json, pathlib, unittest
from sherpa2video import extract, validate

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART = extract.load(str(ROOT / "tests/fixtures/write-an-opening-that-hooks.html"))
GOOD = json.load(open(ROOT / "samples/write-an-opening-that-hooks/screenplay.json"))


def errs(sp):
    return validate.validate_screenplay(sp, ART)[0]


class T(unittest.TestCase):
    def test_good_sample_passes(self):
        self.assertEqual(errs(GOOD), [])

    def test_extraction_has_expected_structure(self):
        self.assertEqual(len(ART.in_short), 5)
        self.assertIn("S1.E2", ART.block_ids())
        self.assertTrue(ART.title.startswith("Hook a new listener"))

    def test_invented_number_rejected(self):
        sp = copy.deepcopy(GOOD)
        sp["scenes"][1]["voiceover"] += " Studies show 73 percent of listeners leave."
        self.assertTrue(any("73" in e for e in errs(sp)))

    def test_fake_quote_rejected(self):
        sp = copy.deepcopy(GOOD)
        sp["scenes"][0]["voiceover"] = 'He said "this is a line the article never contains at all".'
        self.assertTrue(any("quoted text not verbatim" in e for e in errs(sp)))

    def test_unknown_ref_rejected(self):
        sp = copy.deepcopy(GOOD)
        sp["scenes"][2]["source_refs"].append("S99.P1")
        self.assertTrue(any("unknown ref S99.P1" in e for e in errs(sp)))

    def test_unflagged_inference_rejected(self):
        sp = copy.deepcopy(GOOD)
        sp["scenes"][2]["claims"].append({"text": "Listeners decide faster on mobile", "refs": ["S2.P2"], "support": "inference"})
        self.assertTrue(any("inference claim not flagged" in e for e in errs(sp)))

    def test_too_long_voiceover_rejected(self):
        sp = copy.deepcopy(GOOD)
        sp["scenes"][0]["voiceover"] = " ".join(["word"] * 80)
        self.assertTrue(any("voiceover needs" in e for e in errs(sp)))

    def test_runtime_window(self):
        sp = copy.deepcopy(GOOD)
        sp["scenes"] = sp["scenes"][:4]
        self.assertTrue(any("outside 180-240s" in e for e in errs(sp)))

    def test_uncovered_in_short_must_be_flagged(self):
        sp = copy.deepcopy(GOOD)
        for s in sp["scenes"]:
            s["source_refs"] = [r for r in s["source_refs"] if r != "IS4"]
            for c in s["claims"]:
                c["refs"] = [r for r in c["refs"] if r != "IS4"]
        self.assertTrue(any("IS4 neither covered nor flagged" in e for e in errs(sp)))

    def test_storyboard_vo_must_match(self):
        sb = json.load(open(ROOT / "samples/write-an-opening-that-hooks/storyboard.json"))
        self.assertEqual(validate.validate_storyboard(sb, GOOD)[0], [])
        sb["frames"][0]["voiceover_excerpt"] = "something the narrator never says"
        self.assertTrue(validate.validate_storyboard(sb, GOOD)[0])


if __name__ == "__main__":
    unittest.main()
