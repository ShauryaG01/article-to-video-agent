"""Turn screenplay / storyboard JSON into reviewable Markdown and a self-contained HTML storyboard."""
from __future__ import annotations
import html, json


def screenplay_md(sp: dict, art, errors, warns, stats) -> str:
    L = [f"# Screenplay: {sp['title']}", "",
         f"- Source: {art.url}", f"- Module: {art.module} ({art.read_time})",
         f"- Runtime: {stats.get('runtime_sec')}s, {stats.get('scenes')} scenes, ~{stats.get('vo_wpm')} wpm voiceover",
         f"- In-short coverage: {stats.get('in_short_covered')}", f"- Central idea: {sp['central_idea']}", ""]
    L.append("## Key points")
    L += [f"- {k['text']}  `{', '.join(k['refs'])}`" for k in sp["key_points"]]
    if sp.get("examples_used"):
        L += ["", "## Examples from the article used"]
        L += [f"- {k['text']}  `{', '.join(k['refs'])}`" for k in sp["examples_used"]]
    L += ["", "## Scenes", ""]
    for s in sp["scenes"]:
        a, b = s["start_sec"], s["start_sec"] + s["duration_sec"]
        v = s["visual"]
        L += [f"### Scene {s['n']}: {s['title']}  ({a//60}:{a%60:02d} to {b//60}:{b%60:02d})", "",
              f"**VO:** {s['voiceover']}", "",
              f"**VISUAL:** {v['description']}", f"- On-screen text: {v.get('on_screen_text') or '(none)'}", f"- Layout: {v.get('layout','')}",
              f"**BGM:** {s['bgm']}", f"**SFX:** {'; '.join(s['sfx']) or '(none)'}", f"**TRANSITION OUT:** {s['transition_out']}",
              f"**Sources:** `{', '.join(s['source_refs'])}`", ""]
        for c in s["claims"]:
            L.append(f"- [{c['support']}] {c['text']}  `{', '.join(c.get('refs', []))}`")
        L.append("")
    L += ["## Flags for a human reviewer", ""]
    L += [f"- **{f['type']}**: {f['note']}  `{', '.join(f.get('refs', []))}`" for f in sp["flags"]] or ["- none"]
    L += ["", "## Automatic checks", f"- Errors: {len(errors)}", *[f"  - {e}" for e in errors],
          f"- Warnings: {len(warns)}", *[f"  - {w}" for w in warns], ""]
    return "\n".join(L)


CSS = """body{font-family:Inter,system-ui,sans-serif;background:#12101a;color:#eee;margin:0;padding:24px}
h1{font-size:22px;margin:0 0 4px}.sub{color:#9a96b0;margin-bottom:24px;font-size:14px}
.scene{margin:28px 0 8px;color:#f5b94a;font-weight:600}.row{display:flex;gap:16px;flex-wrap:wrap}
.frame{width:340px;background:#1d1a2b;border:1px solid #34304a;border-radius:10px;overflow:hidden}
.screen{aspect-ratio:16/9;display:flex;align-items:center;justify-content:center;text-align:center;padding:14px;font-weight:700;font-size:18px;line-height:1.2;background:linear-gradient(135deg,#2b2350,#4a2b63);color:#fff}
.screen small{display:block;font-weight:400;font-size:11px;color:#d9c9ff;margin-top:6px}
.meta{padding:10px 12px;font-size:12px;line-height:1.45;color:#cfcbe0}.meta b{color:#f5b94a}
.vo{font-style:italic;color:#fff;margin:6px 0}.tr{color:#7fd4c1}"""


def storyboard_html(sb: dict, sp: dict) -> str:
    scenes = {s["n"]: s for s in sp["scenes"]}
    out = [f"<!doctype html><meta charset=utf-8><title>{html.escape(sb.get('title','Storyboard'))}</title><style>{CSS}</style>",
           f"<h1>Storyboard: {html.escape(sb.get('title', sp['title']))}</h1><div class=sub>{len(sb['frames'])} frames, {sp['target_runtime_sec']}s. Frames are layout mock-ups of the on-screen text; the visual line describes the art.</div>"]
    cur = None
    for f in sb["frames"]:
        if f["scene"] != cur:
            if cur is not None:
                out.append("</div>")
            cur = f["scene"]
            out.append(f"<div class=scene>Scene {cur}: {html.escape(scenes[cur]['title'])}</div><div class=row>")
        t = html.escape(f.get("on_screen_text") or "")
        out.append(f"""<div class=frame><div class=screen><div>{t}<small>{html.escape(f['framing'])}</small></div></div><div class=meta>
<b>{html.escape(f['shot'])}</b> &middot; {f['start_sec']}s to {f['end_sec']}s<br>
<b>Visual:</b> {html.escape(f['visual'])}<br><b>Motion:</b> {html.escape(f['motion'])}<br>
<div class=vo>&ldquo;{html.escape(f['voiceover_excerpt'])}&rdquo;</div>
<span class=tr>in: {html.escape(f['transition_in'])}</span> {('<br><i>'+html.escape(f['palette_note'])+'</i>') if f.get('palette_note') else ''}</div></div>""")
    out.append("</div>")
    return "\n".join(out)


def storyboard_md(sb: dict) -> str:
    L = [f"# Storyboard: {sb.get('title','')}", "", "| Shot | Time | Framing | Visual | Motion | On-screen text | Voiceover | Transition in |", "|---|---|---|---|---|---|---|---|"]
    for f in sb["frames"]:
        c = lambda x: str(x).replace("|", "/").replace("\n", " ")
        L.append(f"| {f['shot']} | {f['start_sec']}-{f['end_sec']}s | {c(f['framing'])} | {c(f['visual'])} | {c(f['motion'])} | {c(f.get('on_screen_text',''))} | {c(f['voiceover_excerpt'])} | {c(f['transition_in'])} |")
    return "\n".join(L) + "\n"


def auto_storyboard(sp: dict) -> dict:
    """Deterministic fallback: one frame per scene, built only from fields the screenplay already has.
    Used when no LLM storyboard is available (offline runs, tests). The LLM storyboard step is richer: 1-3 shots per scene."""
    frames = []
    for s in sp["scenes"]:
        v = s["visual"]
        frames.append(dict(scene=s["n"], shot=f"{s['n']}a", start_sec=s["start_sec"], end_sec=s["start_sec"] + s["duration_sec"],
                           framing=v.get("layout", ""), visual=v["description"], motion="(see scene notes)",
                           on_screen_text=v.get("on_screen_text", ""), voiceover_excerpt=s["voiceover"],
                           transition_in=sp["scenes"][s["n"] - 2]["transition_out"] if s["n"] > 1 else "Fade up from black",
                           palette_note=""))
    return {"title": sp["title"], "frames": frames, "auto": True}
