"""Music bed and sound effects synthesised in code (numpy), so there is nothing to license.

bgm: a quiet four-chord pad (Am, F, C, G, 8 s each) with a slow swell. Ducks under narration.
sfx: a soft tick on every shot change and a short whoosh on every scene change.
These are placeholders with the right timing and level. A sound designer would replace them; the brief for that is in each screenplay's BGM/SFX notes.
"""
import numpy as np
from scipy.io import wavfile

SR = 24000
CHORDS = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 261.63, 329.63), (196.0, 246.94, 293.66)]


def pad(total):
    t = np.arange(int(total * SR)) / SR
    out = np.zeros_like(t)
    for i, ch in enumerate(CHORDS * int(total / 32 + 2)):
        a, b = i * 8.0, i * 8.0 + 9.0
        if a >= total: break
        m = (t >= a) & (t < b); tt = t[m] - a
        env = np.minimum(1, tt / 2.5) * np.minimum(1, (b - a - tt) / 2.5)
        for f in ch:
            out[m] += env * (np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * 2 * f * tt + 1) + .2 * np.sin(2 * np.pi * f * .5 * tt)) / 3
    out *= 0.7 + 0.3 * np.sin(2 * np.pi * t / 11)
    return out / max(1e-6, np.abs(out).max())


def tick(n=0.05):
    t = np.arange(int(n * SR)) / SR
    return np.sin(2 * np.pi * 1500 * t) * np.exp(-t * 90) * .8


def whoosh(n=0.45):
    rng = np.random.default_rng(3); t = np.arange(int(n * SR)) / SR
    x = rng.standard_normal(len(t)); k = np.convolve(x, np.ones(40) / 40, "same") * 2.2
    return (x * .3 + k) * np.sin(np.pi * t / n) ** 2 * .35


def put(buf, snd, at, gain):
    i = int(at * SR)
    if i < 0 or i >= len(buf): return
    j = min(len(buf), i + len(snd)); buf[i:j] += snd[:j - i] * gain


def mix(narr_wav, shot_starts, scene_starts, out_wav, music_gain=0.16, sfx_gain=0.5):
    sr, n = wavfile.read(narr_wav); n = n.astype(np.float32) / 32768.0
    if n.ndim > 1: n = n.mean(1)
    total = len(n) / sr
    # narration envelope for ducking
    win = int(.12 * sr); env = np.sqrt(np.convolve(n ** 2, np.ones(win) / win, "same")); env = np.convolve(env / max(1e-6, env.max()), np.ones(int(.3 * sr)) / int(.3 * sr), "same")
    duck = 1 - 0.65 * np.clip(env * 3, 0, 1)
    bed = pad(total)[:len(n)] * music_gain * duck
    fx = np.zeros(len(n), dtype=np.float32)
    for s in shot_starts: put(fx, tick(), s, sfx_gain * .5)
    for s in scene_starts: put(fx, whoosh(), max(0, s - .1), sfx_gain)
    m = n + bed + fx
    m = m / max(1.0, np.abs(m).max() / .95)
    wavfile.write(out_wav, sr, (m * 32767).astype(np.int16))
