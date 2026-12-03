"""Tests of integrated generation with stubbed providers; no network or API keys."""
import copy,json,pathlib,tempfile,unittest
from unittest import mock
from sherpa2video import creative,extract,llm,pipeline

ROOT=pathlib.Path(__file__).resolve().parent.parent
SLUG="write-an-opening-that-hooks"
FIXTURE=str(ROOT/"tests/fixtures"/(SLUG+".html"))
def load(name):
    return json.loads((ROOT/"samples"/SLUG/name).read_text())
GOOD=load("screenplay.json")
SB=load("storyboard.json")
GB=load("growth_brief.json")
ART=extract.load(FIXTURE)

def good_plan():
    return {
        "learning_objective":"Recognize the unresolved question in an opening",
        "assessment":{"question":"How should you test your opening?","answer":"Read the first 130 words aloud and time it.","transfer":"Try it on your first episode.","refs":["IS1"]},
        "treatments":[dict(format=f,hook_strategy="Use the sourced hook",teaching_moment=f,visual_proof="Show the opening",dependencies="Article",risks="Compression",reference_ids=["ted_ed_scripts"],why="Useful teaching format") for f in ("audio_demonstration","character_case","system_simulation")],
        "selected_index":0,"rationale":"Let writers experience the opening before analysis",
        "rejected":[{"index":1,"why":"Less direct"},{"index":2,"why":"Not a system"}],
        "controls":{"visual_style":"V1 flat illustrations","palette":"navy and gold","caption_style":"calm sentence case","voice":"Charon","audio_policy":"narration_only","transition":"straight_cut","shot_range_sec":[4,8],"beat_range_sec":[2,5],"hold_exceptions":"Quote needs time","pacing_rationale":"Show each change as it is explained"},
        "unknowns":["No retention data"]
    }

def good_report(expected):
    return {"checks":{k:"pass" for k in creative.CHECKS},"items":[{"id":i,"issues":[]} for i in expected],"summary":"Stub pass; not a real model evaluation"}

class CreativeIntegrationTests(unittest.TestCase):
    def test_plan_preserves_voice_and_references(self):
        p=good_plan()
        self.assertEqual(creative.plan_errors(p,ART),[])
        p["controls"]["voice"]="espeak"
        self.assertTrue(creative.plan_errors(p,ART))
        p=good_plan(); p["treatments"][0]["reference_ids"]=["made_up"]
        self.assertTrue(creative.plan_errors(p,ART))

    def test_reviewer_rejects_incomplete_report(self):
        self.assertTrue(creative.review_errors(good_report(["1"]),["1","2"],ART))
        r=good_report(["1"]);r["items"].append(r["items"][0])
        self.assertTrue(creative.review_errors(r,["1"],ART))

    def test_blocking_review(self):
        r=good_report(["1"])
        r["items"][0]["issues"]=[dict(severity="block",claim="Changed condition",reason="Negation reversed",fix="Restore negation",refs=["IS1"])]
        self.assertTrue(any("Negation reversed" in e for e in creative.review_errors(r,["1"],ART)))

    def exercise(self, fail_stage=None, repair=False, invalid_number=False, unavailable=False):
        calls=[]
        counts={"screenplay":0,"storyboard":0}
        def fake(provider,model,system,user,replay_path=None):
            if "SEMANTIC REVIEWER:" in system:
                ctx=json.loads(user.split("\nREVIEW INPUT:\n",1)[1]);stage=ctx["stage"]
                calls.append(("review",stage,provider,model));counts[stage]+=1
                if unavailable: raise RuntimeError("simulated reviewer failure")
                r=good_report(ctx["expected_ids"])
                if stage==fail_stage and (not repair or counts[stage]==1):
                    r["items"][0]["issues"]=[dict(severity="block",claim="Wrong condition",reason="Negation reversed",fix="Restore original condition",refs=["IS1"])]
                return r
            if "CREATIVE DIRECTOR:" in system:
                calls.append(("plan",))
                return good_plan()
            if "growth strategist" in system:
                calls.append(("growth",))
                return copy.deepcopy(GB)
            if "SCREENPLAY JSON:" in user:
                calls.append(("storyboard",))
                return copy.deepcopy(SB)
            calls.append(("screenplay",))
            self.assertIn("CREATIVE DIRECTION",user)
            sp=copy.deepcopy(GOOD)
            if invalid_number:sp["scenes"][0]["voiceover"]+=" 987654321 listeners."
            return sp
        with tempfile.TemporaryDirectory() as d,mock.patch.object(llm,"complete",fake):
            art,sp,sb,errors,warns,stats=pipeline.run(FIXTURE,d,"anthropic","stub-writer",creative_mode=True,review_provider="gemini",review_model="stub-reviewer")
            folder=pathlib.Path(d)/SLUG
            manifest=json.loads((folder/"creative_review.json").read_text())
            self.assertFalse(manifest["human_approval"])
            self.assertEqual(manifest["reviewer"],{"provider":"gemini","model":"stub-reviewer"})
            self.assertTrue((folder/"learning_assessment.json").exists())
            return errors,sb,manifest,calls

    def test_combined_success(self):
        errors,sb,m,c=self.exercise()
        self.assertEqual(errors,[])
        self.assertEqual(m["status"],"pending_human_review")
        self.assertEqual(sb,SB)
        self.assertEqual([x[0] for x in c],["growth","plan","screenplay","review","storyboard","review"])

    def test_semantic_repair(self):
        errors,sb,m,c=self.exercise(fail_stage="screenplay",repair=True)
        self.assertEqual(errors,[])
        self.assertEqual(len(m["screenplay_reviews"]),2)

    def test_screenplay_failure_blocks_storyboard(self):
        errors,sb,m,c=self.exercise(fail_stage="screenplay")
        self.assertTrue(errors);self.assertIsNone(sb);self.assertEqual(m["status"],"blocked")
        self.assertNotIn(("storyboard",),c)

    def test_storyboard_failure_blocks_package(self):
        errors,sb,m,c=self.exercise(fail_stage="storyboard")
        self.assertTrue(errors);self.assertIsNone(sb);self.assertEqual(m["status"],"blocked")
        self.assertEqual(len(m["storyboard_reviews"]),2)

    def test_original_factual_checks_run_before_semantic(self):
        errors,sb,m,c=self.exercise(invalid_number=True)
        self.assertTrue(any("987654321" in e for e in errors))
        self.assertEqual(m["screenplay_reviews"],[])
        self.assertIsNone(sb)

    def test_reviewer_unavailable_fails_closed(self):
        errors,sb,m,c=self.exercise(unavailable=True)
        self.assertTrue(any("unavailable" in e for e in errors))
        self.assertEqual(m["status"],"blocked");self.assertIsNone(sb)

    def test_unseen_fixture_extraction(self):
        a=extract.load(str(ROOT/"tests/fixtures/outline-your-first-10-episodes.html"))
        self.assertIn("first 10 episodes",a.title.lower())
        self.assertGreater(len(a.block_ids()),10)
