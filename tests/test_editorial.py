import copy, json, pathlib, tempfile, unittest, io, urllib.error
from unittest import mock
from sherpa2video import editorial, creative, pipeline, llm
from test_creative_integration import ART, FIXTURE, GOOD, GB, good_plan, good_report

def raw_ledger():
    return {"learning_objective":"Improve an opening","misconception":"Backstory first","prerequisites":[],"target_runtime_sec":210,"word_budget":469,"scope_conflict":False,"scope_reason":"One skill fits","items":[{"id":f"M{i+1}","refs":[f"IS{i+1}"],"statement":t,"priority":"must","delivery":"both","rationale":"In-short requirement"} for i,t in enumerate(ART.in_short)]}
def ledger():
    return editorial.canonical_content(raw_ledger(), ART)
def plan():
    p=good_plan()
    for i,t in enumerate(p["treatments"]):
        t.update(scores={k:5-i for k in editorial.WEIGHTS},score_rationale={k:"Article-specific test fixture" for k in editorial.WEIGHTS},hard_gate="pass",gate_reason="Test fixture")
    p["narrative_beats"]=[{"purpose":"Demonstration","content_ids":["IS1"],"visual_device":"Quote annotation"}]
    p["controls"].update({k:"Specific test instruction" for k in ("voice_direction","pause_policy","sound_rationale","visual_continuity","accessibility","cut_trigger")})
    return p
def screenplay():
    sp=copy.deepcopy(GOOD);t=0
    for s in sp["scenes"]:
        n=len(s["voiceover"].split());s["start_sec"]=t;s["duration_sec"]=round(n*60/134);t+=s["duration_sec"]
        s["content_ids"]=[i["id"] for i in ledger()["items"]]
        s["voice_direction"]="Read calmly; pause after the question."
        s["visual"].update(intent="Reveal the idea",objects=["source excerpt"],state_change="Excerpt -> annotated excerpt",reason="Signal the source claim")
    sp["target_runtime_sec"]=t
    return sp
def storyboard(sp):
    frames=[]
    for s in sp["scenes"]:
        frames.append(dict(scene=s["n"],shot=str(s["n"])+"a",start_sec=s["start_sec"],end_sec=s["start_sec"]+s["duration_sec"],framing="medium",visual=s["visual"]["description"],motion="highlight relevant line",on_screen_text=s["visual"]["on_screen_text"],voiceover_excerpt=s["voiceover"],transition_in="cut",palette_note="navy",visual_intent="Show source",objects=["source excerpt"],state_before="unmarked",state_after="marked",cut_reason="next idea",asset_type="quote",asset_evidence="Source excerpt",hold_reason="Fixture hold"))
    return {"title":sp["title"],"frames":frames}
def quality(expected):
    r=good_report(expected)
    r["quality"]={k:{"score":5,"evidence":"Synthetic test scene evidence","improvement":"No material issue in fixture"} for k in editorial.QUALITY}
    r["coverage"]=[{"id":i["id"],"status":"pass","evidence":"Synthetic test coverage"} for i in ledger()["items"]]
    return r

