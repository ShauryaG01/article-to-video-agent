"""End-to-end: URL -> extract -> screenplay -> validate (+1 repair) -> storyboard -> validate -> files."""
from __future__ import annotations
import argparse, json, pathlib, re, sys
from dataclasses import asdict
from . import extract, llm, render, schema, growth, creative, editorial, contracts
from .validate import validate_screenplay, validate_storyboard

ROOT = pathlib.Path(__file__).resolve().parent.parent


def slug_of(url: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"\.html?$", "", url.rstrip("/").split("/")[-1].lower())).strip("-")


def read_prompt(name):
    return (ROOT / "prompts" / name).read_text()


def run(url, out, provider, model, style_path=None, replay_dir=None, max_repairs=1,
        creative_mode=False, review_provider=None, review_model=None, editorial_mode=False):
    if editorial_mode and not creative_mode:
        raise ValueError('Editorial mode requires creative mode')
    if creative_mode and provider == 'replay':
        raise ValueError('Creative mode needs a live or stubbed provider; use ordinary replay for existing V1 samples.')
    if creative_mode and review_provider and review_provider != provider and not review_model:
        raise ValueError('Specify --review-model when changing the review provider.')
    art = extract.load(url)
    slug = slug_of(url)
    d = pathlib.Path(out) / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "article.json").write_text(json.dumps(asdict(art), indent=2, ensure_ascii=False))
    plan = None
    content = None
    review_state = None
    rp_provider = review_provider or provider
    model = model or __import__("os").environ.get("S2V_MODEL")
    rp_model = review_model or model
    if creative_mode:
        review_state = {"status": "in_progress_not_approved", "source_sha256": creative.fingerprint(art),
                        "generator": {"provider": provider, "model": model},
                        "reviewer": {"provider": rp_provider, "model": rp_model},
                        "independence": "different configured provider/model" if (rp_provider, rp_model) != (provider, model) else "same configured model; separate review call",
                        "screenplay_reviews": [], "storyboard_reviews": [],
                        "human_approval": False, "editorial_mode": editorial_mode,
                        "review_independence": "cross_provider" if rp_provider != provider else ("same_provider_different_model" if rp_model != model else "self_review"),
                        "scope": "screenplay_and_storyboard_only"}
        creative.write_json(d / "creative_review.json", review_state)

    def save_review(status, errors):
        if review_state is not None:
            review_state.update(status=status, errors=errors)
            creative.write_json(d / "creative_review.json", review_state)
            if editorial_mode:
                creative.write_json(d / "package_status.json", {"status":status,"human_approval":False,"review_independence":review_state["review_independence"],"scope":"screenplay_and_storyboard_only","errors":errors,"quality_scores":{stage:[r["quality_score"] for r in review_state[stage+"_reviews"]] for stage in ("screenplay","storyboard")}})

    def semantic(candidate, stage, screenplay=None):
        if not creative_mode:
            return []
        report, problems = creative.review(llm, rp_provider, rp_model, art, gb, plan, candidate, stage, screenplay, content=content if editorial_mode else None)
        if editorial_mode:
            problems += editorial.quality_errors(report, content)
        review_state[stage + "_reviews"].append({"report": report, "errors": problems, "quality_score": editorial.quality_score(report) if editorial_mode else None})
        creative.write_json(d / "creative_review.json", review_state)
        return problems

    style = ""
    if style_path and pathlib.Path(style_path).exists():
        style = "\n\nSTYLE PROFILE (from reference videos):\n" + pathlib.Path(style_path).read_text()

    # step 0: decide what the video is for (growth brief), checked against the article
    rg = f"{replay_dir}/{slug}/growth_brief.json" if replay_dir and (pathlib.Path(replay_dir) / slug / "growth_brief.json").exists() else None
    gb, gerr = None, []
    if rg or provider != "replay":
        gb = llm.complete(provider, model, read_prompt("growth_brief_system.md") + "\n" + growth.GROWTH_SHAPE, "ARTICLE:\n\n" + art.to_prompt_text(), rg)
        gerr, gwarn = growth.check_growth(gb, art)
        (d / "growth_brief.json").write_text(json.dumps({"brief": gb, "errors": gerr, "warnings": gwarn}, indent=2, ensure_ascii=False))
        if not gerr:
            style += "\n\nGROWTH BRIEF (write the video to drive this action; end on the CTA; open with the default hook):\n" + json.dumps({k: gb[k] for k in ("target_segment", "funnel_stage", "desired_action", "creative_direction")})
    if creative_mode:
        if gb is None or gerr:
            errors = ["creative mode requires a valid growth brief"] + gerr
            save_review("blocked", errors)
            return art, None, None, errors, [], {}
        if editorial_mode:
            content_input = "ARTICLE:\n" + art.to_prompt_text() + "\nGROWTH BRIEF:\n" + json.dumps(gb, ensure_ascii=False)
            content_system = contracts.attach(editorial.CONTENT_PROMPT, contracts.content(art))
            raw_content = llm.complete(provider, model, content_system, content_input, None)
            content = editorial.canonical_content(raw_content, art)
            ce = editorial.content_errors(content, art)
            if ce and max_repairs:
                raw_content = llm.complete(provider, model, content_system, content_input + "\nREPAIR:\n" + json.dumps({"errors":ce,"previous":content}), None)
                content = editorial.canonical_content(raw_content, art)
                ce = editorial.content_errors(content, art)
            creative.write_json(d / "content_plan.json", {"plan":content,"raw_model_response":raw_content,"errors":ce})
            if ce:
                save_review("blocked", ce)
                return art, None, None, ce, [], {}
        plan_input = creative.planning_input(art, gb, style)
        plan_system = creative.plan_prompt()
        if editorial_mode:
            plan_input += "\nCONTENT LEDGER:\n" + json.dumps(content, ensure_ascii=False) + "\nREFERENCE INTELLIGENCE:\n" + (ROOT / "reference" / "REFERENCE_INTELLIGENCE.md").read_text()
            plan_system = contracts.attach(plan_system + "\n" + editorial.PLAN_EXTENSION, contracts.plan(art,content))
        try:
            plan = llm.complete(provider, model, plan_system, plan_input, None)
            if editorial_mode:
                plan = editorial.canonical_plan(plan)
            perr = creative.plan_errors(plan, art)
            if editorial_mode and not perr:
                perr += editorial.treatment_errors(plan, content)
            if perr and max_repairs:
                plan = llm.complete(provider, model, plan_system, plan_input + "\nREPAIR:\n" + json.dumps({"errors": perr, "previous": plan}), None)
                if editorial_mode:
                    plan = editorial.canonical_plan(plan)
                perr = creative.plan_errors(plan, art)
                if editorial_mode and not perr:
                    perr += editorial.treatment_errors(plan, content)
        except (Exception, SystemExit) as exc:
            perr = ["creative planning unavailable: " + type(exc).__name__]
        creative.write_json(d / "creative_plan.json", {"plan": plan, "errors": perr})
        if perr:
            save_review("blocked", perr)
            return art, None, None, perr, [], {}
        creative.write_json(d / "learning_assessment.json", {"learning_objective": plan["learning_objective"], **plan["assessment"], "status": "proposed; human review required"})
        style += "\n\nCREATIVE DIRECTION (apply within the V1 schema and validated growth brief):\n" + json.dumps(plan, ensure_ascii=False)
    sys_sp = read_prompt("screenplay_system.md") + "\n" + schema.SCREENPLAY_SHAPE
    user = "ARTICLE (ids in [brackets] are what you cite):\n\n" + art.to_prompt_text() + style
    if editorial_mode:
        sys_sp = contracts.attach(sys_sp + "\n" + editorial.SP_EXTENSION, contracts.screenplay(art,content))
        user += "\nCONTENT LEDGER:\n" + json.dumps(content, ensure_ascii=False)
    rp = f"{replay_dir}/{slug}/screenplay.json" if replay_dir else None
    sp = llm.complete(provider, model, sys_sp, user, rp)
    errors, warns, stats = validate_screenplay(sp, art)
    if editorial_mode and not errors:
        errors += editorial.screenplay_errors(sp, content)
    if not errors and creative_mode:
        errors = semantic(sp, "screenplay")
    attempts = 0
    while errors and attempts < max_repairs and provider != "replay":
        attempts += 1
        fix = read_prompt("repair_user.md") + "\n".join(f"- {e}" for e in errors) + "\n\nPREVIOUS JSON:\n" + json.dumps(sp)
        sp = llm.complete(provider, model, sys_sp, user + "\n\n" + fix)
        errors, warns, stats = validate_screenplay(sp, art)
        if editorial_mode and not errors:
            errors += editorial.screenplay_errors(sp, content)
        if not errors and creative_mode:
            errors = semantic(sp, "screenplay")
    (d / "screenplay.json").write_text(json.dumps(sp, indent=2, ensure_ascii=False))
    (d / "screenplay.md").write_text(render.screenplay_md(sp, art, errors, warns, stats))
    (d / "checks.json").write_text(json.dumps({"errors": errors, "warnings": warns, "stats": stats, "repair_rounds": attempts}, indent=2))

    if gb is not None and not gerr:
        (d / "growth_brief.md").write_text(growth.brief_md(gb, growth.cta_in_screenplay(gb, sp)))
    sb = None
    if not errors:
        sys_sb = read_prompt("storyboard_system.md") + "\n" + schema.STORYBOARD_SHAPE
        sb_user = "SCREENPLAY JSON:\n" + json.dumps(sp)
        if creative_mode:
            sb_user += "\nCREATIVE DIRECTION:\n" + json.dumps(plan, ensure_ascii=False)
            sys_sb += "\nFollow the selected creative treatment and controls. Prefer straight cuts; distinguish shots from within-shot beats; preserve actual VO excerpts and article facts. The selected shot range is a starting hypothesis, not a hard constraint; hold for legibility."
        if editorial_mode:
            sys_sb = contracts.attach(sys_sb + "\n" + editorial.SB_EXTENSION, contracts.storyboard(sp))
            sb_user += "\nCONTENT LEDGER:\n" + json.dumps(content, ensure_ascii=False) + "\nARTICLE:\n" + art.to_prompt_text()
        rp2 = f"{replay_dir}/{slug}/storyboard.json" if replay_dir and (pathlib.Path(replay_dir) / slug / "storyboard.json").exists() else None
        if provider == "replay" and not rp2:
            sb = render.auto_storyboard(sp)
            e2, w2 = validate_storyboard(sb, sp)
            (d / "storyboard.json").write_text(json.dumps(sb, indent=2, ensure_ascii=False))
            (d / "storyboard.md").write_text(render.storyboard_md(sb))
            (d / "storyboard.html").write_text(render.storyboard_html(sb, sp))
        if provider != "replay" or rp2:
            sb = llm.complete(provider, model, sys_sb, sb_user, rp2)
            e2, w2 = validate_storyboard(sb, sp)
            if creative_mode and not e2:
                e2 = creative.storyboard_timing_errors(sb)
                if editorial_mode and not e2:
                    e2 += editorial.storyboard_errors(sb, sp, plan)
                if not e2:
                    e2 = semantic(sb, "storyboard", sp)
            if e2 and provider != "replay" and (not creative_mode or max_repairs):
                sb = llm.complete(provider, model, sys_sb, sb_user + "\n\n" + read_prompt("repair_user.md") + "\n".join(e2) + "\n\nPREVIOUS JSON:\n" + json.dumps(sb))
                e2, w2 = validate_storyboard(sb, sp)
                if creative_mode and not e2:
                    e2 = creative.storyboard_timing_errors(sb)
                    if editorial_mode and not e2:
                        e2 += editorial.storyboard_errors(sb, sp, plan)
                    if not e2:
                        e2 = semantic(sb, "storyboard", sp)
            (d / "storyboard.json").write_text(json.dumps(sb, indent=2, ensure_ascii=False))
            (d / "storyboard.md").write_text(render.storyboard_md(sb))
            (d / "storyboard.html").write_text(render.storyboard_html(sb, sp))
            if e2:
                (d / "storyboard_errors.txt").write_text("\n".join(e2))
            if creative_mode:
                errors = errors + e2
                warns = warns + w2
                if e2:
                    sb = None
                elif (d / "storyboard_errors.txt").exists():
                    (d / "storyboard_errors.txt").unlink()
    if creative_mode:
        save_review("blocked" if errors else "pending_human_review", errors)
        if editorial_mode and not errors and sb is not None:
            (d / "editorial_handoff.md").write_text(editorial.handoff_md(content,plan,sp,sb,review_state),encoding="utf8")
    return art, sp, sb, errors, warns, stats


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sherpa2video")
    ap.add_argument("url")
    ap.add_argument("--out", default="out")
    ap.add_argument("--provider", default="anthropic", choices=["anthropic", "openai", "gemini", "openrouter", "replay"])
    ap.add_argument("--model")
    measured = ROOT / "reference" / "style_profile.measured.json"
    ap.add_argument("--style", default=str(measured if measured.exists() else ROOT / "reference" / "style_profile.json"))
    ap.add_argument("--replay-dir", default=str(ROOT / "samples"))
    ap.add_argument("--creative", action="store_true", help="Add creative planning, learning assessment and semantic gates to the V1 pipeline")
    ap.add_argument("--editorial", action="store_true", help="Strict pre-production editorial gates; implies --creative")
    ap.add_argument("--review-provider", choices=["anthropic", "openai", "gemini", "openrouter"])
    ap.add_argument("--review-model")
    a = ap.parse_args(argv)
    a.creative = a.creative or a.editorial
    if a.creative and a.provider == "replay":
        ap.error("--creative cannot be combined with replay")
    if a.creative and a.review_provider and a.review_provider != a.provider and not a.review_model:
        ap.error("--review-model is required with a different review provider")
    art, sp, sb, errors, warns, stats = run(a.url, a.out, a.provider, a.model, a.style, a.replay_dir,
                                           creative_mode=a.creative, review_provider=a.review_provider, review_model=a.review_model, editorial_mode=a.editorial)
    print(json.dumps({"stats": stats, "errors": errors, "warnings": warns}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
