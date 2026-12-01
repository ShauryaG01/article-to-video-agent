"""Exercises the live-provider code path (prompting, validation, one repair round) with a stubbed LLM, no network/API key needed."""
import copy, json, pathlib, tempfile, unittest
from unittest import mock
from sherpa2video import llm, pipeline

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOOD = json.load(open(ROOT / "samples/write-an-opening-that-hooks/screenplay.json"))
SB = json.load(open(ROOT / "samples/write-an-opening-that-hooks/storyboard.json"))
FIXTURE = str(ROOT / "tests/fixtures/write-an-opening-that-hooks.html")


class T(unittest.TestCase):
    def test_repair_round_fixes_invented_number(self):
        bad = copy.deepcopy(GOOD)
        bad["scenes"][1]["voiceover"] += " That is 73 percent of listeners."
        calls = []

        def fake(provider, model, system, user, replay_path=None):
            calls.append(user[:40])
            if "growth strategist" in system:
                return json.load(open(ROOT / "samples/write-an-opening-that-hooks/growth_brief.json"))
            if "CHECK FAILURES" in user:
                return GOOD
            if "SCREENPLAY JSON" in user:
                return SB
            return bad

        with tempfile.TemporaryDirectory() as d, mock.patch.object(llm, "complete", fake):
            art, sp, sb, errors, warns, stats = pipeline.run(FIXTURE, d, "anthropic", "stub-model")
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(calls), 4)  # growth brief, draft, repair, storyboard
        self.assertIsNotNone(sb)


if __name__ == "__main__":
    unittest.main()
