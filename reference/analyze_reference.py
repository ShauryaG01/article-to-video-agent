#!/usr/bin/env python3
"""Learn pacing from reference explainer videos and write reference/style_profile.measured.json.

For each YouTube URL/id: yt-dlp downloads a small mp4 + captions, ffmpeg detects cuts, the caption track gives
words-per-minute, hook length and sentence length. The profile is injected into the screenplay prompt as *pacing hints*
(not as content), so the agent copies rhythm, never wording.

    python reference/analyze_reference.py HHuTrcXNxOk qD0_yWgifDM l_NYrWqUR40
Needs: yt-dlp, ffmpeg. If YouTube asks you to sign in, export cookies and set S2V_COOKIES=/path/cookies.txt. Local files work too: analyze_reference.py clip.mp4 (+ clip.vtt). Whisper can replace captions for videos without them (see docs/process_note.md).
"""
import json, os, re, statistics, subprocess, sys, glob, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def vtt_cues(path):
    """Return [(start_sec, text)] with YouTube's rolling-caption duplicates removed."""
    cues, seen_tail = [], ""
    t = None
    for line in open(path, encoding="utf-8"):
        m = re.match(r"(\d+):(\d+):(\d+\.\d+) --> ", line)
        if m:
            t = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
            continue
        line = re.sub(r"<[^>]+>", "", line).strip()
        if not line or line.startswith(("WEBVTT", "Kind:", "Language:")) or t is None:
            continue
        if line == seen_tail:
            continue
        cues.append((t, line))
        seen_tail = line
    return cues


def analyze(vid):
    d = tempfile.mkdtemp()
    url = f"https://www.youtube.com/watch?v={vid}" if "/" not in vid else vid
    cookies = ["--cookies", os.environ["S2V_COOKIES"]] if os.environ.get("S2V_COOKIES") else []
    if os.path.isfile(vid):  # local mode: a video file, with optional sibling .vtt
        d = os.path.dirname(os.path.abspath(vid))
        mp4 = vid
        vtt = os.path.splitext(vid)[0] + ".vtt"
        dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid]).stdout.strip() or 0)
        return _measure({"id": vid, "title": os.path.basename(vid), "channel": "local", "duration_sec": dur}, mp4, vtt if os.path.exists(vtt) else None, dur)
    run(["yt-dlp", *cookies, "-f", "worst[ext=mp4]/worst", "--write-auto-subs", "--sub-langs", "en", "--sub-format", "vtt",
         "-o", f"{d}/v.%(ext)s", "--print-to-file", "%(title)s|%(channel)s|%(duration)s", f"{d}/meta.txt", url])
    mp4 = next(iter(glob.glob(f"{d}/v.mp4") + glob.glob(f"{d}/v.*.mp4") + glob.glob(f"{d}/v.webm")), None)
    meta = open(f"{d}/meta.txt").read().strip().split("|") if os.path.exists(f"{d}/meta.txt") else ["?", "?", "0"]
    dur = float(meta[2] or 0)
    vtt = next(iter(glob.glob(f"{d}/*.vtt")), None)
    return _measure({"id": vid, "title": meta[0], "channel": meta[1], "duration_sec": dur}, mp4, vtt, dur)



def whisper_vtt(mp4, d):
    """Transcribe mp4 to a .vtt in d with the whisper CLI when no caption track exists. Returns the vtt path or None."""
    import shutil
    if not mp4 or not shutil.which("whisper"):
        return None
    run(["whisper", mp4, "--model", "tiny", "--output_format", "vtt", "--output_dir", d])
    return next(iter(glob.glob(f"{d}/*.vtt")), None)

def _measure(out, mp4, vtt, dur):
    if mp4 and not vtt:
        vtt = whisper_vtt(mp4, os.path.dirname(os.path.abspath(mp4)))
        if vtt:
            out["transcript"] = "whisper-tiny (no caption track)"
    if mp4:
        r = run(["ffmpeg", "-i", mp4, "-vf", "select='gt(scene,0.30)',showinfo", "-an", "-f", "null", "-"])
        cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
        gaps = [b - a for a, b in zip([0] + cuts, cuts + [dur])] if cuts else [dur]
        out.update(cuts=len(cuts), cuts_per_min=round(len(cuts) / (dur / 60), 1) if dur else None,
                   median_shot_sec=round(statistics.median(gaps), 1), first_cut_sec=round(cuts[0], 1) if cuts else None)
    if vtt:
        cues = vtt_cues(vtt)
        words = " ".join(t for _, t in cues).split()
        first15 = " ".join(t for s, t in cues if s < 15).split()
        sents = [s for s in re.split(r"(?<=[.!?])\s+", " ".join(words)) if s]
        out.update(words=len(words), wpm=round(len(words) / (dur / 60)) if dur else None, words_in_first_15s=len(first15),
                   avg_sentence_words=round(statistics.mean(len(s.split()) for s in sents), 1) if sents else None,
                   questions=sum(1 for s in sents if s.endswith("?")), opening_line=" ".join(words[:25]))
    return out


def main(ids):
    vids = [analyze(v) for v in ids]
    vids = [v for v in vids if v.get("duration_sec")]
    if not vids:
        sys.exit("No reference could be analysed (YouTube often needs S2V_COOKIES=/path/cookies.txt). nothing written.")
    num = lambda k: [v[k] for v in vids if v.get(k) is not None]
    prof = {"references": vids, "targets": {
        "wpm": round(statistics.mean(num("wpm"))) if num("wpm") else None,
        "cuts_per_min": round(statistics.mean(num("cuts_per_min")), 1) if num("cuts_per_min") else None,
        "median_shot_sec": round(statistics.mean(num("median_shot_sec")), 1) if num("median_shot_sec") else None,
        "avg_sentence_words": round(statistics.mean(num("avg_sentence_words")), 1) if num("avg_sentence_words") else None,
        "hook": "first spoken line lands inside 5 seconds; open on a concrete situation or a question, not a title card"},
        "note": "Pacing hints only. Hard rules in prompts/screenplay_system.md (faithfulness, 180-240s) win over this profile."}
    json.dump(prof, open(os.path.join(HERE, "style_profile.measured.json"), "w"), indent=2)
    print(json.dumps(prof["targets"], indent=2))


if __name__ == "__main__":
    main(sys.argv[1:] or ["HHuTrcXNxOk", "qD0_yWgifDM", "l_NYrWqUR40"])
