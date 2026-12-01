"""Small drawing vocabulary so a shot can be specified as data: a layout ("one" or "two") and one or two primitives.

Specs live in samples/<slug>/art.json as {shot_id: {"layout": "one"|"two", "a": [name, args], "b": [name, args]}}.
`register(path)` adds them to art.DRAW so render_video and `art` pick them up. Same flat style as art.py.
"""
import json, math, textwrap
from PIL import ImageDraw
from . import art
from .art import F, B, R, AMBER, WHITE, RED, ctext, rrect, phone, play, person, bubble, tag, stopwatch, ez, door, flame, ring, cross

ONE = (140, 110, 1140, 600)
TWO = [(40, 110, 620, 600), (660, 110, 1240, 600)]
INK = (40, 30, 70)


def wrap(d, x, y, w, text, size, fill=WHITE, font=B, a=255, lead=1.25):
    n = max(6, int(w / (size * 0.58)))
    for ln in textwrap.wrap(text, n):
        ctext(d, x, y, ln, size, fill, font, a); y += int(size * lead)
    return y


def p_text(d, box, p, lines, size=44, color=None, sub=None):
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    y = cy - 40 * len(lines) - (20 if sub else 0)
    for i, ln in enumerate(lines):
        y = wrap(d, cx, y, box[2] - box[0], ln, size, tuple(color) if color else AMBER if i == 0 else WHITE, B, int(255 * ez(p * 3 - i * .5)))
    if sub: wrap(d, cx, y + 10, box[2] - box[0], sub, 26, (215, 210, 235), R)


def p_quote(d, box, p, text, credit=None, size=32):
    cx = (box[0] + box[2]) / 2
    ctext(d, cx, box[1] + 10, "\u201c", 120, AMBER)
    y = wrap(d, cx, box[1] + 150, box[2] - box[0] - 20, text, size, WHITE, B, int(255 * ez(p * 2.5)))
    if credit:
        rrect(d, (cx - 260, y + 20, cx + 260, y + 66), 10, fill=(0, 0, 0, 150)); ctext(d, cx, y + 30, credit, 19, (230, 225, 245), R)


def p_cards(d, box, p, items, mode="plain", n=None, size=26, w=None):
    n = len(items) if n is None else n
    w = w or min(box[2] - box[0], 560); x = (box[0] + box[2]) / 2 - w / 2; h = 62; gap = 14
    y = (box[1] + box[3]) / 2 - len(items) * (h + gap) / 2
    for i, t in enumerate(items):
        k = ez(p * 4 - i * .7) if i < n else 0
        fill = (255, 255, 255, int(235 * k)) if i < n else (255, 255, 255, 40)
        rrect(d, (x, y, x + w, y + h), 14, fill=fill, outline=RED + (255,) if mode == "strike" and i < n else None)
        tx = x + 20
        if mode == "check" and k > .3:
            d.ellipse((x + 12, y + 11, x + 52, y + 51), fill=(60, 170, 110, 255)); d.line((x + 21, y + 32, x + 29, y + 41, x + 43, y + 21), fill=WHITE + (255,), width=6); tx = x + 66
        if mode == "num":
            d.ellipse((x + 12, y + 11, x + 52, y + 51), fill=AMBER + (255,)); ctext(d, x + 32, y + 15, str(i + 1), 26, (40, 30, 20)); tx = x + 66
        if i < n:
            fs = size if d.textlength(t, font=F(B, size)) < w - (tx - x) - 20 else size - 6
            d.text((tx, y + 31 - fs * .65), t, font=F(B, fs), fill=INK + (int(255 * k),))
            if mode == "strike" and k > .5:
                d.line((x + 12, y + 31, x + 12 + (w - 24) * min(1, (k - .5) * 3), y + 31), fill=RED + (255,), width=6)
        y += h + gap


def p_tags(d, box, p, items, size=28):
    cx = (box[0] + box[2]) / 2; y = (box[1] + box[3]) / 2 - len(items) * 34
    for i, t in enumerate(items):
        tag(d, cx, y + i * 68 + 34, t, a=int(255 * ez(p * 4 - i * .8)), size=size)


def p_phone(d, box, p, text=None, sub=None, with_play=False, h=440):
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; sc = phone(d, cx, cy, h)
    y = sc[1] + 50
    if text: y = wrap(d, cx, y, sc[2] - sc[0] - 10, text, 24, AMBER)
    if sub: wrap(d, cx, y + 14, sc[2] - sc[0] - 10, sub, 18, WHITE, R)
    if with_play: play(d, cx, sc[3] - 80, 40)


