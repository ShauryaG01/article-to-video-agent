"""Export a screenplay + storyboard + narration as a HyperFrames project (HTML + GSAP), and render it in chunks.

    python -m sherpa2video.hf_export samples/<slug> narration/<deck> build/hf/<slug> [--no-audio]
    python -m sherpa2video.hf_export --render build/hf/<slug> out.mp4 [--fps 24] [--chunk 20]

Each storyboard shot becomes a timed HTML scene. Per shot the exporter picks one visual source:
  article_screenshot  a real image from the article page, shown in a phone/browser frame (samples/<slug>/assets.json)
  stock               an openly licensed photo with attribution (also assets.json)
  code_drawn          the repo's own flat illustration (art.py / art_dsl.py), rendered to a still
Every shot gets a provenance record in <project>/provenance.json (source, licence, URL, why chosen).
Captions are word-highlighted from the same timeline render_video.py uses (linear estimate, not forced alignment).
"""
import json, os, shutil, subprocess, sys, html
from PIL import Image
from . import art, art_dsl, render_video as rv

AMBER = "#f5b942"
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden}
body{background:#0e1630;font-family:"Helvetica Neue",Arial,sans-serif}
#root{position:relative;width:1920px;height:1080px}
.clip{position:absolute;inset:0;overflow:hidden}
.bg{position:absolute;inset:0}
.still{position:absolute;left:0;top:0;width:1920px;height:1080px}
.label{position:absolute;top:36px;left:60px;color:%(amber)s;font-size:28px;opacity:.9}
.tag{position:absolute;top:36px;right:60px;color:#d2c8f0;font-size:24px;opacity:.7}
.head{position:absolute;left:120px;right:%(headr)s;top:%(headt)s;color:#fff;font-weight:800;font-size:76px;line-height:1.15}
.sub{margin-top:28px;font-size:34px;font-weight:400;color:#cfc9ea}
.frame{position:absolute;background:#0b0f1f;border-radius:44px;padding:16px;box-shadow:0 30px 90px rgba(0,0,0,.55);border:3px solid #3a4572}
.frame img{display:block;width:100%%;height:100%%;object-fit:cover;object-position:top;border-radius:30px;background:#fff}
.browser{border-radius:18px;padding:0;overflow:hidden}
.browser .bar{height:38px;background:#222a47;display:flex;align-items:center;gap:8px;padding-left:16px}
.browser .bar i{width:12px;height:12px;border-radius:50%%;background:#6b7499;display:block}
.browser img{border-radius:0;height:calc(100%% - 38px)}
.photo{padding:0;border-radius:26px;border:none;overflow:hidden}
.cred{position:absolute;left:60px;bottom:150px;color:#aab3d6;font-size:20px;opacity:.75}
.cap{position:absolute;left:0;right:0;bottom:62px;text-align:center;font-size:42px;color:#a9a5c6;padding:0 150px;line-height:1.3;opacity:0}
.cap span{display:inline-block;margin:0 .14em}
.prog{position:absolute;left:0;bottom:0;height:10px;background:%(amber)s;width:0}
""" % {"amber": AMBER, "headr": "980px", "headt": "300px"}


def esc(s):
    return html.escape(s, quote=True)


def render_still(shot, scene_n, path):
    img = art.bg(art.palette(shot["shot"], scene_n)).convert("RGB")
    img = art.draw_shot(img, shot["shot"], 1.0)
    img.resize((1920, 1080), Image.LANCZOS).save(path)


def mix_audio(scenes, shots, adir, out_wav):
    tmp = os.path.dirname(out_wav)
    parts = []
    for sc in scenes:
        parts += ["-f", "lavfi", "-t", str(rv.LEAD), "-i", "anullsrc=r=24000:cl=mono", "-i", rv.audio_path(adir, sc["n"]),
                  "-f", "lavfi", "-t", str(rv.TAIL), "-i", "anullsrc=r=24000:cl=mono"]
    n = len(scenes) * 3
    fc = "".join(f"[{i}:a]" for i in range(n)) + f"concat=n={n}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *parts, "-filter_complex", fc, "-map", "[a]", f"{tmp}/narr.wav"], check=True)
    from . import sound
    sound.mix(f"{tmp}/narr.wav", [x["t0"] for x in shots[1:]], [sc["start"] for sc in scenes[1:]], f"{tmp}/mix_raw.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/mix_raw.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "24000", out_wav], check=True)


def caption_js(shot, idx):
    ws = shot["words"]
    if not ws or shot["audio_t1"] <= shot["audio_t0"]:
        return "", ""
    a0, a1 = shot["audio_t0"], shot["audio_t1"]
    per = (a1 - a0) / len(ws)
    groups = [ws[i:i + 9] for i in range(0, len(ws), 9)]
    divs, js, k = [], [], 0
    for gi, g in enumerate(groups):
        gid = f"c{idx}_{gi}"
        spans = "".join(f'<span id="{gid}_{j}">{esc(w)}</span>' for j, w in enumerate(g))
        divs.append(f'<div class="cap" id="{gid}">{spans}</div>')
        gs, ge = a0 + per * k, a0 + per * (k + len(g))
        js.append(f'tl.set("#{gid}",{{opacity:1}},{gs:.3f});tl.set("#{gid}",{{opacity:0}},{ge:.3f});')
        for j in range(len(g)):
            ws_, we = a0 + per * (k + j), a0 + per * (k + j + 1)
            js.append(f'tl.set("#{gid}_{j}",{{color:"{AMBER}"}},{ws_:.3f});tl.set("#{gid}_{j}",{{color:"#e6e2f5"}},{we:.3f});')
        k += len(g)
    return "\n".join(divs), "\n".join(js)


def build(sample_dir, adir, out_dir, audio=True):
    sp = json.load(open(f"{sample_dir}/screenplay.json"))
    sb = json.load(open(f"{sample_dir}/storyboard.json"))
    ap = f"{sample_dir}/art.json"
    if os.path.exists(ap):
        art_dsl.register(ap)
    assets = json.load(open(f"{sample_dir}/assets.json")) if os.path.exists(f"{sample_dir}/assets.json") else {}
    scenes, shots, total = rv.build_timeline(sp, sb, adir)
    os.makedirs(f"{out_dir}/assets", exist_ok=True)
    prov, clips, js = [], [], []
    for i, sh in enumerate(shots):
        t0, t1 = sh["t0"], sh["t1"]
        d = t1 - t0
        a = assets.get(sh["shot"])
        label = f'<div class="label">{sh["scene_rec"]["n"]:02d} &nbsp;{esc(sh["scene_rec"]["title"])}</div><div class="tag">{esc(sh["framing"])}</div>'
        cid = f"s{i}"
        if a:
            fn = os.path.basename(a["file"])
            shutil.copy(os.path.join(sample_dir, a["file"]), f"{out_dir}/assets/{fn}")
            im = Image.open(os.path.join(sample_dir, a["file"]))
            portrait = im.height > im.width
            if portrait:
                fh = 820; fw = int(fh * im.width / im.height) + 32
                pos = f"left:{1920 - fw - 150}px;top:120px;width:{fw}px;height:{fh + 32}px"
                cls = "frame photo" if a["kind"] == "stock" else "frame"
                frame = f'<div class="{cls}" id="{cid}_f" style="{pos}"><img src="assets/{fn}" style="border-radius:0"></div>'
            else:
                fw = 980; fh = int(fw * im.height / im.width) + 38
                pos = f"left:{1920 - fw - 110}px;top:{max(150, (900 - fh) // 2)}px;width:{fw}px;height:{fh}px"
                frame = f'<div class="frame browser" id="{cid}_f" style="{pos}"><div class="bar"><i></i><i></i><i></i></div><img src="assets/{fn}"></div>'
            txt = sh["on_screen_text"].replace("\n", " ")
            body = f'<div class="bg" style="background:linear-gradient(180deg,#0e1630,#1c2850)"></div>{label}<div class="head" id="{cid}_h">{esc(txt)}</div>{frame}<div class="cred">{esc(a["credit"])}</div>'
            js.append(f'tl.fromTo("#{cid}_f",{{x:240,opacity:0}},{{x:0,opacity:1,duration:.7,ease:"power3.out"}},{t0 + .1:.3f});'
                      f'tl.fromTo("#{cid}_h",{{y:30,opacity:0}},{{y:0,opacity:1,duration:.6,ease:"power3.out"}},{t0 + .15:.3f});'
                      f'tl.to("#{cid}_f",{{y:-14,duration:{max(d - .8, .5):.2f},ease:"none"}},{t0 + .8:.3f});')
            prov.append({"shot": sh["shot"], "kind": a["kind"], "file": fn, "source": a["source"], "licence": a["licence"], "why": a["why"]})
        else:
            render_still(sh, sh["scene_rec"]["n"], f"{out_dir}/assets/{sh['shot']}.png")
            body = f'<img class="still" id="{cid}_i" src="assets/{sh["shot"]}.png">{label}'
            js.append(f'tl.fromTo("#{cid}_i",{{opacity:0}},{{opacity:1,duration:.35,ease:"power2.out"}},{t0:.3f});'
                      f'tl.fromTo("#{cid}_i",{{scale:1.0}},{{scale:1.04,duration:{d:.2f},ease:"none"}},{t0:.3f});')
            prov.append({"shot": sh["shot"], "kind": "code_drawn", "file": f"{sh['shot']}.png", "source": "sherpa2video art (this repo)", "licence": "own work, no external assets", "why": "default; no asset fit the shot"})
        capdivs, capjs = caption_js(sh, i)
        js.append(capjs)
        clips.append(f'<div class="clip" id="{cid}" data-start="{t0:.3f}" data-duration="{d:.3f}" data-track-index="0">{body}{capdivs}</div>')
    audio_tag = ""
    if audio:
        mix_audio(scenes, shots, adir, f"{out_dir}/assets/mix.wav")
        pass  # audio is muxed after rendering (faster chunks); the mix is project/mix.wav
    page = f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="1920" data-height="1080">
{chr(10).join(clips)}
<div class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="2"><div class="prog" id="prog"></div></div>
{audio_tag}
</div><script>
const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
tl.to("#prog",{{width:"100%",duration:{total:.3f},ease:"none"}},0);
window.__timelines["main"]=tl;tl.seek(0);
</script></body></html>"""
    open(f"{out_dir}/index.html", "w").write(page)
    json.dump({"total_sec": round(total, 2), "shots": prov}, open(f"{out_dir}/provenance.json", "w"), indent=1)
    json.dump({"name": os.path.basename(out_dir)}, open(f"{out_dir}/meta.json", "w"))
    shutil.copy(f"{out_dir}/assets/mix.wav", f"{out_dir}/mix.wav") if audio else None
    print(out_dir, round(total, 1), "s", len(shots), "shots", sum(1 for p in prov if p["kind"] != "code_drawn"), "real-asset shots")


def render(proj, out, fps=24, chunk=20, quality="draft", only=None):
    """Render in chunks (each fits a short shell call), then concat and mux the mixed audio."""
    total = json.load(open(f"{proj}/provenance.json"))["total_sec"]
    os.makedirs(f"{proj}/chunks", exist_ok=True)
    starts = [round(s, 2) for s in __import__("numpy").arange(0, total, chunk)]
    for i, s in enumerate(starts):
        if only is not None and i != only:
            continue
        e = min(total, s + chunk)
        cp = f"{proj}/chunks/c{i:02d}.mp4"
        if os.path.exists(cp):
            continue
        subprocess.run(["npx", "-y", "hyperframes", "render", proj, "-f", str(fps), "-q", quality, "--start", str(s), "--end", str(e), "-o", cp], check=True)
    if only is None:
        lst = f"{proj}/chunks/list.txt"
        open(lst, "w").write("".join(f"file 'c{i:02d}.mp4'\n" for i in range(len(starts))))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{proj}/mix.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "96k", "-shortest", out], check=True)
        print(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--render":
        render(a[1], a[2], fps=int(a[a.index("--fps") + 1]) if "--fps" in a else 24, chunk=int(a[a.index("--chunk") + 1]) if "--chunk" in a else 20,
               only=int(a[a.index("--only") + 1]) if "--only" in a else None)
    else:
        build(a[0], a[1], a[2], audio="--no-audio" not in a)
