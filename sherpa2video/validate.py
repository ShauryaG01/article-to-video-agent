"""Deterministic faithfulness + pacing checks. No LLM involved, so the agent cannot talk its way past them.

Severity: ERROR blocks the run (one repair round is attempted), WARN is surfaced in the report.
"""
from __future__ import annotations
import re
from .extract import Article
from .schema import check_screenplay_shape, check_storyboard_shape

WPS = 2.5            # narration speed for video VO: 150 words/min
NUMBER_WORDS = {"one","two","three","four","five","six","seven","eight","nine","ten","fifteen","twenty","thirty","forty","fifty","eighty","hundred","thousand","million","quadrillion","first","second","third"}
DIGIT_WORDS = {'1':'one','2':'two','3':'three','4':'four','5':'five','6':'six','7':'seven','8':'eight','9':'nine'}
STOP_CAPS = {"I","A","The","And","But","So","Then","If","In","It","Its","That","This","They","You","Your","Now","Next","What","When","Why","How","Who","Open","Read","Pick","Start","Put","Make","Leave","Keep","Try","Sherpa","Pocket","FM","Episode","Gold","One","Two","Three","Four","Five","Six","Each","Every","Before","After","Not","No","Yes","On","At","For","To","Of","Is","Are","Was","We","Our","He","She","His","Her","Listen","Count","Let","Meet","Here","There","Day","Still","Only","Same","Never","Once","Then","Do","Does","Did","Think","By","With","Without","Because","Some","Most","Any","All","Even","Look","Good","Bad","Great","Ten","Today"}


def norm(t: str) -> str:
    t = t.lower().replace("’", "'").replace("“", '"').replace("”", '"').replace("…", "...")
    return re.sub(r"[^a-z0-9' ]+", " ", t).replace("  ", " ").strip()


def norm_ws(t: str) -> str:
    return re.sub(r"\s+", " ", norm(t))


def numbers_in(text: str) -> list[str]:
    return re.findall(r"\d[\d,\.]*\d|\d", text)


