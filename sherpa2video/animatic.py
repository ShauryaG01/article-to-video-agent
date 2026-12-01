"""Stretch: render a silent animatic (timed text cards + subtitles) from storyboard.json with Pillow + ffmpeg.
It is a timing preview, not a finished video: no voice, no music, no illustration.
    python -m sherpa2video.animatic outputs/<slug>/storyboard.json outputs/<slug>/animatic.mp4
"""
import json, subprocess, sys, tempfile, os, textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 960, 540
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def card(f, total_frames, idx):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):  # vertical purple gradient
        d.line([(0, y), (W, y)], fill=(43 + y // 30, 35 + y // 40, 80 + y // 12))
    d.text((24, 18), f"Scene {f['scene']} / shot {f['shot']}   {f['start_sec']:.0f}s-{f['end_sec']:.0f}s", font=font(FONT_R, 18), fill=(245, 185, 74))
    big = font(FONT, 44)
    lines = textwrap.wrap(f.get("on_screen_text") or f["framing"], 30)[:4]
    y = H // 2 - 30 * len(lines)
    for ln in lines:
        w = d.textlength(ln, font=big)
        d.text(((W - w) / 2, y), ln, font=big, fill="white")
        y += 60
    small = font(FONT_R, 20)
    sub = textwrap.wrap("\u201c" + f["voiceover_excerpt"] + "\u201d", 78)[:3]
    y = H - 28 - 26 * len(sub)
    for ln in sub:
        w = d.textlength(ln, font=small)
        d.text(((W - w) / 2, y), ln, font=small, fill=(220, 215, 240))
        y += 26
    d.rectangle([0, H - 6, W * (f["end_sec"] / total_frames), H], fill=(245, 185, 74))  # progress bar
    return img


def main(sb_path, out):
    sb = json.load(open(sb_path))
    frames = sb["frames"]
    total = frames[-1]["end_sec"]
    tmp = tempfile.mkdtemp()
    lst = []
    for i, f in enumerate(frames):
        p = f"{tmp}/{i:03d}.png"
        card(f, total, i).save(p)
        lst.append(f"file '{p}'\nduration {f['end_sec'] - f['start_sec']}")
    lst.append(f"file '{tmp}/{len(frames)-1:03d}.png'")
    open(f"{tmp}/list.txt", "w").write("\n".join(lst))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
                    "-t", str(total), "-vf", "fps=24,format=yuv420p", "-c:v", "libx264", out], check=True)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
