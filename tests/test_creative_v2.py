import copy,json,pathlib,unittest
from sherpa2video.creative_v2 import validate,review_errors
from sherpa2video import extract
ROOT=pathlib.Path(__file__).resolve().parent.parent
SAMPLES=json.loads((ROOT/"v2/samples.json").read_text())
class CreativeV2Tests(unittest.TestCase):
    def test_samples(self):
        for slug,pkg in SAMPLES.items():
            with self.subTest(slug=slug):
                a=extract.load(str(ROOT/"tests/fixtures"/(slug+".html")))
                self.assertEqual(validate(pkg,a),[])
    def test_gap(self):
        p=copy.deepcopy(next(iter(SAMPLES.values())))
        p["scenes"][1]["start_sec"]+=1
        self.assertTrue(validate(p))
    def test_bad_beat(self):
        p=copy.deepcopy(next(iter(SAMPLES.values())))
        p["scenes"][0]["visuals"][1]["at_sec"]=0
        self.assertTrue(validate(p))
    def test_review_missing_scene(self):
        p=next(iter(SAMPLES.values()))
        self.assertTrue(review_errors({"scenes":[]},p))
    def test_review_blocks(self):
        p=next(iter(SAMPLES.values()))
        r={k:"pass" for k in ("accuracy","qualifiers","omissions","visual_claims","learning","narrative","feasibility")}
        r["scenes"]=[{"n":s["n"],"issues":[]} for s in p["scenes"]]
        self.assertEqual(review_errors(r,p),[])
        r["scenes"][0]["issues"]=[{"severity":"block","reason":"negation reversed"}]
        self.assertTrue(review_errors(r,p))
