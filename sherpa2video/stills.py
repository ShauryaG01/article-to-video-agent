"""python -m sherpa2video.stills <storyboard.json> <out_dir>: one still per shot plus a contact sheet. Uses art.json beside the storyboard if present."""
import json, math, os, sys
from PIL import Image, ImageDraw
from . import art, art_dsl

sb_path, out = sys.argv[1], sys.argv[2]
ap = os.path.join(os.path.dirname(sb_path), "art.json")
if os.path.exists(ap):
    art_dsl.register(ap)
sb = json.load(open(sb_path)); os.makedirs(out, exist_ok=True); thumbs = []
for fr in sb["frames"]:
    img = art.bg(art.palette(fr["shot"], fr["scene"])); art.draw_shot(img, fr["shot"], 1.0)
    ImageDraw.Draw(img, "RGBA").text((40, 28), f"{fr['shot']}  {fr['framing']}", font=art.F(art.R, 22), fill=art.AMBER + (230,))
    img.save(f"{out}/{fr['shot']}.png"); thumbs.append(img.resize((320, 180)))
cols = 4; rows = math.ceil(len(thumbs) / cols); sheet = Image.new("RGB", (cols * 320, rows * 180))
for i, t in enumerate(thumbs): sheet.paste(t, ((i % cols) * 320, (i // cols) * 180))
sheet.save(f"{out}/contact_sheet.png"); print(len(thumbs), "frames")