class EditorialTests(unittest.TestCase):
    def test_ledger_rejects_omission_and_unknown_ref(self):
        p=ledger();self.assertEqual(editorial.content_errors(p,ART),[])
        p["items"][0]["delivery"]="omit";self.assertTrue(editorial.content_errors(p,ART))
        p=ledger();p["items"][0]["refs"]=["fake"];self.assertTrue(editorial.content_errors(p,ART))
    def test_canonical_ids_are_grounded(self):
        p=raw_ledger();p['items'][0]['id']=1;p['scope_reason']=''
        c=editorial.canonical_content(p,ART)
        self.assertEqual(editorial.content_errors(c,ART),[])
        self.assertEqual(c['items'][0]['statement'],ART.in_short[0])
        p['scope_conflict']=True
        self.assertTrue(editorial.content_errors(editorial.canonical_content(p,ART),ART))
    def test_treatment_weights_and_hard_gate(self):
        p=plan();self.assertEqual(editorial.treatment_errors(p,ledger()),[])
        p["selected_index"]=1;self.assertTrue(editorial.treatment_errors(p,ledger()))
        p=plan();p["treatments"][0]["hard_gate"]="fail";self.assertTrue(editorial.treatment_errors(p,ledger()))
    def test_reject_short_narration(self):
        sp=screenplay();self.assertEqual(editorial.screenplay_errors(sp,ledger()),[])
        sp["scenes"][0]["voiceover"]="Only two words";self.assertTrue(editorial.screenplay_errors(sp,ledger()))
    def test_reject_dropped_or_duplicate_vo(self):
        sp=screenplay();sb=storyboard(sp)
        self.assertEqual(editorial.storyboard_errors(sb,sp,plan()),[])
        sb["frames"][0]["voiceover_excerpt"]="";self.assertTrue(editorial.storyboard_errors(sb,sp,plan()))
    def test_quality_threshold_and_coverage(self):
        r=quality(["1"]);self.assertEqual(editorial.quality_errors(r,ledger()),[])
        r["quality"]["factual_accuracy"]["score"]=1;self.assertTrue(editorial.quality_errors(r,ledger()))
        r=quality(["1"]);r["coverage"].pop();self.assertTrue(editorial.quality_errors(r,ledger()))
    def test_retry_503_no_switch(self):
        e=urllib.error.HTTPError("https://example.invalid",503,"temporary",{},io.BytesIO(b"overload"))
        response=mock.MagicMock();response.__enter__.return_value.read.return_value=b'{"ok": true}'
        with mock.patch.object(llm.urllib.request,"urlopen",side_effect=[e,response]) as call,mock.patch.object(llm.time,"sleep"):
            self.assertEqual(llm._post("https://example.invalid",{},{}),{"ok":True})
            self.assertEqual(call.call_count,2)
    def test_hard_free_tier_quota_not_retried(self):
        e=urllib.error.HTTPError("https://example.invalid",429,"quota",{},io.BytesIO(b"Quota exceeded: generate_content_free_tier_requests"))
        with mock.patch.object(llm.urllib.request,"urlopen",side_effect=e) as call,mock.patch.object(llm.time,"sleep") as sleep:
            with self.assertRaises(RuntimeError):llm._post("https://example.invalid",{}, {})
            self.assertEqual(call.call_count,1)
            sleep.assert_not_called()
    def test_openrouter_paid_and_random_routing_refused(self):
        for model in ("openrouter/free","openai/gpt-4","nvidia/nemotron-3.5-lightning"):
            with self.assertRaises(ValueError):llm.complete("openrouter",model,"sys","user")
        with mock.patch.dict("os.environ",{"OPENROUTER_API_KEY":"test"}),mock.patch.object(llm,"_post",return_value={"choices":[{"message":{"content":"{\"ok\":true}"}}]}) as post:
            self.assertEqual(llm.complete("openrouter","nvidia/nemotron-3.5-lightning:free","sys","user"),{"ok":True})
            self.assertEqual(post.call_args.args[2]["model"],"nvidia/nemotron-3.5-lightning:free")
            self.assertNotIn("models",post.call_args.args[2])
    def test_gemini_schema_is_sent(self):
        from sherpa2video import contracts
        system=contracts.attach("CONTENT EDITOR:",contracts.content(ART))
        with mock.patch.dict("os.environ",{"GEMINI_API_KEY":"test"}),mock.patch.object(llm,"_post",return_value={"candidates":[{"content":{"parts":[{"text":"{\"ok\":true}"}]}}]}) as post:
            self.assertEqual(llm.complete("gemini","gemini-3-flash-preview",system,"article"),{"ok":True})
            shape=post.call_args.args[2]["generationConfig"]["responseJsonSchema"]
            self.assertIn("items",shape["required"])
            allowed=shape["properties"]["items"]["items"]["properties"]["refs"]["items"]["enum"]
            self.assertIn("IS1",allowed)
            self.assertNotIn("fake",allowed)
    def test_all_failed_treatments_never_promoted(self):
        p=plan()
        for t in p["treatments"]:t["hard_gate"]="fail"
        p=editorial.canonical_plan(p)
        self.assertIsNone(p["computed_selected_index"])
        self.assertTrue(any("no eligible treatment" in e for e in editorial.treatment_errors(p,ledger())))
    def test_reliability_mechanics(self):
        from sherpa2video import reliability
        p=raw_ledger();p["items"][0]["refs"]=[" [is1] "]
        self.assertEqual(editorial.canonical_content(p,ART)["items"][len(ART.in_short)]["refs"],["IS1"])
        p=plan();p["treatments"][0]["scores"]["fidelity"]="5.0"
        self.assertEqual(editorial.canonical_plan(p)["computed_selected_index"],0)
        sp=reliability.retime(screenplay())
        self.assertEqual(editorial.screenplay_errors(sp,ledger()),[])
        sb=storyboard(sp)
        for s,f in zip(sp["scenes"],sb["frames"]):
            f["word_end"]=len(s["voiceover"].split())
        rebuilt=reliability.board_word_ranges(sb,sp)
        self.assertEqual(editorial.storyboard_errors(rebuilt,sp,plan()),[])
        sb["frames"][0]["word_end"]-=1
        with self.assertRaises(ValueError):reliability.board_word_ranges(sb,sp)
    def test_targeted_content_repair_keeps_other_items(self):
        from sherpa2video import reliability
        raw=raw_ledger()
        raw["items"][0]["refs"]=["UNKNOWN"]
        ids=reliability.content_repair_ids(["C01: invalid source refs"],raw)
        self.assertEqual(ids,["C01"])
        self.assertIsNone(reliability.apply_content_patch(raw,{"patches":[]},ids))
        fixed=copy.deepcopy(raw["items"][0]);fixed["refs"]=["IS1"]
        merged=reliability.apply_content_patch(raw,{"patches":[{"id":"C01","item":fixed}]},ids)
        self.assertEqual(merged["items"][1:],raw["items"][1:])
        self.assertEqual(editorial.content_errors(editorial.canonical_content(merged,ART),ART),[])
        self.assertEqual(raw["items"][0]["refs"],["UNKNOWN"])
    def test_selection_repair_preserves_ranked_candidates(self):
        from sherpa2video import reliability
        p=plan();p["selected_index"]=1
        p=editorial.canonical_plan(p)
        self.assertTrue(reliability.selection_repair_possible(p,["selected treatment not highest eligible weighted score"]))
        self.assertFalse(reliability.selection_repair_possible(p,["treatment 0: scores invalid"]))
        details={k:copy.deepcopy(p[k]) for k in ("learning_objective","assessment","rationale","rejected","controls","narrative_beats","unknowns")}
        merged=reliability.merge_selected_details(p,details)
        self.assertEqual(merged["selected_index"],0)
        self.assertEqual(merged["treatments"],p["treatments"])
        self.assertEqual(editorial.treatment_errors(merged,ledger()),[])
    def test_checkpoint_exact_key(self):
        from sherpa2video import reliability
        with tempfile.TemporaryDirectory() as d:
            c=reliability.Checkpoints(d)
            self.assertIsNone(c.begin("content","gemini","m","p","u"))
            c.accept("content",{"ok":True})
            c=reliability.Checkpoints(d,True)
            self.assertEqual(c.begin("content","gemini","m","p","u"),{"ok":True})
            self.assertIsNone(c.begin("content","gemini","different","p","u"))
    def test_editorial_pipeline(self):
        sp=screenplay();sb=storyboard(sp)
        def fake(provider,model,system,user,replay_path=None):
            if "SEMANTIC REVIEWER:" in system:
                ctx=json.loads(user.split("\nREVIEW INPUT:\n",1)[1])
                self.assertIn("content_ledger",ctx)
                return quality(ctx["expected_ids"])
            if "CONTENT EDITOR:" in system:return raw_ledger()
            if "CREATIVE DIRECTOR:" in system:
                self.assertIn("REFERENCE INTELLIGENCE",user)
                return plan()
            if "growth strategist" in system:return copy.deepcopy(GB)
            if "SCREENPLAY JSON:" in user:
                actual=json.JSONDecoder().raw_decode(user.split("SCREENPLAY JSON:\n",1)[1])[0]
                return storyboard(actual)
            return copy.deepcopy(sp)
        with tempfile.TemporaryDirectory() as d,mock.patch.object(llm,"complete",fake):
            _,_,out,errors,_,_=pipeline.run(FIXTURE,d,"gemini","stub",creative_mode=True,editorial_mode=True)
            self.assertEqual(errors,[]);self.assertIsNotNone(out)
            status=json.loads((pathlib.Path(d)/"write-an-opening-that-hooks"/"package_status.json").read_text())
            self.assertEqual(status["review_independence"],"self_review")
            self.assertEqual(status["status"],"pending_human_review")
            self.assertEqual(status["quality_scores"],{"screenplay":[100],"storyboard":[100]})
            self.assertTrue((pathlib.Path(d)/"write-an-opening-that-hooks"/"editorial_handoff.md").exists())
