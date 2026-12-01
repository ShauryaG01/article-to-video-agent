"""Growth brief: what the video is FOR, decided before the screenplay is written, and checked by code.

A video that explains an article is top of funnel. A Sherpa video should move one writer one step: start a series, publish, fix an
opening, apply for Gold. The brief names that step, the segment, the metric, three hook variants to test, and what we do not know.
The code checks that the action and every hook line come from the article, and that the plan says what is unmeasured.
"""
from __future__ import annotations
import re
from .extract import Article
from .validate import norm_ws, numbers_in

STAGES = {"activate", "publish_quality", "grow", "earn"}
HOOK_TYPES = {"story", "stat", "mistake", "question", "process"}
GROWTH_SHAPE = """Return ONLY JSON:
{"target_segment": str, "funnel_stage": "activate|publish_quality|grow|earn",
 "desired_action": {"text": str, "source_refs": [block ids], "cta_line": str (verbatim from the article)},
 "primary_metric": {"name": str, "definition": str, "window_days": int, "unit": str},
 "guardrail_metric": {"name": str, "why": str},
 "hook_variants": [{"id": "A|B|C", "type": "story|stat|mistake|question|process", "line": str (verbatim from the article), "source_refs": [...], "hypothesis": str}],
 "creative_direction": {"default_hook": "A|B|C", "why": str, "ending": str},
 "feedback_loop": [{"signal": str, "change": str}],
 "assumptions": [str]  # what you cannot know without Sherpa's product data. Must not be empty.
}"""


def check_growth(gb: dict, art: Article) -> tuple[list[str], list[str]]:
    errors, warns = [], []
    for k in ("target_segment", "funnel_stage", "desired_action", "primary_metric", "guardrail_metric", "hook_variants", "creative_direction", "feedback_loop", "assumptions"):
        if k not in gb:
            errors.append(f"growth brief: missing '{k}'")
    if errors:
        return errors, warns
    ids = art.block_ids() | {f"IS{i + 1}" for i in range(len(art.in_short))}
    src = norm_ws(art.full_text())
    src_nums = {n.replace(",", "") for n in numbers_in(art.full_text())}
    if gb["funnel_stage"] not in STAGES:
        errors.append(f"funnel_stage must be one of {sorted(STAGES)}")
    da = gb["desired_action"]
    for r in da.get("source_refs", []):
        if r not in ids:
            errors.append(f"desired_action cites unknown block {r}")
    if not da.get("source_refs"):
        errors.append("desired_action must cite the article block that asks for it")
    if norm_ws(da.get("cta_line", "")) not in src or not da.get("cta_line"):
        errors.append("cta_line is not a verbatim part of the article")
    hv = gb["hook_variants"]
    if len(hv) < 3 or len({h["type"] for h in hv}) < 3:
        errors.append("need at least 3 hook variants of 3 different types")
    for h in hv:
        if h["type"] not in HOOK_TYPES:
            errors.append(f"hook {h['id']}: unknown type {h['type']}")
        if norm_ws(h["line"]) not in src:
            errors.append(f"hook {h['id']}: line is not a verbatim part of the article")
        for r in h.get("source_refs", []):
            if r not in ids:
                errors.append(f"hook {h['id']}: unknown block {r}")
        if not h.get("hypothesis"):
            errors.append(f"hook {h['id']}: state what you expect it to change")
    for text in [gb["primary_metric"].get("definition", ""), gb["guardrail_metric"].get("why", ""), gb["creative_direction"].get("why", "")]:
        bad = [n for n in numbers_in(text) if n.replace(",", "") not in src_nums]
        if bad:
            warns.append(f"number(s) {bad} in the plan are not from the article (fine only if labelled as a target or assumption)")
    if not gb["assumptions"]:
        errors.append("assumptions is empty: a plan with no stated unknowns is claiming data it does not have")
    if gb["creative_direction"].get("default_hook") not in {h["id"] for h in hv}:
        errors.append("creative_direction.default_hook is not one of the variants")
    return errors, warns


def cta_in_screenplay(gb: dict, sp: dict) -> float:
    """Share of the CTA's content words that the final two scenes actually say."""
    words = {w for w in re.findall(r"[a-z']+", gb["desired_action"]["cta_line"].lower()) if len(w) > 3}
    tail = " ".join(s["voiceover"] for s in sp["scenes"][-2:]).lower()
    return round(sum(1 for w in words if w in tail) / max(1, len(words)), 2)


def brief_md(gb: dict, cta_cover: float | None = None) -> str:
    L = [f"# Growth brief", "", f"**Who:** {gb['target_segment']}", f"**Funnel stage:** {gb['funnel_stage']}",
         f"**Next action the video must drive:** {gb['desired_action']['text']} (cites {', '.join(gb['desired_action']['source_refs'])})",
         f"**CTA line (verbatim from the article):** \"{gb['desired_action']['cta_line']}\""]
    if cta_cover is not None:
        L.append(f"**Does the ending say it?** {int(cta_cover * 100)}% of the CTA's key words appear in the last two scenes.")
    pm, gm = gb["primary_metric"], gb["guardrail_metric"]
    L += ["", f"**Success metric:** {pm['name']}. {pm['definition']} (window {pm['window_days']} days, per {pm['unit']})", f"**Guardrail:** {gm['name']}. {gm['why']}", "", "## Hook variants to test (same body, only the first 15 seconds change)"]
    for h in gb["hook_variants"]:
        L.append(f"- **{h['id']} ({h['type']})** \"{h['line']}\" [{', '.join(h['source_refs'])}]. Expect: {h['hypothesis']}")
    cd = gb["creative_direction"]
    L += ["", f"**Default:** {cd['default_hook']}. {cd['why']}", f"**Ending:** {cd['ending']}", "", "## How it improves"]
    L += [f"- If {f['signal']}: {f['change']}" for f in gb["feedback_loop"]]
    L += ["", "## What we do not know"] + [f"- {a}" for a in gb["assumptions"]]
    return "\n".join(L) + "\n"
