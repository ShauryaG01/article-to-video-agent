"""Render a narrated kinetic-typography video from screenplay + storyboard + per-scene narration WAVs.

    python -m sherpa2video.render_video samples/<slug>/screenplay.json outputs/<slug>/storyboard.json narration/<slug>/ out.mp4

What it is: each storyboard shot becomes a title card (the on-screen text) with the narrated words captioned underneath,
highlighted word by word. Shot timing comes from where the shot's voiceover excerpt starts inside the scene's real audio.
What it is not: no illustrations, no music, no SFX. The screenplay's visual/BGM/SFX notes are the brief for a motion designer.
Word highlight timing is a linear estimate across the shot, not forced alignment.
"""
import json, math, os, re, subprocess, sys, tempfile, textwrap
from PIL import Image, ImageDraw, ImageFont
from . import art, art_dsl

W, H, FPS = 1280, 720, 15
LEAD, TAIL = 0.5, 0.9
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
PALETTES = [((43, 35, 80), (74, 43, 99)), ((20, 50, 80), (30, 90, 110)), ((70, 30, 60), (110, 40, 70)), ((30, 60, 55), (40, 100, 80))]
AMBER = (245, 185, 74)
HEAD = {'1a', '1b', '2a', '3c', '6a', '8a', '9a'}
_f = {}


def font(p, s):
    if (p, s) not in _f:
        _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]


def audio_path(adir, n):
    import glob
    c = [os.path.join(adir, f"scene{n:02d}.wav")] + sorted(glob.glob(os.path.join(adir, f"*-{n:02d}.wav")))
    return next(x for x in c if os.path.exists(x))


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())


def _norm(tok):
    return re.sub(r"[^\w]+", "", tok.lower().replace("\u2019", "'").replace("'", ""))


def raw_tokens(t):
    return [x for x in t.split() if _norm(x)]


def words_of(t):
    return [_norm(x) for x in raw_tokens(t)]


def bg(pal):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    a, b = pal
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    return img


def ease(x):
    x = max(0, min(1, x))
    return 1 - (1 - x) ** 3


USE_ALIGN = False


def _wt(adir, n, nwords):
    f = audio_path(adir, n) + ".words.json"
    if USE_ALIGN and os.path.exists(f):
        w = json.load(open(f))
        return w if len(w) == nwords else None
    return None


def build_timeline(sp, sb, adir):
    t = 0.0
    scenes, shots = [], []
    for s in sp["scenes"]:
        a = dur(audio_path(adir, s["n"]))
        sc = {"n": s["n"], "title": s["title"], "start": t, "audio_start": t + LEAD, "audio": a, "end": t + LEAD + a + TAIL}
        scenes.append(sc)
        vw = words_of(s["voiceover"]); rw = raw_tokens(s["voiceover"])
        wt = _wt(adir, s["n"], len(vw))
        at = (lambda k: wt[k][0] if k < len(wt) else a) if wt else (lambda k: a * k / len(vw))
        fr = [f for f in sb["frames"] if f["scene"] == s["n"]]
        starts = []
        for f in fr:
            ew = words_of(f["voiceover_excerpt"])
            idx = next((i for i in range(len(vw)) if vw[i:i + len(ew)] == ew), None) if ew else None
            starts.append(idx)
        if starts and starts[0] is None:
            starts[0] = 0
        for i in range(len(starts)):  # unmatched excerpt: spread evenly
            if starts[i] is None:
                starts[i] = int(len(vw) * i / len(starts))
        for i, f in enumerate(fr):
            w0 = starts[i]
            w1 = starts[i + 1] if i + 1 < len(fr) else len(vw)
            t0 = sc["start"] if i == 0 else sc["audio_start"] + at(w0)
            t1 = sc["end"] if i + 1 == len(fr) else sc["audio_start"] + at(w1)
            shots.append({**f, "t0": t0, "t1": t1, "words": rw[w0:w1] if w1 > w0 else rw[w0:], "scene_rec": sc,
                          "audio_t0": sc["audio_start"] + at(w0), "audio_t1": sc["audio_start"] + at(w1),
                          "wt": [[sc["audio_start"] + x, sc["audio_start"] + y] for x, y in wt[w0:w1]] if wt else None})
        t = sc["end"]
    return scenes, shots, t


