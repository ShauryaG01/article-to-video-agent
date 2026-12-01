"""JSON shapes the LLM must return. Plain-Python validation so there are no dependencies."""
SCREENPLAY_SHAPE = """{
  "title": str,                       // video title, may reuse the article title
  "central_idea": str,                // one sentence, paraphrasing the article
  "audience": str,
  "key_points": [{"text": str, "refs": [block ids]}],
  "examples_used": [{"text": str, "refs": [block ids]}],
  "target_runtime_sec": int,          // 180-240
  "scenes": [{
     "n": int, "title": str, "start_sec": int, "duration_sec": int,
     "voiceover": str,                // exactly what the narrator says
     "bgm": str, "sfx": [str],
     "visual": {"description": str, "on_screen_text": str, "layout": str},
     "transition_out": str,
     "source_refs": [block ids],      // article blocks this scene draws on (IS1.. for In-short bullets)
     "claims": [{"text": str, "refs": [block ids], "support": "verbatim|paraphrase|inference"}]
  }],
  "flags": [{"type": "uncertain|omitted|external_context|ambiguous|visual_license", "note": str, "refs": [block ids]}]
}"""

STORYBOARD_SHAPE = """{
  "title": str,
  "frames": [{
     "scene": int, "shot": str,       // e.g. "2a"
     "start_sec": number, "end_sec": number,
     "framing": str,                  // wide / medium / close / screen-capture / text card
     "visual": str,                   // what is drawn on screen, concrete enough to illustrate
     "motion": str,                   // animation / camera move
     "on_screen_text": str,
     "voiceover_excerpt": str,        // the exact VO words under this shot
     "transition_in": str,
     "palette_note": str
  }]
}"""

SCENE_KEYS = {"n", "title", "start_sec", "duration_sec", "voiceover", "bgm", "sfx", "visual",
              "transition_out", "source_refs", "claims"}


def check_screenplay_shape(sp: dict) -> list[str]:
    errs = []
    for k in ("title", "central_idea", "key_points", "scenes", "flags", "target_runtime_sec"):
        if k not in sp:
            errs.append(f"missing top-level key: {k}")
    for i, s in enumerate(sp.get("scenes", []), 1):
        miss = SCENE_KEYS - set(s)
        if miss:
            errs.append(f"scene {i}: missing keys {sorted(miss)}")
        if not isinstance(s.get("visual"), dict) or "description" not in s.get("visual", {}):
            errs.append(f"scene {i}: visual.description missing")
    return errs


def check_storyboard_shape(sb: dict) -> list[str]:
    errs = []
    if not sb.get("frames"):
        return ["storyboard has no frames"]
    for i, f in enumerate(sb["frames"], 1):
        for k in ("scene", "shot", "start_sec", "end_sec", "framing", "visual", "motion", "voiceover_excerpt", "transition_in"):
            if k not in f:
                errs.append(f"frame {i}: missing {k}")
    return errs
