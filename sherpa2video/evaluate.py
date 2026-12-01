"""Second, softer layer of evaluation: how well is each spoken sentence *grounded* in the blocks the scene cites,
and does the script have the pacing/structure of a good explainer? Deterministic, no LLM.

Grounding score of a sentence = share of its content words (stop-words removed, crude stemming) that occur in the
text of the blocks the scene cites (source_refs + claim refs; IS1.. resolve to the In-short bullets). Verbatim quotes
score 1.0. Low scores are where new words (possible drift) enter the script, so a reviewer reads those first.
"""
from __future__ import annotations
import json, pathlib, re, statistics, sys
from .extract import Article
from .validate import norm_ws

STOP = set("""a an the and or but so then than that this these those it its it's is are was were be been being am do does did have has had
i you your you're you've we our he she his her they them their there here of to in on at by for with from as into over under about after
before up down out off not no yes if when while what which who whom why how all any each every both more most some such own same too very can will
just now one two three four five six seven eight nine ten first second third next let's lets also only even still again once ever never
way ways say says said get gets got make makes made take takes put puts give gives let see look want wants need needs know knows like""".split())
GLUE = re.compile(r"^(here is|here's|take |try it|try it on|three milestones|five mistakes|mistakes to avoid|things that|before you start|can you apply|who is in)", re.I)


def stem(w: str) -> str:
    for suf in ("ing", "ed", "es", "s", "ly"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[: -len(suf)]
    return w


def content_words(t: str) -> list[str]:
    return [stem(w) for w in re.findall(r"[a-z0-9']+", t.lower().replace("’", "'")) if w not in STOP and len(w) > 2]


def sentences(t: str) -> list[str]:
    t = re.sub(r"\s+", " ", t)
    return [s.strip() for s in re.split(r'(?<=[.!?])["”]?\s+(?=[A-Z"“<])', t) if s.strip()]


def block_text(art: Article, ref: str) -> str:
    if ref.startswith("IS") and ref[2:].isdigit():
        i = int(ref[2:]) - 1
        return art.in_short[i] if i < len(art.in_short) else ""
    for s in art.sections:
        if s.id == ref:
            return s.heading + " " + " ".join(b.text for b in s.blocks)
        for b in s.blocks:
            if b.id == ref:
                return s.heading + " " + b.text + " " + b.source
    return ""


def evaluate(sp: dict, art: Article) -> dict:
    rows, low = [], []
    for s in sp["scenes"]:
        refs = set(s["source_refs"]) | {r for c in s["claims"] for r in c.get("refs", [])}
        pool = set(content_words(" ".join(block_text(art, r) for r in refs) + " " + s["visual"].get("on_screen_text", "") * 0))
        for sent in sentences(s["voiceover"]):
            cw = content_words(sent)
            quoted = norm_ws(sent.strip('"“” ')) in norm_ws(" ".join(block_text(art, r) for r in refs))
            score = 1.0 if (not cw or quoted) else sum(1 for w in cw if w in pool) / len(cw)
            rows.append((s["n"], sent, round(score, 2), bool(GLUE.match(sent)) or len(sent.split()) <= 6))
            if score < 0.6 and not rows[-1][3]:
                low.append({"scene": s["n"], "score": round(score, 2), "sentence": sent,
                            "new_words": sorted({w for w in cw if w not in pool})})
    scores = [r[2] for r in rows]
    claims = [c for s in sp["scenes"] for c in s["claims"] if c["support"] in ("verbatim", "paraphrase")]
    csup = []
    for s in sp["scenes"]:
        for c in s["claims"]:
            if c["support"] == "inference":
                continue
            pool = set(content_words(" ".join(block_text(art, r) for r in c.get("refs", []))))
            cw = content_words(c["text"])
            csup.append(sum(1 for w in cw if w in pool) / len(cw) if cw else 1.0)
    vo = " ".join(s["voiceover"] for s in sp["scenes"])
    sl = [len(x.split()) for x in sentences(vo)]
    total = sum(s["duration_sec"] for s in sp["scenes"])
    ost = [len(s["visual"].get("on_screen_text", "").split()) for s in sp["scenes"]]
    first = sentences(sp["scenes"][0]["voiceover"])[0]
    out = {
        "grounding_mean": round(statistics.mean(scores), 3), "grounding_min": min(scores),
        "sentences": len(scores), "sentences_below_0.6": len(low), "low_grounding": low,
        "claim_support_mean": round(statistics.mean(csup), 3) if csup else None,
        "claims_below_0.8": sum(1 for x in csup if x < 0.8),
        "verbatim_share": round(sum(1 for s in sp["scenes"] for c in s["claims"] if c["support"] == "verbatim") / max(1, sum(len(s["claims"]) for s in sp["scenes"])), 2),
        "vo_wpm_on_timeline": round(len(vo.split()) / (total / 60)),
        "avg_sentence_words": round(statistics.mean(sl), 1),
        "pct_sentences_12_or_less": round(100 * sum(1 for n in sl if n <= 12) / len(sl)),
        "scene_changes_per_min": round(len(sp["scenes"]) / (total / 60), 1),
        "hook_first_sentence_words": len(first.split()),
        "max_on_screen_words": max(ost),
        "flags_by_type": {t: sum(1 for f in sp["flags"] if f["type"] == t) for t in sorted({f["type"] for f in sp["flags"]})},
    }
    return out


def main(argv):
    from . import extract
    slug, art_path = argv[0], argv[1]
    root = pathlib.Path(__file__).resolve().parent.parent
    sp = json.load(open(root / "samples" / slug / "screenplay.json"))
    print(json.dumps(evaluate(sp, extract.load(art_path)), indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