def frame(shot, t, total, bgs, scene_idx):
    key = art.palette(shot["shot"], scene_idx)
    if key not in bgs:
        bgs[key] = bg(key)
    img = bgs[key].copy()
    d = ImageDraw.Draw(img, "RGBA")
    local = t - shot["t0"]
    k = ease(local / 0.45)
    img = art.draw_shot(img, shot["shot"], min(1.0, local / max(0.5, (shot["t1"] - shot["t0"]) * 0.8)))
    d = ImageDraw.Draw(img, "RGBA")
    if shot["shot"] in HEAD and shot.get("on_screen_text"):
        for i, ln in enumerate(textwrap.wrap(shot["on_screen_text"], 50)[:2]):
            w = d.textlength(ln, font=font(B, 32)); d.text(((W - w) / 2, 66 + i * 40), ln, font=font(B, 32), fill=(255, 255, 255, int(255 * k)))
    d.text((40, 28), f"{shot['scene_rec']['n']:02d}  {shot['scene_rec']['title']}", font=font(R, 22), fill=AMBER + (230,))
    tag = shot["framing"]
    d.text((W - 40 - d.textlength(tag, font=font(R, 20)), 30), tag, font=font(R, 20), fill=(210, 200, 240, 170))
    # word-by-word caption
    ws = shot["words"]
    if ws and shot["audio_t1"] > shot["audio_t0"]:
        p = (t - shot["audio_t0"]) / (shot["audio_t1"] - shot["audio_t0"])
        cur = min(len(ws) - 1, int(max(0, p) * len(ws))) if p >= 0 else -1
        f = font(R, 30)
        rows, row, wid = [], [], 0
        for i, w in enumerate(ws):
            ww = d.textlength(w + " ", font=f)
            if wid + ww > 1100 and row:
                rows.append(row); row, wid = [], 0
            row.append((i, w, ww)); wid += ww
        rows.append(row)
        rows = rows[-3:] if cur < 0 else [r for r in rows if r][max(0, next((j for j, r in enumerate(rows) if any(i == cur for i, _, _ in r)), 0) - 1):][:2]
        y = H - 40 - 44 * len(rows)
        for r in rows:
            x = (W - sum(w for _, _, w in r)) / 2
            for i, w, ww in r:
                d.text((x, y), w, font=f, fill=AMBER + (255,) if i == cur else (230, 226, 245, 235) if i < cur else (170, 165, 195, 200))
                x += ww
            y += 44
    d.rectangle([0, H - 7, int(W * t / total), H], fill=AMBER + (255,))
    return img


def main(sp_path, sb_path, adir, out):
    sp, sb = json.load(open(sp_path)), json.load(open(sb_path))
    scenes, shots, total = build_timeline(sp, sb, adir)
    ap = os.path.join(os.path.dirname(sp_path), 'art.json')
    if os.path.exists(ap):
        art_dsl.register(ap)
    bgs = {}
    tmp = tempfile.mkdtemp()
    n = int(total * FPS)
    si = 0
    for i in range(n):
        t = i / FPS
        while si + 1 < len(shots) and t >= shots[si]["t1"]:
            si += 1
        frame(shots[si], t, total, bgs, shots[si]["scene_rec"]["n"]).save(f"{tmp}/f{i:05d}.jpg", quality=88)
    # audio: silence-padded scenes concatenated
    parts = []
    for sc in scenes:
        parts += ["-f", "lavfi", "-t", str(LEAD), "-i", "anullsrc=r=24000:cl=mono", "-i", audio_path(adir, sc["n"]),
                  "-f", "lavfi", "-t", str(TAIL), "-i", "anullsrc=r=24000:cl=mono"]
    fc = "".join(f"[{i}:a]" for i in range(len(scenes) * 3)) + f"concat=n={len(scenes) * 3}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *parts, "-filter_complex", fc, "-map", "[a]", f"{tmp}/narr.wav"], check=True)
    from . import sound
    sound.mix(f"{tmp}/narr.wav", [x["t0"] for x in shots[1:]], [sc["start"] for sc in scenes[1:]], f"{tmp}/mix.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%05d.jpg", "-i", f"{tmp}/mix.wav",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-c:a", "aac", "-b:a", "96k", "-shortest", out], check=True)
    json.dump({"total_sec": round(total, 1), "scenes": [{k: round(v, 2) if isinstance(v, float) else v for k, v in s.items()} for s in scenes]},
              open(os.path.splitext(out)[0] + "_timing.json", "w"), indent=1)
    print(out, round(total, 1))


if __name__ == "__main__":
    main(*sys.argv[1:5])