def p_timeline(d, box, p, nodes, lit=None):
    lit = len(nodes) if lit is None else lit
    y = (box[1] + box[3]) / 2; x0, x1 = box[0] + 60, box[2] - 60
    d.line((x0, y, x1, y), fill=(255, 255, 255, 100), width=8)
    for i, t in enumerate(nodes):
        x = x0 + (x1 - x0) * (i / max(1, len(nodes) - 1)); on = i < lit
        d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=AMBER + (255,) if on else (255, 255, 255, 60)); ctext(d, x, y - 20, str(i + 1), 34, (40, 30, 20) if on else WHITE)
        wrap(d, x, y + 50, 190, t, 22, WHITE if on else (180, 175, 205))


def p_circles(d, box, p, labels=None, rings=4, dots=True):
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    for i in range(rings, 0, -1):
        r = 40 + i * 52; k = ez(p * 3 - (rings - i) * .5)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=AMBER + (int(255 * k),), width=5, fill=(255, 255, 255, int(18 * k)))
        if labels and i <= len(labels): ctext(d, cx, cy - r + 6, labels[len(labels) - i], 20, WHITE, B, int(255 * k))
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=AMBER + (255,))
    if dots:
        for a in range(0, 360, 40):
            r = 100 + (a // 40 % 3) * 50; d.ellipse((cx + r * math.cos(a), cy + r * math.sin(a) - 9, cx + r * math.cos(a) + 18, cy + r * math.sin(a) + 9), fill=WHITE + (200,))


def p_bars(d, box, p, bars, note=None):
    """bars: [[label, value 0-100, color?]]"""
    x0, y1 = box[0] + 80, box[3] - 70; w = 90; gap = 60
    for i, b in enumerate(bars):
        h = int(3.2 * b[1] * ez(p * 2.5)); x = x0 + i * (w + gap); col = RED if len(b) > 2 and b[2] == "red" else AMBER
        d.rectangle((x, y1 - h, x + w, y1), fill=col + (255,)); ctext(d, x + w / 2, y1 + 8, b[0], 20, WHITE, B)
    d.line((x0 - 20, y1, x0 + len(bars) * (w + gap), y1), fill=WHITE + (150,), width=3)
    if note: wrap(d, (box[0] + box[2]) / 2, box[1] + 10, box[2] - box[0], note, 28, WHITE)


def p_figs(d, box, p, n=5, keep=None, labels=None, s=1.6):
    gap = (box[2] - box[0]) / n
    for i in range(n):
        k = 1.0 if keep is None or i in (keep if isinstance(keep, list) else [keep]) else 1 - ez(p * 2 - i * .1) * .85
        x = box[0] + gap * (i + .5)
        person(d, x, (box[1] + box[3]) / 2 + 80, s, AMBER if keep is not None and i in (keep if isinstance(keep, list) else [keep]) else WHITE, int(255 * max(k, .15)))
        if labels and i < len(labels): wrap(d, x, (box[1] + box[3]) / 2 + 130, gap, labels[i], 20, WHITE, B)


def p_bubble(d, box, p, text, who="lead", size=28):
    cx = (box[0] + box[2]) / 2; bubble(d, cx - 270, box[1] + 10, 540, 150, text, size)
    person(d, cx, box[3] - 30, 2.0, AMBER if who == "villain" else WHITE)


def p_flow(d, box, p, boxes, size=24):
    n = len(boxes); w = (box[2] - box[0] - 40 * (n - 1)) / n; cy = (box[1] + box[3]) / 2
    for i, t in enumerate(boxes):
        x = box[0] + i * (w + 40); k = ez(p * 3 - i * .6)
        rrect(d, (x, cy - 60, x + w, cy + 60), 16, fill=(255, 255, 255, int(235 * k))); wrap(d, x + w / 2, cy - 22, w - 10, t, size, INK, B, int(255 * k))
        if i < n - 1: d.polygon([(x + w + 6, cy - 14), (x + w + 34, cy), (x + w + 6, cy + 14)], fill=AMBER + (255,))


def p_editor(d, box, p, panels=("Sherpa chat", "Your episode", "Storyboard | Notes | Feedback"), hl=None):
    cx = (box[0] + box[2]) / 2; x0, x1 = box[0] + 10, box[2] - 10; w = (x1 - x0 - 40) / 4
    cols = [(x0, x0 + w), (x0 + w + 20, x0 + w * 2.6 + 20), (x0 + w * 2.6 + 40, x1)]
    for i, (a, b) in enumerate(cols):
        on = hl is None or hl == i
        rrect(d, (a, box[1] + 40, b, box[3] - 40), 14, fill=(245, 240, 230, 255) if on else (245, 240, 230, 90), outline=AMBER + (255,) if hl == i else None, width=5)
        wrap(d, (a + b) / 2, box[1] + 60, b - a - 10, panels[i], 22, INK, B)
        art.lines(d, int(a + 20), box[1] + 140, int(b - a - 50), 6 if i == 1 else 4, 1, 34, fill=(150, 140, 170))


def p_ladder(d, box, p, steps, lit=None):
    lit = len(steps) if lit is None else lit; n = len(steps); y0 = box[3] - 30
    for i, t in enumerate(steps):
        h = 70; y = y0 - (i + 1) * (h + 8); on = i < lit
        x = box[0] + 60 + i * 40; rrect(d, (x, y, box[2] - 60, y + h), 12, fill=AMBER + (255,) if on else (255, 255, 255, 50))
        wrap(d, (x + box[2] - 60) / 2, y + 18, box[2] - 60 - x, t, 22, (40, 30, 20) if on else WHITE)


def p_counter(d, box, p, big, sub=None, color=None):
    cx = (box[0] + box[2]) / 2; cy = (box[1] + box[3]) / 2
    size = 84 if len(big) <= 8 else 58
    y = wrap(d, cx, cy - 70, box[2] - box[0], big, size, tuple(color) if color else AMBER, B, int(255 * ez(p * 2)), 1.1)
    if sub: wrap(d, cx, y + 16, box[2] - box[0], sub, 28, WHITE, R)


def p_ring(d, box, p, label="1:00", sub=None, fill=1.0):
    stopwatch(d, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, 140, ez(p) * fill, label, sub or "")


def p_icon(d, box, p, name, label=None):
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2 - 20
    if name == "card":
        rrect(d, (cx - 190, cy - 115, cx + 190, cy + 115), 24, fill=(15, 15, 22, 255), outline=(200, 200, 215, 255), width=4); d.rectangle((cx - 190, cy - 55, cx + 190, cy - 15), fill=(60, 60, 75, 255)); ctext(d, cx - 40, cy + 40, "BLACK CARD", 28, (210, 210, 225), B)
    elif name == "dress":
        d.polygon([(cx - 40, cy - 130), (cx + 40, cy - 130), (cx + 30, cy - 40), (cx + 140, cy + 140), (cx - 140, cy + 140), (cx - 30, cy - 40)], fill=(245, 240, 235, 255))
    elif name == "bank":
        d.polygon([(cx - 200, cy - 40), (cx, cy - 140), (cx + 200, cy - 40)], fill=(235, 225, 200, 255)); 
        for i in range(5): d.rectangle((cx - 170 + i * 75, cy - 30, cx - 140 + i * 75, cy + 100), fill=(225, 215, 190, 255))
        d.rectangle((cx - 210, cy + 100, cx + 210, cy + 130), fill=(235, 225, 200, 255)); ctext(d, cx, cy - 80, "BANK", 30, INK)
    elif name == "vip":
        rrect(d, (cx - 160, cy - 60, cx + 160, cy + 60), 12, fill=AMBER + (255,)); ctext(d, cx, cy - 26, "VIP", 52, (60, 40, 10))
    elif name == "bed":
        d.rounded_rectangle((cx - 220, cy + 10, cx + 220, cy + 100), 14, fill=(110, 140, 200, 255)); d.rounded_rectangle((cx - 220, cy - 25, cx - 40, cy + 20), 14, fill=(235, 238, 250, 255))
    elif name == "heart":
        ctext(d, cx, cy - 110, "\u2665", 220, RED)
    elif name == "wall":
        d.rectangle((cx - 200, cy - 120, cx + 200, cy + 120), fill=(60, 55, 90, 255)); ctext(d, cx, cy - 20, "VILLAIN", 40, WHITE)
    if label: wrap(d, cx, cy + 150, 560, label, 26, WHITE, B)


PR = {"text": p_text, "quote": p_quote, "cards": p_cards, "tags": p_tags, "phone": p_phone, "timeline": p_timeline, "circles": p_circles, "bars": p_bars,
      "figs": p_figs, "bubble": p_bubble, "flow": p_flow, "editor": p_editor, "ladder": p_ladder, "counter": p_counter, "ring": p_ring, "icon": p_icon}


def make(spec):
    def f(d, p, s):
        lay = spec.get("layout", "one")
        boxes = [ONE] if lay == "one" else TWO
        for key, box in zip(("a", "b"), boxes):
            if key in spec:
                name, args = spec[key]; PR[name](d, box, p, **args)
    return f


def register(path):
    for k, v in json.load(open(path)).items():
        art.DRAW[k] = make(v)