def validate_screenplay(sp: dict, art: Article) -> tuple[list[str], list[str], dict]:
    errors = check_screenplay_shape(sp)
    warns: list[str] = []
    if errors:
        return errors, warns, {}
    ids = art.block_ids() | {f"IS{i+1}" for i in range(len(art.in_short))}
    src = norm_ws(art.full_text())
    src_nums = set(n.replace(",", "") for n in numbers_in(art.full_text()))
    src_tokens = set(src.split())
    scenes = sp["scenes"]

    total = sum(s["duration_sec"] for s in scenes)
    if not 180 <= total <= 240:
        errors.append(f"total runtime {total}s is outside 180-240s")
    if sp.get("target_runtime_sec") and abs(total - sp["target_runtime_sec"]) > 5:
        warns.append(f"target_runtime_sec {sp['target_runtime_sec']} != sum of scenes {total}")
    t = 0
    for s in scenes:
        if s["start_sec"] != t:
            errors.append(f"scene {s['n']}: start_sec {s['start_sec']} should be {t} (scenes must be contiguous)")
        t = s["start_sec"] + s["duration_sec"]

    covered_is: set[str] = set()
    vo_words_total = 0
    for s in scenes:
        n = s["n"]
        vo = s["voiceover"]
        words = len(vo.split())
        vo_words_total += words
        need = words / WPS
        if need > s["duration_sec"] * 1.08:
            errors.append(f"scene {n}: voiceover needs ~{need:.0f}s at 150 wpm but scene is {s['duration_sec']}s")
        elif need < s["duration_sec"] * 0.45:
            warns.append(f"scene {n}: voiceover fills only ~{need:.0f}s of {s['duration_sec']}s (dead air?)")
        if not s["source_refs"]:
            errors.append(f"scene {n}: no source_refs")
        for r in s["source_refs"] + [r for c in s["claims"] for r in c.get("refs", [])]:
            if r not in ids:
                errors.append(f"scene {n}: unknown ref {r}")
            if r.startswith("IS"):
                covered_is.add(r)
        if not s["bgm"]:
            warns.append(f"scene {n}: empty bgm")
        # numbers must come from the article
        for num in numbers_in(vo):
            if num.replace(",", "") not in src_nums:
                errors.append(f"scene {n}: number '{num}' in voiceover not found in article")
        # quoted material must be verbatim
        for q in re.findall(r'["“]([^"”]{12,})["”]', vo):
            if norm_ws(q) not in src:
                errors.append(f"scene {n}: quoted text not verbatim in article: \"{q[:60]}\"")
        # unknown capitalised terms (possible invented names)
        for m in re.finditer(r"(?<![.!?]\s)(?<!^)\b([A-Z][a-z]{2,})\b", vo):
            w = m.group(1)
            if w not in STOP_CAPS and w.lower() not in src_tokens and not any(t.startswith(w.lower() + "'") for t in src_tokens):
                warns.append(f"scene {n}: name-like word '{w}' not found in article")
        # claims discipline
        for c in s["claims"]:
            if c.get("support") not in ("verbatim", "paraphrase", "inference"):
                errors.append(f"scene {n}: claim has bad support type")
            if c.get("support") == "inference":
                if not any(sp_f for sp_f in sp["flags"] if set(sp_f.get("refs", [])) & set(c.get("refs", []))):
                    errors.append(f"scene {n}: inference claim not flagged: {c['text'][:60]}")
            if c.get("support") == "verbatim" and norm_ws(c["text"]) not in src:
                errors.append(f"scene {n}: claim marked verbatim but not in article: {c['text'][:60]}")
        # visuals must not introduce factual text that is not in the article
        ost = s["visual"].get("on_screen_text", "")
        ost = re.sub(r"(^|\|)\s*\d\s+(?=[A-Z])", r"\1 ", ost)  # "1 Language | 2 Idea" list markers are not claims
        for num in numbers_in(ost):
            word = DIGIT_WORDS.get(num)
            if num.replace(",", "") not in src_nums and not (word and word in src_tokens):
                errors.append(f"scene {n}: on-screen number '{num}' not found in article")

    missing_is = [f"IS{i+1}" for i in range(len(art.in_short)) if f"IS{i+1}" not in covered_is]
    if missing_is:
        warns.append(f"'In short' bullets not referenced by any scene: {missing_is} (ok only if listed in flags as omitted)")
        omitted = " ".join(f.get("note", "") + " ".join(f.get("refs", [])) for f in sp["flags"] if f["type"] == "omitted")
        for m_ in missing_is:
            if m_ not in omitted:
                errors.append(f"{m_} neither covered nor flagged as omitted")
    stats = {"runtime_sec": total, "scenes": len(scenes), "vo_words": vo_words_total,
             "vo_wpm": round(vo_words_total / (total / 60)) if total else 0,
             "flags": len(sp["flags"]), "in_short_covered": f"{len(art.in_short) - len(missing_is)}/{len(art.in_short)}"}
    return errors, warns, stats


def validate_storyboard(sb: dict, sp: dict) -> tuple[list[str], list[str]]:
    errors = check_storyboard_shape(sb)
    warns: list[str] = []
    if errors:
        return errors, warns
    by_scene = {s["n"]: s for s in sp["scenes"]}
    for f in sb["frames"]:
        s = by_scene.get(f["scene"])
        if not s:
            errors.append(f"frame {f['shot']}: scene {f['scene']} does not exist")
            continue
        lo, hi = s["start_sec"], s["start_sec"] + s["duration_sec"]
        if f["start_sec"] < lo - 0.01 or f["end_sec"] > hi + 0.01:
            errors.append(f"frame {f['shot']}: times {f['start_sec']}-{f['end_sec']} outside scene {f['scene']} ({lo}-{hi})")
        if f["voiceover_excerpt"] and norm_ws(f["voiceover_excerpt"]) not in norm_ws(s["voiceover"]):
            errors.append(f"frame {f['shot']}: voiceover_excerpt is not part of scene {f['scene']} voiceover")
    for n, s in by_scene.items():
        fr = [f for f in sb["frames"] if f["scene"] == n]
        if not fr:
            errors.append(f"scene {n} has no frames")
            continue
        if abs(min(f["start_sec"] for f in fr) - s["start_sec"]) > 0.6 or abs(max(f["end_sec"] for f in fr) - (s["start_sec"] + s["duration_sec"])) > 0.6:
            warns.append(f"scene {n}: frames do not cover the whole scene")
    return errors, warns
