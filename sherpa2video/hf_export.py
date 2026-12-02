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
.cap{position:absolute;left:0;right:0;bottom:62px;text-align:center;font-size:44px;color:#e6e2f5;text-shadow:0 2px 10px rgba(0,0,0,.7);padding:0 150px;line-height:1.3;opacity:0}
.cap span{display:inline-block;margin:0 .14em}
.prog{position:absolute;left:0;bottom:0;height:14px;background:%(amber)s;width:0}
.kcap{position:absolute;left:0;right:0;bottom:70px;text-align:center;font-size:92px;font-weight:900;color:#fff;line-height:1.1;opacity:0;text-transform:uppercase;letter-spacing:1px;-webkit-text-stroke:0;text-shadow:0 4px 0 #000,0 0 18px rgba(0,0,0,.85),3px 3px 0 #000,-3px 3px 0 #000}
.kcap span{display:inline-block;margin:0 .1em;padding:0 .14em;border-radius:18px}
.flash{position:absolute;inset:0;background:#fff;opacity:0}
.hook{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;padding:0 160px;font-size:130px;font-weight:900;line-height:1.08;color:#fff;background:rgba(8,12,30,.72);opacity:0;text-shadow:0 6px 0 #000}
.hook b{color:%(amber)s}
.teaser{position:absolute;right:60px;top:90px;background:%(amber)s;color:#10162e;font-weight:800;font-size:34px;padding:12px 26px;border-radius:40px;opacity:0}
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
    if ENGAGE:  # narration only: no transition sounds, no music bed
        sound.mix(f"{tmp}/narr.wav", [], [], f"{tmp}/mix_raw.wav", music_gain=0.0, sfx_gain=0.0)
    else:
        sound.mix(f"{tmp}/narr.wav", [x["t0"] for x in shots[1:]], [sc["start"] for sc in scenes[1:]], f"{tmp}/mix_raw.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/mix_raw.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "24000", out_wav], check=True)


def caption_js(shot, idx):
    """Calm captions: sentence-case, soft grey, active word turns amber, whole line fades. Uses aligned word times when present."""
    ws = shot["words"]
    if not ws or shot["audio_t1"] <= shot["audio_t0"]:
        return "", ""
    a0, a1 = shot["audio_t0"], shot["audio_t1"]
    if shot.get("wt") and len(shot["wt"]) == len(ws):
        st = [x[0] for x in shot["wt"]]; en = [x[1] for x in shot["wt"]]
    else:
        per = (a1 - a0) / len(ws)
        st = [a0 + per * i for i in range(len(ws))]; en = [a0 + per * (i + 1) for i in range(len(ws))]
    groups = [ws[i:i + 8] for i in range(0, len(ws), 8)]
    divs, js, k = [], [], 0
    for gi, g in enumerate(groups):
        gid = f"c{idx}_{gi}"
        spans = "".join(f'<span id="{gid}_{j}">{esc(w)}</span>' for j, w in enumerate(g))
        divs.append(f'<div class="cap" id="{gid}">{spans}</div>')
        gs = st[k]
        ge = en[k + len(g) - 1] + 0.2
        if k + len(g) < len(ws):
            ge = min(ge, st[k + len(g)] - 0.02)
        js.append(f'tl.fromTo("#{gid}",{{opacity:0}},{{opacity:1,duration:.2,immediateRender:false}},{gs:.3f});tl.set("#{gid}",{{opacity:0}},{ge:.3f});')
        for j in range(len(g)):
            js.append(f'tl.set("#{gid}_{j}",{{color:"{AMBER}"}},{st[k + j]:.3f});tl.set("#{gid}_{j}",{{color:"#e6e2f5"}},{en[k + j]:.3f});')
        k += len(g)
    return "\n".join(divs), "\n".join(js)


def kinetic_js(shot, idx):
    """3-word pop-in captions; word time is weighted by length and punctuation (better than linear, still not forced alignment)."""
    ws = shot["words"]
    if not ws or shot["audio_t1"] <= shot["audio_t0"]:
        return "", ""
    a0, a1 = shot["audio_t0"], shot["audio_t1"]
    if shot.get("wt") and len(shot["wt"]) == len(ws):
        edges = [x[0] for x in shot["wt"]] + [shot["wt"][-1][1]]
    else:
        wt = [len(w.strip(".,?!;:\"'")) + 2 + (5 if w[-1:] in ".?!" else 2 if w[-1:] in ",;:" else 0) for w in ws]
        tot = sum(wt); edges = [a0]
        for x in wt:
            edges.append(edges[-1] + (a1 - a0) * x / tot)
    divs, js = [], []
    for gi, k in enumerate(range(0, len(ws), 3)):
        g = ws[k:k + 3]; gid = f"k{idx}_{gi}"
        divs.append(f'<div class="kcap" id="{gid}">' + "".join(f'<span id="{gid}_{j}">{esc(w)}</span>' for j, w in enumerate(g)) + "</div>")
        gs, ge = edges[k], edges[k + len(g)]
        js.append(f'tl.fromTo("#{gid}",{{opacity:1,scale:.78,y:18}},{{opacity:1,scale:1,y:0,duration:.16,ease:"back.out(2.5)",immediateRender:false}},{gs:.3f});tl.set("#{gid}",{{opacity:0}},{ge:.3f});')
        for j in range(len(g)):
            on = '{color:"#10162e",backgroundColor:"%s",scale:1.12,boxShadow:"none",textShadow:"none"}' % AMBER if STYLE == "B" else '{color:"%s",scale:1.12}' % AMBER
            off = '{color:"#fff",backgroundColor:"rgba(0,0,0,0)",scale:1}'
            js.append(f'tl.set("#{gid}_{j}",{on},{edges[k + j]:.3f});tl.set("#{gid}_{j}",{off},{(edges[k + j + 1] if j + 1 == len(g) else edges[k + j + 1]):.3f});')
    return "\n".join(divs), "\n".join(js)


def beats_js(cid, t0, d, still):
    """Punch-in cuts every ~2.6 s inside a shot: alternating zoom origin plus a short flash."""
    n = max(1, int(d // 2.6)); step = d / n; js = []
    for b in range(n):
        bs = t0 + b * step
        org = ["40% 45%", "60% 50%", "50% 40%"][b % 3]
        js.append(f'tl.fromTo("{still}",{{scale:{1.0 + 0.02 * (b % 2)},transformOrigin:"{org}"}},{{scale:{1.06 + 0.02 * (b % 2)},duration:{step:.2f},ease:"power1.out"}},{bs:.3f});')
    return "\n".join(js)


ENGAGE = False
STYLE = "A"
OUTRO = ""
HOOK = ""


def build(sample_dir, adir, out_dir, audio=True):
    sp = json.load(open(f"{sample_dir}/screenplay.json"))
    sb = json.load(open(f"{sample_dir}/storyboard.json"))
    ap = f"{sample_dir}/art.json"
    if os.path.exists(ap):
        art_dsl.register(ap)
    assets = json.load(open(f"{sample_dir}/assets.json")) if os.path.exists(f"{sample_dir}/assets.json") else {}
    if ENGAGE:
        rv.LEAD, rv.TAIL = 0.2, 0.3
        rv.USE_ALIGN = True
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
            js.append(f'tl.fromTo("#{cid}_f",{{x:{60 if ENGAGE else 240},opacity:{1 if ENGAGE else 0}}},{{x:0,opacity:1,duration:{.3 if ENGAGE else .7},ease:"power3.out"}},{t0 + (0 if ENGAGE else .1):.3f});'
                      f'tl.fromTo("#{cid}_h",{{y:{10 if ENGAGE else 30},opacity:{1 if ENGAGE else 0}}},{{y:0,opacity:1,duration:{.3 if ENGAGE else .6},ease:"power3.out"}},{t0 + (0 if ENGAGE else .15):.3f});'
                      f'tl.to("#{cid}_f",{{y:-14,duration:{max(d - .8, .5):.2f},ease:"none"}},{t0 + .8:.3f});')
            prov.append({"shot": sh["shot"], "kind": a["kind"], "file": fn, "source": a["source"], "licence": a["licence"], "why": a["why"]})
        else:
            render_still(sh, sh["scene_rec"]["n"], f"{out_dir}/assets/{sh['shot']}.png")
            body = f'<img class="still" id="{cid}_i" src="assets/{sh["shot"]}.png">{label}'
            if not ENGAGE:
                js.append(f'tl.fromTo("#{cid}_i",{{opacity:0}},{{opacity:1,duration:.35,ease:"power2.out"}},{t0:.3f});')
            js.append(beats_js(cid, t0, d, f"#{cid}_i") if ENGAGE else f'tl.fromTo("#{cid}_i",{{scale:1.0}},{{scale:1.04,duration:{d:.2f},ease:"none"}},{t0:.3f});')
            prov.append({"shot": sh["shot"], "kind": "code_drawn", "file": f"{sh['shot']}.png", "source": "sherpa2video art (this repo)", "licence": "own work, no external assets", "why": "default; no asset fit the shot"})
        capdivs, capjs = (kinetic_js if (ENGAGE and STYLE != "C") else caption_js)(sh, i)
        js.append(capjs)
        if ENGAGE:
            pass
            nxt = shots[i + 1]["scene_rec"] if i + 1 < len(shots) else None
            if nxt and nxt["n"] != sh["scene_rec"]["n"] and d > 2:
                capdivs += f'<div class="teaser" id="{cid}_tz">Next: {esc(nxt["title"])}</div>'
                js.append(f'tl.fromTo("#{cid}_tz",{{x:300,opacity:0}},{{x:0,opacity:1,duration:.35,ease:"power3.out"}},{t1 - 1.6:.3f});tl.set("#{cid}_tz",{{opacity:0}},{t1 - .05:.3f});')
            if i == len(shots) - 1 and OUTRO:
                capdivs += f'<div class="hook" id="outro" style="background:#0b1124"><div>{OUTRO}</div></div>'
                js.append(f'tl.fromTo("#outro",{{opacity:0,scale:.9}},{{opacity:1,scale:1,duration:.4,ease:"power3.out",immediateRender:false}},{t1 - 3.4:.3f});')
            if i == 0 and HOOK:
                capdivs += f'<div class="hook" id="hook"><div>{HOOK}</div></div>'
                js.append('tl.fromTo("#hook",{opacity:1,scale:1.25},{opacity:1,scale:1,duration:.35,ease:"power4.out"},0.0);tl.to("#hook",{opacity:0,duration:.3},2.7);')
        clips.append(f'<div class="clip" id="{cid}" data-start="{t0:.3f}" data-duration="{d + (0.05 if ENGAGE else 0):.3f}" data-track-index="0">{body}{capdivs}</div>')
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
    if "--engage" in a:
        ENGAGE = True
        a.remove("--engage")
        if "--style" in a:
            STYLE = a[a.index("--style") + 1]
            del a[a.index("--style"):a.index("--style") + 2]
        if "--outro" in a:
            OUTRO = a[a.index("--outro") + 1]
            del a[a.index("--outro"):a.index("--outro") + 2]
        if "--hook" in a:
            HOOK = a[a.index("--hook") + 1]
            del a[a.index("--hook"):a.index("--hook") + 2]
    if a and a[0] == "--render":
        render(a[1], a[2], fps=int(a[a.index("--fps") + 1]) if "--fps" in a else 24, chunk=int(a[a.index("--chunk") + 1]) if "--chunk" in a else 20,
               only=int(a[a.index("--only") + 1]) if "--only" in a else None)
    else:
        build(a[0], a[1], a[2], audio="--no-audio" not in a)
