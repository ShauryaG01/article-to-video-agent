"""Code-drawn illustrations for storyboard shots (no external imagery, no licensing questions).

Each drawer takes (d, p, shot) where d is a PIL ImageDraw (RGBA) on a 1280x720 canvas and p in 0..1 is progress through the shot.
Drawings follow the storyboard's `visual` text for the shot. They are style frames, not finished art: flat shapes, one accent colour.
Run `python -m sherpa2video.art storyboard.json out_dir` to write one still per shot plus a contact sheet.
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
M = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
AMBER, WHITE, RED, CYAN, DIM = (245, 185, 74), (255, 255, 255), (232, 84, 84), (110, 200, 230), (255, 255, 255)
_f = {}


def F(p, s):
    if (p, s) not in _f:
        _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]


def ez(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def ctext(d, x, y, t, size=30, fill=WHITE, font=B, a=255):
    w = d.textlength(t, font=F(font, size))
    d.text((x - w / 2, y), t, font=F(font, size), fill=tuple(fill[:3]) + (a,))


def rrect(d, box, r=18, fill=None, outline=None, width=3):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def phone(d, cx, cy, h=420, a=255):
    w = int(h * 0.5)
    rrect(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 34, fill=(18, 16, 30, a), outline=(230, 230, 245, a), width=5)
    rrect(d, (cx - w / 2 + 14, cy - h / 2 + 40, cx + w / 2 - 14, cy + h / 2 - 40), 10, fill=(40, 36, 66, a))
    return (cx - w / 2 + 14, cy - h / 2 + 40, cx + w / 2 - 14, cy + h / 2 - 40)


def play(d, cx, cy, r=34, fill=AMBER, a=255):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tuple(fill) + (a,))
    d.polygon([(cx - r * .3, cy - r * .5), (cx - r * .3, cy + r * .5), (cx + r * .55, cy)], fill=(30, 25, 50, a))


def lines(d, x, y, w, n, shown=1.0, gap=22, hl=None, fill=(225, 220, 240)):
    for i in range(n):
        k = max(0, min(1, shown * n - i))
        ww = int((w * (0.55 + 0.45 * ((i * 37) % 10) / 10)) * k)
        if ww > 0:
            d.rounded_rectangle((x, y + i * gap, x + ww, y + i * gap + 9), 4, fill=fill + (230,))
    return


def page(d, x, y, w, h, nlines, shown):
    rrect(d, (x, y, x + w, y + h), 16, fill=(245, 242, 235, 255))
    lines(d, x + 28, y + 36, w - 70, nlines, shown, gap=int((h - 70) / max(nlines, 1)), fill=(90, 82, 110))


def stopwatch(d, cx, cy, r, p, label=None, sub=None):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 90), width=14)
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * p, fill=AMBER + (255,), width=14)
    rrect(d, (cx - 16, cy - r - 36, cx + 16, cy - r - 12), 6, fill=(230, 230, 245, 255))
    if label:
        ctext(d, cx, cy - 34, label, int(r * .38))
    if sub:
        ctext(d, cx, cy + 18, sub, int(r * .2), (215, 210, 235), R)


def person(d, x, y, s=1.0, col=WHITE, a=255, run=0):
    c = tuple(col[:3]) + (a,)
    d.ellipse((x - 18 * s, y - 120 * s, x + 18 * s, y - 84 * s), fill=c)
    d.line((x, y - 84 * s, x, y - 25 * s), fill=c, width=int(9 * s))
    if run:
        d.line((x, y - 70 * s, x + 40 * s, y - 50 * s), fill=c, width=int(8 * s)); d.line((x, y - 70 * s, x - 36 * s, y - 88 * s), fill=c, width=int(8 * s))
        d.line((x, y - 25 * s, x + 38 * s, y + 22 * s), fill=c, width=int(9 * s)); d.line((x, y - 25 * s, x - 34 * s, y + 10 * s), fill=c, width=int(9 * s))
    else:
        d.line((x - 34 * s, y - 62 * s, x + 34 * s, y - 62 * s), fill=c, width=int(8 * s))
        d.line((x, y - 25 * s, x - 24 * s, y + 30 * s), fill=c, width=int(9 * s)); d.line((x, y - 25 * s, x + 24 * s, y + 30 * s), fill=c, width=int(9 * s))


def bubble(d, x, y, w, h, text, size=26, fill=(255, 255, 255, 245), col=(40, 30, 70), tail="l"):
    rrect(d, (x, y, x + w, y + h), 26, fill=fill)
    tx = x + 40 if tail == "l" else x + w - 40
    d.polygon([(tx, y + h - 2), (tx + 26, y + h - 2), (tx + (6 if tail == "l" else 20), y + h + 30)], fill=fill)
    import textwrap
    ls = textwrap.wrap(text, max(8, int(w / (size * .6))))
    yy = y + h / 2 - len(ls) * (size + 6) / 2
    for ln in ls:
        ctext(d, x + w / 2, yy, ln, size, col, B); yy += size + 6


def tag(d, cx, cy, t, fill=AMBER, col=(40, 30, 20), size=24, a=255):
    w = d.textlength(t, font=F(B, size)) + 36
    rrect(d, (cx - w / 2, cy - 24, cx + w / 2, cy + 24), 24, fill=tuple(fill[:3]) + (a,))
    ctext(d, cx, cy - size * .65, t, size, col, B, a)


def door(d, cx, cy, w, h, openk=0, label=None, col=(200, 150, 80), inside=(15, 12, 30)):
    rrect(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 6, fill=inside + (255,), outline=(255, 255, 255, 120), width=3)
    ww = int(w * (1 - 0.85 * openk))
    d.polygon([(cx - w / 2, cy - h / 2), (cx - w / 2 + ww, cy - h / 2 + 10 * openk), (cx - w / 2 + ww, cy + h / 2 - 10 * openk), (cx - w / 2, cy + h / 2)], fill=col + (255,))
    d.ellipse((cx - w / 2 + ww - 16, cy, cx - w / 2 + ww - 6, cy + 10), fill=(60, 40, 20, 255))
    if label:
        import textwrap
        yy = cy + h / 2 + 12
        for ln in textwrap.wrap(label, 12)[:3]:
            ctext(d, cx, yy, ln, 17, (235, 230, 250), B); yy += 21


def cracked(d, x, y, w, h, text=None):
    rrect(d, (x, y, x + w, y + h), 20, fill=(235, 242, 250, 70), outline=(255, 255, 255, 200), width=4)
    pts = [(x + w * .55, y), (x + w * .45, y + h * .3), (x + w * .6, y + h * .5), (x + w * .42, y + h * .75), (x + w * .5, y + h)]
    d.line(pts, fill=(255, 255, 255, 230), width=4)
    d.line([(x + w * .6, y + h * .5), (x + w * .8, y + h * .6)], fill=(255, 255, 255, 200), width=3)
    if text:
        import textwrap
        yy = y + h / 2 - 30
        for ln in textwrap.wrap(text, 16):
            ctext(d, x + w / 2, yy, ln, 34, WHITE, B); yy += 42


def flame(d, cx, cy, s=1.0, a=255):
    pts = [(cx, cy - 90 * s), (cx + 40 * s, cy - 30 * s), (cx + 55 * s, cy + 20 * s), (cx + 25 * s, cy + 60 * s), (cx - 25 * s, cy + 60 * s), (cx - 55 * s, cy + 20 * s), (cx - 30 * s, cy - 40 * s)]
    d.polygon(pts, fill=(240, 110, 40, a))
    d.polygon([(cx, cy - 35 * s), (cx + 24 * s, cy + 10 * s), (cx + 14 * s, cy + 50 * s), (cx - 14 * s, cy + 50 * s), (cx - 24 * s, cy + 10 * s)], fill=(255, 205, 90, a))


def waveform(d, x, y, w, h, ph=0.0, col=AMBER):
    n = 60
    for i in range(n):
        a = abs(math.sin(i * .5 + ph * 6) * math.sin(i * .17 + 1)) * h
        xx = x + w * i / n
        d.rounded_rectangle((xx, y - a / 2, xx + w / n * .6, y + a / 2), 3, fill=col + (230,))


def book(d, cx, cy, w=240, h=320):
    rrect(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 10, fill=(120, 60, 90, 255), outline=(255, 255, 255, 200), width=3)
    ctext(d, cx, cy - h / 2 + 40, "TITLE", 34, WHITE, B)
    lines(d, cx - w / 2 + 28, cy + 10, w - 80, 5, 1, 20, fill=(235, 220, 235))


def cross(d, cx, cy, r=50):
    d.line((cx - r, cy - r, cx + r, cy + r), fill=RED + (255,), width=14); d.line((cx - r, cy + r, cx + r, cy - r), fill=RED + (255,), width=14)


def qmark(d, cx, cy, size=240, a=255):
    ctext(d, cx, cy - size * .62, "?", size, AMBER, B, a)


def ring(d, cx, cy, r=50, gem=None):
    d.ellipse((cx - r, cy - r * .6, cx + r, cy + r * 1.1), outline=(240, 200, 90, 255), width=int(r * .28))
    if gem:
        d.polygon([(cx - r * .3, cy - r * .55), (cx + r * .3, cy - r * .55), (cx + r * .2, cy - r * 1.0), (cx - r * .2, cy - r * 1.0)], fill=gem + (255,))
    else:
        d.ellipse((cx - r * .22, cy - r * 1.0, cx + r * .22, cy - r * .6), fill=(230, 240, 255, 255))


def strike_card(d, x, y, w, h, text, k=1.0):
    rrect(d, (x, y, x + w, y + h), 14, fill=(245, 240, 235, int(255 * min(1, k * 3))), outline=RED + (255,), width=3)
    ctext(d, x + w / 2, y + h / 2 - 15, text, 24, (60, 40, 70), B, int(255 * min(1, k * 3)))
    if k > .5:
        e = min(1, (k - .5) * 3)
        d.line((x + 12, y + h / 2, x + 12 + (w - 24) * e, y + h / 2), fill=RED + (255,), width=6)


# ---- shot drawers -------------------------------------------------------------------
def s_1a(d, p, s):
    page(d, 390, 160, 500, 330, 4, ez(p * 1.6)); ctext(d, 640, 515, "The first line of the opening", 24, (215, 210, 235), R)
def s_1b(d, p, s):
    page(d, 390, 140, 500, 300, 6, 1.0); waveform(d, 330, 520, 620, 70, p)
def s_1c(d, p, s):
    ctext(d, 640, 250, "Tonight, she asks for one thing.", 52, AMBER)
    ring(d, 640, 400, 55)
    rrect(d, (40, 62, 540, 112), 10, fill=(0, 0, 0, 170)); ctext(d, 290, 74, "Her Secret Twins, Episode 1, Romance", 20, (230, 225, 245), R)
def s_2a(d, p, s):
    page(d, 120, 170, 620, 330, 9, 1.0); tag(d, 1010, 210, "100 words", a=int(255 * ez(p * 3)), size=34)
def s_2b(d, p, s):
    page(d, 120, 170, 620, 330, 9, 1.0)
    for i, (t, y) in enumerate([("WHO SHE IS", 206), ("WHAT SHE WANTS", 270), ("WHAT'S IN THE WAY", 340), ("ENDS TOMORROW", 410)]):
        k = ez(p * 4 - i * .7)
        d.line((150, y + 24, 150 + 480 * k, y + 24), fill=AMBER + (255,), width=6)
        if k > .3: tag(d, 1000, y + 14, t, a=int(255 * k), size=22)
def s_2c(d, p, s):
    stopwatch(d, 640, 352, 148, ez(p), "130", "")
    ctext(d, 640, 512, "130 words = your first minute", 28, AMBER)
def s_3a(d, p, s):
    book(d, 380, 380); phone(d, 900, 380, 440)
    play(d, 900, 380, 40)
    k = ez(p * 2.5)
    d.arc((300, 160, 460, 260), 200, 340, fill=WHITE + (255,), width=6)
    if k > .6: cross(d, 380, 380, 70)
    ctext(d, 380, 505, "A reader can flip ahead", 26, WHITE, B); ctext(d, 900, 505, "A listener can't", 26, AMBER, B)
def s_3b(d, p, s):
    k = ez(p * 1.5); book(d, int(380 - 600 * k), 380)
    phone(d, 900, 380, 440); waveform(d, 820, 380, 160, 120, p, AMBER)
    ctext(d, 900, 505, "your opening lines = cover + blurb", 24, AMBER, B)
def s_3c(d, p, s):
    sc = phone(d, 640, 370, 520); tag(d, 640, 300, "ROMANCE", size=26); ctext(d, 640, 345, "Her Secret Twins", 22, WHITE, B)
    if p > .4: play(d, 640, 430, 44)
def s_slots(n, items):
    def f(d, p, s):
        ctext(d, 640, 150, "The recipe: 5 steps", 40, AMBER)
        for i in range(5):
            y = 215 + i * 78
            filled = i < n
            k = ez(p * 3) if i == n - 1 else 1
            rrect(d, (240, y, 1040, y + 62), 14, fill=(255, 255, 255, int(235 * (k if filled else .12))), outline=AMBER + (255,), width=2)
            d.ellipse((256, y + 9, 300, y + 53), fill=AMBER + (255,)); ctext(d, 278, y + 14, str(i + 1), 28, (40, 30, 20))
            if filled: d.text((322, y + 16), items[i], font=F(B, 26), fill=(40, 30, 70, int(255 * k)))
    return f
ITEMS = ["Start where something changes", "Put your lead in the first lines", "One promise that matches your title", "Leave one question open", "Read it aloud and time it"]
def s_5a(d, p, s):
    qmark(d, 560, 360, 330, int(255 * ez(p * 2))); rrect(d, (780, 300, 1100, 420), 16, fill=(245, 240, 235, 255)); ctext(d, 940, 328, "130", 70, (60, 40, 70)); ctext(d, 940, 436, "words", 22, WHITE, R)
def s_5b(d, p, s):
    phone(d, 640, 370, 520); sec = int(60 * p); ctext(d, 640, 330, f"0:{sec:02d}" if sec < 60 else "1:00", 70, AMBER); ctext(d, 640, 415, "Read it aloud", 24, WHITE, R)
def s_6a(d, p, s):
    labs = ["THE GOODBYE", "THE DAY THAT DECIDES EVERYTHING", "DANGER", "A WARNING", "A JOKE", "THE LOWEST MOMENT"]
    for i, l in enumerate(labs):
        if p * 7 > i: door(d, 140 + i * 200, 360, 120, 230, 0, l, [(200, 150, 80), (190, 110, 90), (170, 70, 70), (150, 110, 170), (90, 170, 150), (90, 120, 190)][i])
def s_6b(d, p, s):
    door(d, 640, 330, 520, 420, ez(p * 1.6) * .9, None, inside=(245, 240, 225))
    if p > .45: ctext(d, 700, 310, "Today was their tenth birthday.", 30, (30, 20, 50))
    rrect(d, (40, 62, 540, 112), 10, fill=(0, 0, 0, 170)); ctext(d, 290, 74, "Weakest Beast Tamer, Episode 1, Fantasy", 19, (230, 225, 245), R)
def s_6c(d, p, s):
    for i in range(3):
        k = ez(p * 3.5 - i * .9); y = 210 + i * 120
        ctext(d, 540, y, "Today", 80, AMBER if k > .4 else (230, 225, 245)); tag(d, 840, y + 50, str(i + 1) if k > .4 else "", a=int(255 * min(1, k * 3)), size=34)
def s_7a(d, p, s):
    person(d, 500 + 200 * p, 520, 2.2, WHITE, 255, run=1); 
    for i in range(4): d.line((330 + 200 * p - i * 30, 420 + i * 28, 440 + 200 * p - i * 20, 420 + i * 28), fill=(255, 255, 255, 120), width=5)
    ctext(d, 640, 170, "Danger first, explained later", 36, (255, 220, 220))
def s_7b(d, p, s):
    person(d, 420, 560, 2.0, WHITE, 255, run=0); person(d, 780, 580, 1.5, (255, 200, 160), 255, run=0)
    bubble(d, 330, 150, 380, 110, "Run, Aiden! Hurry, son!", 32)
    rrect(d, (40, 62, 540, 112), 10, fill=(0, 0, 0, 170)); ctext(d, 290, 74, "The Godfather's Son, Episode 1, Drama", 19, (230, 225, 245), R)
def s_7c(d, p, s):
    d.rounded_rectangle((300, 430, 980, 520), 14, fill=(110, 140, 200, 255)); d.rounded_rectangle((300, 395, 560, 440), 14, fill=(235, 238, 250, 255))
    d.rounded_rectangle((300, 520, 330, 600), 6, fill=(80, 100, 150, 255)); d.rounded_rectangle((950, 520, 980, 600), 6, fill=(80, 100, 150, 255))
    d.ellipse((700, 300, 900, 380), fill=(235, 190, 150, 255)); ring(d, 840, 345, 22, gem=(60, 190, 110))
    ctext(d, 640, 150, "Every night for eighteen years", 38, WHITE); ctext(d, 640, 205, "It was a dream.", 28, (215, 225, 250), R)
def s_8a(d, p, s):
    flame(d, 640, 380, 2.0 * ez(p * 2))
def s_8b(d, p, s):
    bubble(d, 250, 170, 780, 100, "They said the Dragon King burned his brides alive.", 30)
    flame(d, 640, 470, 1.5 + .12 * math.sin(p * 40)); 
    rrect(d, (40, 62, 540, 112), 10, fill=(0, 0, 0, 170)); ctext(d, 290, 74, "Bride of a Dragon, Episode 1, Romantasy", 19, (230, 225, 245), R)
def s_8c(d, p, s):
    flame(d, 640, 250, .9)
    for i, t in enumerate(["GENRE", "DANGER", "THE MAN SHE HAS TO MARRY"]):
        tag(d, 640, 370 + i * 68, t, a=int(255 * ez(p * 4 - i * .8)), size=30)
def s_9a(d, p, s):
    bubble(d, 120, 230, 360, 150, "HA HA HA", 40); d.line((480, 300, 620, 300), fill=AMBER + (255,), width=8); d.polygon([(620, 280), (650, 300), (620, 320)], fill=AMBER + (255,))
    rrect(d, (700, 240, 860, 380), 20, fill=AMBER + (255,)); d.ellipse((840, 290, 880, 330), fill=AMBER + (255,)); ctext(d, 780, 285, "setup", 28, (40, 30, 20))
    rrect(d, (860, 380, 1100, 520), 16, outline=(255, 255, 255, 80), width=3)
def s_9b(d, p, s):
    cracked(d, 380, 170, 520, 320); rrect(d, (560, 300, 720, 340), 8, fill=(240, 220, 190, 255)); ctext(d, 640, 306, "heals", 22, (90, 60, 40))
    ctext(d, 640, 520, "The exact wound your story will heal", 28, AMBER)
def s_9c(d, p, s):
    cracked(d, 340, 170, 600, 320, "Ethan, we need to break up."); rrect(d, (40, 62, 540, 112), 10, fill=(0, 0, 0, 170)); ctext(d, 290, 74, "My Super Opulent System, Episode 1", 19, (230, 225, 245), R)
def s_10a(d, p, s):
    for i, t in enumerate(["WAKING UP", "BACKSTORY FIRST", "WEATHER AND SCENERY", "TOO MANY NAMES"]):
        strike_card(d, 340, 170 + i * 105, 600, 80, t, ez(p * 4 - i * .8))
def s_10b(d, p, s):
    for i, t in enumerate(["WAKING UP", "BACKSTORY FIRST", "WEATHER AND SCENERY", "TOO MANY NAMES"]):
        strike_card(d, 60, 150 + i * 80, 520, 66, t, 1.0)
    strike_card(d, 660, 280, 580, 90, "NOTHING TO DO WITH THE TITLE", ez(p * 3))
def s_10c(d, p, s):
    for i in range(5):
        k = 1.0 if i == 2 else 1 - ez(p * 2 - i * .1)
        person(d, 240 + i * 200, 425, 1.7, AMBER if i == 2 else WHITE, int(255 * max(k, .12 if i != 2 else 1)))
    ctext(d, 640, 505, "Five characters is four too many", 30, WHITE)
def s_11a(d, p, s):
    stopwatch(d, 640, 352, 132, 0.25, "1:00", ""); ctext(d, 640, 508, "Try it on your first episode", 30, AMBER)
def s_11b(d, p, s):
    phone(d, 400, 380, 480); ctext(d, 400, 350, "1:00", 60, AMBER)
    ctext(d, 880, 270, "What does the", 44, AMBER); ctext(d, 880, 325, "listener want", 44, AMBER); ctext(d, 880, 380, "to know?", 44, AMBER)


# ---- Gold-contract deck (shot ids start with G) -----------------------------------------
GOLD = (236, 190, 70)


def badge(d, cx, cy, r=90, text="GOLD", a=255):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GOLD + (a,), outline=(255, 235, 170, a), width=6)
    d.ellipse((cx - r * .78, cy - r * .78, cx + r * .78, cy + r * .78), outline=(150, 100, 20, a), width=4)
    ctext(d, cx, cy - r * .3, text, int(r * .5), (90, 55, 10), B, a)


def dots(d, cx, cy, n=3, used=0, r=18):
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * 60
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=(255, 255, 255, 60) if i < used else GOLD + (255,), outline=(255, 255, 255, 200), width=3)


def check_row(d, x, y, w, text, k=1.0, bad=False):
    rrect(d, (x, y, x + w, y + 64), 14, fill=(255, 255, 255, int(235 * min(1, k * 3))))
    if k > .3:
        c = RED if bad else (60, 170, 110)
        d.ellipse((x + 14, y + 12, x + 54, y + 52), fill=c + (255,))
        d.line((x + 24, y + 33, x + 32, y + 42, x + 46, y + 22), fill=WHITE + (255,), width=6)
    d.text((x + 72, y + 18), text, font=F(B, 26), fill=(40, 30, 70, int(255 * min(1, k * 3))))


def g1a(d, p, s):
    ctext(d, 640, 150, "\u201c", 160, GOLD)
    for i, ln in enumerate(["If we have to read your whole show", "to understand your application,", "the application isn't doing its job."]):
        a = int(255 * ez(p * 3 - i * .5)); ctext(d, 640, 270 + i * 62, ln, 40, WHITE, B, a)
    ctext(d, 640, 520, "Sherpa editor, on Gold applications", 22, (200, 205, 230), R)
def g1b(d, p, s):
    d.polygon([(280, 340), (370, 340), (410, 260), (240, 260)], fill=(240, 220, 150, 255)); d.rectangle((318, 340, 332, 520), fill=(200, 190, 150, 255)); d.rectangle((270, 520, 380, 540), fill=(200, 190, 150, 255))
    for i, x in enumerate((900, 1000)):
        d.rounded_rectangle((x - 40, 460, x + 40, 540), 12, fill=(245, 240, 230, 255)); d.arc((x + 25, 475, x + 70, 520), -80, 80, fill=(245, 240, 230, 255), width=8)
    ctext(d, 640, 300, f"{int(50000 * ez(p * 1.4)):,}", 110, GOLD); ctext(d, 640, 430, "words", 36, WHITE, R)
def g1c(d, p, s):
    badge(d, 640, 330, 120 * ez(p * 2) + 10); ctext(d, 640, 520, "You're ready to apply", 36, WHITE)
def g2a(d, p, s):
    d.line((140, 380, 1140, 380), fill=(255, 255, 255, 100), width=8)
    for i, (x, t) in enumerate([(240, "APPLY FOR GOLD"), (640, "SIGN A GOLD CONTRACT"), (1040, "GET INVITED TO PLATINUM")]):
        d.ellipse((x - 34, 346, x + 34, 414), fill=GOLD + (255,) if i == 0 else (255, 255, 255, 60)); ctext(d, x, 355, str(i + 1), 40, (60, 40, 10) if i == 0 else WHITE)
        ctext(d, x, 440, t, 22, WHITE, B)
    tag(d, 240, 280, "50K words", size=24); ctext(d, 240, 500, "reply within 15 days", 24, GOLD)
def g2b(d, p, s):
    g2a(d, 0, s); d.ellipse((606, 346, 674, 414), fill=GOLD + (255,)); ctext(d, 640, 355, "2", 40, (60, 40, 10)); dots(d, 640, 495, 3, 0); ctext(d, 640, 518, "up to 3 attempts, with editor feedback", 22, WHITE, R)
def g2c(d, p, s):
    g2b(d, 0, s); d.ellipse((1006, 346, 1074, 414), fill=GOLD + (255,)); ctext(d, 1040, 355, "3", 40, (60, 40, 10)); badge(d, 1040, 250, 55, "PLAT", 255)
def g3a(d, p, s):
    for i, t in enumerate(["Ongoing on Pocket FM", "At least 50,000 words", "Not signed elsewhere"]):
        check_row(d, 300, 200 + i * 92, 680, t, ez(p * 4 - i * 1.1))
def g3b(d, p, s):
    rrect(d, (380, 220, 900, 460), 20, fill=(245, 240, 235, 255)); ctext(d, 640, 290, "COMPLETED STORY", 34, (60, 40, 70)); cross(d, 640, 390, 40); ctext(d, 640, 500, "Completed stories can't apply", 30, WHITE)
def g3c(d, p, s):
    dots(d, 640, 340, 3, 0, 30); ctext(d, 640, 430, "3 attempts per story", 38, GOLD); ctext(d, 640, 495, "Make the first one count", 26, WHITE, R)
def g4a(d, p, s):
    rrect(d, (420, 140, 860, 505), 20, fill=(245, 240, 225, 255)); rrect(d, (560, 120, 720, 165), 12, fill=(120, 120, 140, 255)); ctext(d, 640, 195, "GOLD STANDARDS", 26, (60, 40, 70))
    lines(d, 460, 255, 320, 6, 1.0, 36, fill=(150, 140, 170)); ctext(d, 640, 522, "Standards may change over time", 24, GOLD)
def g4_items(n):
    def f(d, p, s):
        its = ["Premise", "Listeners come back", "Consistent posting", "8 to 12 min episodes", "Yours to sign"]
        rrect(d, (360, 120, 920, 510), 20, fill=(245, 240, 225, 255))
        for i in range(5):
            y = 148 + i * 70; k = ez(p * 3 - (i - (0 if n == 3 else 3)) * .8) if (i < 3 if n == 3 else i >= 3) else (1 if n == 5 else 0)
            if i < 3 and n == 5: k = 1
            d.ellipse((392, y, 440, y + 48), outline=(60, 40, 70, 255), width=3)
            if k > .2: d.line((402, y + 25, 413, y + 38, 432, y + 12), fill=(60, 170, 110, 255), width=7)
            d.text((460, y + 8), its[i], font=F(B, 28), fill=(40, 30, 70, int(255 * min(1, max(.15, k)))))
        ctext(d, 640, 520, "Standards may change over time", 20, (200, 205, 230), R)
    return f
def g5a(d, p, s):
    rrect(d, (360, 180, 640, 400), 10, fill=(30, 28, 50, 255), outline=WHITE + (255,), width=4); d.rectangle((360, 180, 640, 230), fill=WHITE + (255,))
    for i in range(6): d.polygon([(360 + i * 48, 180), (400 + i * 48, 180), (376 + i * 48, 230), (336 + i * 48, 230)], fill=(30, 28, 50, 255))
    ctext(d, 500, 290, "TRAILER", 40, GOLD); stopwatch(d, 860, 340, 100, ez(p), "1:00", ""); ctext(d, 640, 520, "One minute to show why listeners will love it", 28, WHITE, R)
def g5b(d, p, s):
    sc = phone(d, 640, 370, 520); rrect(d, (sc[0] + 8, sc[1] + 12, sc[2] - 8, sc[1] + 130), 10, fill=GOLD + (255,))
    ctext(d, 640, sc[1] + 22, "Complete this", 18, (60, 40, 10)); ctext(d, 640, sc[1] + 44, "application yourself.", 18, (60, 40, 10)); ctext(d, 640, sc[1] + 72, "Avoid AI-generated", 14, (60, 40, 10), R); ctext(d, 640, sc[1] + 90, "content.", 14, (60, 40, 10), R)
    lines(d, sc[0] + 24, sc[1] + 170, 150, 5, 1, 34, fill=(210, 205, 235)); ctext(d, 1000, 340, "Editors want to hear", 30, WHITE); ctext(d, 1000, 385, "you, not a tool.", 30, GOLD)
def _form(d, glow, p=1.0):
    rrect(d, (300, 130, 700, 590), 18, fill=(245, 240, 230, 255))
    names = ["Email", "Release frequency", "Estimated length", "Story outline", "Main character", "Book's wow factor", "Other platforms"]
    for i, nme in enumerate(names):
        y = 160 + i * 58; g = i in glow
        rrect(d, (326, y, 674, y + 44), 10, fill=GOLD + (255,) if g else (225, 220, 235, 255)); d.text((342, y + 9), nme, font=F(B, 22), fill=(60, 40, 10) if g else (110, 100, 130))
def g6a(d, p, s):
    _form(d, [3, 4, 5]); ctext(d, 960, 300, "7 required fields", 36, WHITE); ctext(d, 960, 350, "3 about the story", 30, GOLD)
def g6b(d, p, s):
    _form(d, [3]); bubble(d, 740, 200, 460, 170, "Who wants what? What stands in the way? What's at stake?", 26)
def g6c(d, p, s):
    _form(d, [4]); bubble(d, 740, 240, 460, 140, "Why will listeners follow them, episode after episode?", 26)
def g6d(d, p, s):
    _form(d, [5]); bubble(d, 740, 220, 460, 120, "What makes someone tap next episode?", 26); tag(d, 960, 440, "Short and specific", size=28)
def g7a(d, p, s):
    k = ez(p * 2); rrect(d, (440, 300, 840, 380), 40, fill=GOLD + (255,)); ctext(d, 640, 320, "Submit", 38, (60, 40, 10))
    rrect(d, (400, 430, 880, 520), 18, fill=(60, 170, 110, int(255 * k))); ctext(d, 640, 455, "Application submitted", 34, WHITE, B, int(255 * k))
def g7b(d, p, s):
    rrect(d, (260, 180, 600, 480), 18, fill=(245, 240, 230, 255)); d.rectangle((260, 180, 600, 250), fill=RED + (255,)); ctext(d, 430, 195, "15 DAYS", 36, WHITE); ctext(d, 430, 300, "15", 120, (60, 40, 70))
    rrect(d, (720, 230, 1020, 430), 10, fill=(255, 245, 200, 255)); ctext(d, 870, 260, "Editor's note", 26, (80, 50, 10)); lines(d, 750, 320, 230, 4, 1, 28, fill=(150, 130, 90)); ctext(d, 870, 460, "yes or no, with a reason", 24, WHITE, R)
def g7c(d, p, s):
    for i in range(4):
        rrect(d, (430 + i * 28, 480 - i * 78 - 30, 850 + i * 28, 520 - i * 78 - 30), 10, fill=(245, 240, 230, 255 - i * 20)); ctext(d, 640 + i * 28, 484 - i * 78 - 30, f"Episode {i + 1}", 22, (60, 40, 70))
    ctext(d, 640, 520, "Keep publishing while you wait", 30, GOLD)
def g8a(d, p, s):
    rrect(d, (300, 180, 700, 500), 18, fill=(245, 240, 230, 255)); ctext(d, 500, 215, "Not yet", 40, RED); lines(d, 340, 300, 320, 4, 1, 34, fill=(150, 140, 170))
    tag(d, 880, 270, "Review feedback", size=26, fill=(255, 255, 255)); tag(d, 880, 350, "Reapply", size=28)
def g8b(d, p, s):
    dots(d, 640, 330, 3, 1, 34); ctext(d, 640, 430, "3 attempts per story", 38, WHITE); ctext(d, 640, 490, "1 used", 28, GOLD, R)
def g8c(d, p, s):
    ctext(d, 640, 150, "50,000 words", 66, GOLD); ctext(d, 640, 250, "= you can apply", 36, WHITE, R)
    rrect(d, (440, 330, 840, 450), 14, outline=RED + (255,), width=4); ctext(d, 640, 365, "NOT a guaranteed contract", 30, RED); ctext(d, 640, 520, "A great application is what gets you there.", 30, WHITE)
def g8d(d, p, s):
    ctext(d, 640, 230, "The application isn't doing its job.", 40, (255, 255, 255), B, int(255 * (1 - ez(p))) + 90)
    ctext(d, 640, 330, "Make yours do its job.", 58, GOLD)
    badge(d, 640, 490, 70)

DRAW = {"1a": s_1a, "1b": s_1b, "1c": s_1c, "2a": s_2a, "2b": s_2b, "2c": s_2c, "3a": s_3a, "3b": s_3b, "3c": s_3c,
        "4a": s_slots(0, ITEMS), "4b": s_slots(1, ITEMS), "4c": s_slots(2, ITEMS), "4d": s_slots(3, ITEMS), "5a": s_slots(4, ITEMS), "5b": s_slots(5, ITEMS),
        "6a": s_6a, "6b": s_6b, "6c": s_6c, "7a": s_7a, "7b": s_7b, "7c": s_7c, "8a": s_8a, "8b": s_8b, "8c": s_8c, "9a": s_9a, "9b": s_9b, "9c": s_9c,
        "10a": s_10a, "10b": s_10b, "10c": s_10c, "11a": s_11a, "11b": s_11b}
DRAW.update({'G1a': g1a, 'G1b': g1b, 'G1c': g1c, 'G2a': g2a, 'G2b': g2b, 'G2c': g2c, 'G3a': g3a, 'G3b': g3b, 'G3c': g3c, 'G4a': g4a, 'G4b': g4_items(3), 'G4c': g4_items(5), 'G5a': g5a, 'G5b': g5b, 'G6a': g6a, 'G6b': g6b, 'G6c': g6c, 'G6d': g6d, 'G7a': g7a, 'G7b': g7b, 'G7c': g7c, 'G8a': g8a, 'G8b': g8b, 'G8c': g8c, 'G8d': g8d})
# 5a in the storyboard is the question-mark shot, 5b the timer shot: override the slot placeholders
DRAW["5a"], DRAW["5b"] = s_5a, s_5b


DECK = {"G": ((14, 22, 48), (28, 40, 78)), "R": ((12, 52, 70), (20, 100, 120)), "V": ((60, 24, 50), (110, 36, 66)), "S": ((22, 58, 48), (36, 104, 80))}
SCENE = [((43, 35, 80), (74, 43, 99)), ((20, 50, 80), (30, 90, 110)), ((70, 30, 60), (110, 40, 70)), ((30, 60, 55), (40, 100, 80))]


def palette(shot_id, scene):
    return DECK.get(shot_id[0]) if shot_id[0] in DECK and not shot_id[0].isdigit() else SCENE[(scene - 1) % 4]


def draw_shot(img, shot_id, p):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    fn = DRAW.get(shot_id)
    if fn:
        fn(d, p, shot_id)
    img.paste(layer, (0, 0), layer)
    return img


def bg(pal):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img); a, b = pal
    for y in range(H):
        k = y / H; d.line([(0, y), (W, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    return img


if __name__ == "__main__":
    sb = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    PAL = [((43, 35, 80), (74, 43, 99)), ((20, 50, 80), (30, 90, 110)), ((70, 30, 60), (110, 40, 70)), ((30, 60, 55), (40, 100, 80))]
    GOLDPAL = ((14, 22, 48), (28, 40, 78))
    thumbs = []
    for fr in sb["frames"]:
        img = bg(GOLDPAL if fr["shot"].startswith("G") else PAL[(fr["scene"] - 1) % 4]); d = ImageDraw.Draw(img, "RGBA")
        draw_shot(img, fr["shot"], 1.0)
        d = ImageDraw.Draw(img, "RGBA"); d.text((40, 28), f"{fr['shot']}  {fr['framing']}", font=F(R, 22), fill=AMBER + (230,))
        img.save(f"{out}/{fr['shot']}.png"); thumbs.append(img.resize((320, 180)))
    cols = 4; rows = math.ceil(len(thumbs) / cols); sheet = Image.new("RGB", (cols * 320, rows * 180))
    for i, t in enumerate(thumbs): sheet.paste(t, ((i % cols) * 320, (i // cols) * 180))
    sheet.save(f"{out}/contact_sheet.png"); print(len(thumbs), "frames")
