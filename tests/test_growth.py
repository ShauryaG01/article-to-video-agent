import copy, json, pathlib, unittest
from sherpa2video import extract, growth

ROOT = pathlib.Path(__file__).resolve().parent.parent
SLUGS = ["write-an-opening-that-hooks", "how-to-apply-for-a-gold-contract", "how-listeners-find-your-story", "villains-and-rivals-listeners-love-to-hate", "sherpa-in-five-minutes"]


def load(s):
    return extract.load(str(ROOT / f"tests/fixtures/{s}.html")), json.load(open(ROOT / f"samples/{s}/growth_brief.json")), json.load(open(ROOT / f"samples/{s}/screenplay.json"))


class T(unittest.TestCase):
    def test_all_sample_briefs_pass_and_the_ending_says_the_cta(self):
        for s in SLUGS:
            art, gb, sp = load(s)
            self.assertEqual(growth.check_growth(gb, art)[0], [], s)
            self.assertGreaterEqual(growth.cta_in_screenplay(gb, sp), 0.5, s)

    def test_invented_hook_line_is_rejected(self):
        art, gb, _ = load(SLUGS[0]); gb = copy.deepcopy(gb)
        gb["hook_variants"][1]["line"] = "Most writers lose half their listeners in the first ten seconds."
        self.assertTrue(any("verbatim" in e for e in growth.check_growth(gb, art)[0]))

    def test_plan_with_no_stated_unknowns_is_rejected(self):
        art, gb, _ = load(SLUGS[0]); gb = copy.deepcopy(gb); gb["assumptions"] = []
        self.assertTrue(any("assumptions" in e for e in growth.check_growth(gb, art)[0]))

    def test_one_hook_type_is_rejected(self):
        art, gb, _ = load(SLUGS[0]); gb = copy.deepcopy(gb)
        for h in gb["hook_variants"]: h["type"] = "story"
        self.assertTrue(any("3 hook variants" in e for e in growth.check_growth(gb, art)[0]))
