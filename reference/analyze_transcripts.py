#!/usr/bin/env python3
"""Measure *script* style from reference-video transcripts (no video download needed).

    python reference/analyze_transcripts.py id=duration_sec:title::file.txt ...
Writes reference/style_profile.measured.json (preferred by the pipeline over the defaults).
Transcripts are NOT stored in the repo (copyright); only the measured numbers are.
Cut rate / shot length need the video itself: use analyze_reference.py for those.
"""
import json, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def clean(raw):
    lines = [l for l in raw.splitlines() if not l.startswith(("[1]", "http")) and not re.match(r"^(Translator|Reviewer):", l)]
    t = re.sub(r"\s+", " ", " ".join(lines))
    t = re.sub(r"^(Translator: [A-Za-z ]+ )?(Reviewer: [A-Za-z ]+ )?", "", t)
    return t.strip()


def measure(vid, dur, title, text):
    words = text.split()
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) > 1]
    lens = [len(s.split()) for s in sents]
    you = len(re.findall(r"\b(you|your|you're|you've)\b", text, re.I))
    first_q = next((i for i, s in enumerate(sents) if s.endswith("?")), None)
    q_pos = [i for i, s in enumerate(sents) if s.endswith("?")]
    return {"id": vid, "title": title, "duration_sec": dur, "words": len(words), "wpm": round(len(words) / (dur / 60)),
            "sentences": len(sents), "avg_sentence_words": round(statistics.mean(lens), 1), "median_sentence_words": statistics.median(lens),
            "pct_sentences_12_words_or_less": round(100 * sum(1 for n in lens if n <= 12) / len(lens)),
            "questions": len(q_pos), "first_question_after_sentences": first_q, "you_per_100_words": round(100 * you / len(words), 1),
            "words_in_first_sentence": lens[0], "hook_sentence_count_before_first_question": first_q,
            "opening": " ".join(words[:18]), "closing": " ".join(words[-20:])}


def main(specs):
    refs = []
    for sp in specs:
        vid, rest = sp.split("=", 1)
        dur, rest2 = rest.split(":", 1)
        title, path = rest2.rsplit("::", 1)
        refs.append(measure(vid, float(dur), title, clean(open(path, encoding="utf-8").read())))
    avg = lambda k: round(statistics.mean(r[k] for r in refs), 1)
    prof = {"status": "measured from transcripts (scripts only); shot/cut rate NOT measured",
            "source": "YouTube pages fetched as text; transcripts not stored",
            "references": refs,
            "targets": {"wpm": round(avg("wpm")), "avg_sentence_words": avg("avg_sentence_words"),
                        "pct_sentences_12_words_or_less": round(avg("pct_sentences_12_words_or_less")),
                        "questions_per_video": avg("questions"), "you_per_100_words": avg("you_per_100_words"),
                        "hook": "open with a concrete fact, story or question; first question lands within the first 6 sentences"}}
    json.dump(prof, open(os.path.join(HERE, "style_profile.measured.json"), "w"), indent=2, ensure_ascii=False)
    print(json.dumps({"targets": prof["targets"], "per_video": [{k: r[k] for k in ("title", "wpm", "avg_sentence_words", "questions", "first_question_after_sentences", "you_per_100_words")} for r in refs]}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
