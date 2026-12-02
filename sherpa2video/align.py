"""Word-level timing: align the known script text to each narration WAV with faster-whisper word timestamps.

    python -m sherpa2video.align samples/<slug>/screenplay.json narration/<deck>

Writes <audio>.words.json next to each WAV: one [start, end] (seconds, relative to the clip) per script word.
ASR words are matched to script words by sequence matching; unmatched words are interpolated between matched neighbours.
"""
import json, re, sys, difflib, glob, os
from . import render_video as rv


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def align_scene(model, wav, text):
    segs, _ = model.transcribe(wav, word_timestamps=True, language="en", beam_size=5)
    asr = [(norm(w.word), w.start, w.end) for s in segs for w in s.words if norm(w.word)]
    raw = rv.raw_tokens(text)
    script = [norm(w) for w in raw]
    sm = difflib.SequenceMatcher(None, script, [a[0] for a in asr], autojunk=False)
    t = [None] * len(script)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            t[i + k] = [asr[j + k][1], asr[j + k][2]]
    dur = rv.dur(wav)
    n_ok = sum(1 for x in t if x)
    # interpolate gaps
    i = 0
    while i < len(t):
        if t[i] is None:
            j = i
            while j < len(t) and t[j] is None:
                j += 1
            a = t[i - 1][1] if i else 0.0
            b = t[j][0] if j < len(t) else dur
            for k in range(i, j):
                t[k] = [a + (b - a) * (k - i) / (j - i), a + (b - a) * (k - i + 1) / (j - i)]
            i = j
        else:
            i += 1
    return t, n_ok / max(1, len(script))


if __name__ == "__main__":
    from faster_whisper import WhisperModel
    sp = json.load(open(sys.argv[1])); adir = sys.argv[2]
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    for s in sp["scenes"]:
        wav = rv.audio_path(adir, s["n"])
        t, frac = align_scene(model, wav, s["voiceover"])
        json.dump(t, open(wav + ".words.json", "w"))
        print(s["n"], f"matched {frac:.0%}", flush=True)


def mismatches(model, wav, text):
    """Script words with no ASR counterpart (candidates for mispronunciation, number-reading differences or ASR error)."""
    segs, _ = model.transcribe(wav, word_timestamps=True, language="en", beam_size=5)
    asr = [norm(w.word) for s in segs for w in s.words if norm(w.word)]
    raw = rv.raw_tokens(text); script = [norm(w) for w in raw]
    sm = difflib.SequenceMatcher(None, script, asr, autojunk=False)
    ok = set()
    for i, j, n in sm.get_matching_blocks():
        ok.update(range(i, i + n))
    return [(raw[i], " ".join(raw[max(0, i - 2):i + 3])) for i in range(len(raw)) if i not in ok]
