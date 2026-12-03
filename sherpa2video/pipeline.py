"""End-to-end: URL -> extract -> screenplay -> validate (+1 repair) -> storyboard -> validate -> files."""
from __future__ import annotations
import argparse, json, pathlib, re, sys
from dataclasses import asdict
from . import extract, llm, render, schema, growth, creative, editorial, contracts, reliability
from .validate import validate_screenplay, validate_storyboard

ROOT = pathlib.Path(__file__).resolve().parent.parent


def slug_of(url: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"\.html?$", "", url.rstrip("/").split("/")[-1].lower())).strip("-")


def read_prompt(name):
    return (ROOT / "prompts" / name).read_text()


def run(url, out, provider, model, style_path=None, replay_dir=None, max_repairs=1,
        creative_mode=False, review_provider=None, review_model=None, editorial_mode=False, resume=False):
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
    checkpoints = reliability.Checkpoints(d,resume) if editorial_mode else None
    if editorial_mode:
        # Never leave a stale successful handoff alongside an interrupted retry.
        (d / 'editorial_handoff.md').unlink(missing_ok=True)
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

    if editorial_mode:
        save_review("in_progress_not_approved",[])

    provider_failed=False

    def call(stage, provider_, model_, system, user_, replay_path=None, repair=False):
        nonlocal provider_failed
        if checkpoints and not repair:
            cached=checkpoints.begin(stage,provider_,model_,system,user_)
            if cached is not None:return cached
        try:
            result=llm.complete(provider_,model_,system,user_,replay_path)
        except (Exception,SystemExit) as exc:
            if checkpoints:
                status=re.search(r"HTTP \d{3}",str(exc))
                detail=status.group() if status else type(exc).__name__
                provider_failed=True
                save_review("blocked",[stage+": provider unavailable: "+detail])
                raise reliability.ProviderFailure(stage,detail) from None
            raise
        if checkpoints:
            creative.write_json(d / (stage+"_last_response.json"),result)
        return result

    def accept(stage,value):
        if checkpoints:checkpoints.accept(stage,value)

    def semantic(candidate, stage, screenplay=None):
        if not creative_mode:
            return []
        if checkpoints:
            from types import SimpleNamespace
            adapter=SimpleNamespace(complete=lambda p,m,s,u,r=None: call(stage+"_review",p,m,s,u,r))
        else:
            adapter=llm
        report, problems = creative.review(adapter, rp_provider, rp_model, art, gb, plan, candidate, stage, screenplay, content=content if editorial_mode else None)
        if editorial_mode:
            problems += editorial.quality_errors(report, content)
        if not problems:accept(stage+"_review",report)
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
        growth_system=read_prompt("growth_brief_system.md") + "\n" + growth.GROWTH_SHAPE
        if editorial_mode:growth_system=contracts.attach(growth_system,contracts.growth(art))
        growth_user="ARTICLE:\n\n"+art.to_prompt_text()
        gb=call("growth",provider,model,growth_system,growth_user,rg)
        gerr, gwarn = growth.check_growth(gb, art)
        if editorial_mode and gerr and max_repairs:
            gb=call("growth",provider,model,growth_system,growth_user+"\nREPAIR:\n"+json.dumps({"errors":gerr,"previous":gb}),repair=True)
            gerr,gwarn=growth.check_growth(gb,art)
        if not gerr:accept("growth",gb)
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
            raw_content = call("content",provider, model, content_system, content_input, None)
            content = editorial.canonical_content(raw_content, art)
            ce = editorial.content_errors(content, art)
            if ce and max_repairs:
                repair_ids=reliability.content_repair_ids(ce,raw_content)
                if repair_ids:
                    patch_system=contracts.attach(
                        "CONTENT EDITOR: Repair ONLY the specified ledger items. Preserve each intended claim if supported, use exact source IDs, never invent evidence, and preserve material qualifications. Return precisely one replacement per requested ID.",
                        contracts.content_patch(art,repair_ids))
                    patch_input=content_input+"\nREPAIR ITEMS:\n"+json.dumps({"errors":ce,"items":[r for r in content["items"] if r.get("id") in repair_ids]})
                    patch=call("content",provider,model,patch_system,patch_input,repair=True)
                    merged=reliability.apply_content_patch(raw_content,patch,repair_ids)
                    if merged is None:
                        ce+=["invalid targeted content patch; original valid items preserved"]
                    else:
                        raw_content=merged
                        content=editorial.canonical_content(raw_content,art)
                        ce=editorial.content_errors(content,art)
                else:
                    raw_content = call("content",provider, model, content_system, content_input + "\nREPAIR:\n" + json.dumps({"errors":ce,"previous":content}), None,repair=True)
                    content = editorial.canonical_content(raw_content, art)
                    ce = editorial.content_errors(content, art)
            creative.write_json(d / "content_plan.json", {"plan":content,"raw_model_response":raw_content,"errors":ce})
            if ce:
                save_review("blocked", ce)
                return art, None, None, ce, [], {}
            accept("content",raw_content)
        plan_input = creative.planning_input(art, gb, style)
        plan_system = creative.plan_prompt()
        if editorial_mode:
            plan_input += "\nCONTENT LEDGER:\n" + json.dumps(content, ensure_ascii=False) + "\nREFERENCE INTELLIGENCE:\n" + (ROOT / "reference" / "REFERENCE_INTELLIGENCE.md").read_text()
            plan_system = contracts.attach(read_prompt("editorial_creative_system.md"), contracts.plan(art,content))
        try:
            plan = call("plan",provider, model, plan_system, plan_input, None)
            if editorial_mode:
                plan = editorial.canonical_plan(plan)
            perr = creative.plan_errors(plan, art)
            if editorial_mode and isinstance(plan,dict) and isinstance(plan.get("treatments"),list) and len(plan["treatments"])==3 and all(isinstance(t,dict) for t in plan["treatments"]) and isinstance(plan.get("controls"),dict) and type(plan.get("selected_index")) is int:
                perr += editorial.treatment_errors(plan, content)
            if perr and max_repairs:
                if editorial_mode and reliability.selection_repair_possible(plan,perr):
                    detail_system=contracts.attach(
                        "CREATIVE DIRECTOR: Develop ONLY the Python-selected treatment. Do not change the shortlist, scores or hard gates. Supply the selection rationale, reasons the other two lose, learning assessment, narrative beats and specific controls. State unknowns. Use exactly the requested fields and do not leave rationale empty.",
                        contracts.selected_plan_details(art,content))
                    detail_input=plan_input+"\nFIXED SHORTLIST AND WINNER:\n"+json.dumps({"treatments":plan["treatments"],"selected_index":plan["computed_selected_index"],"errors":perr})
                    details=call("plan",provider,model,detail_system,detail_input,repair=True)
                    plan=reliability.merge_selected_details(plan,details)
                else:
                    plan = call("plan",provider, model, plan_system, plan_input + "\nREPAIR:\n" + json.dumps({"errors": perr, "previous": plan}), None,repair=True)
                if editorial_mode:
                    plan = editorial.canonical_plan(plan)
                perr = creative.plan_errors(plan, art)
                if editorial_mode and not perr:
                    perr += editorial.treatment_errors(plan, content)
        except (Exception, SystemExit) as exc:
            perr = [str(exc) if isinstance(exc,reliability.ProviderFailure) else "creative planning unavailable: " + type(exc).__name__]
        creative.write_json(d / "creative_plan.json", {"plan": plan, "errors": perr})
        if perr:
            save_review("blocked", perr)
            return art, None, None, perr, [], {}
        accept("plan",plan)
        creative.write_json(d / "learning_assessment.json", {"learning_objective": plan["learning_objective"], **plan["assessment"], "status": "proposed; human review required"})
        style += "\n\nCREATIVE DIRECTION (apply within the V1 schema and validated growth brief):\n" + json.dumps(plan, ensure_ascii=False)
    sys_sp = read_prompt("screenplay_system.md") + "\n" + schema.SCREENPLAY_SHAPE
    user = "ARTICLE (ids in [brackets] are what you cite):\n\n" + art.to_prompt_text() + style
    if editorial_mode:
        sys_sp = contracts.attach(read_prompt("editorial_screenplay_system.md"), contracts.screenplay(art,content))
        user += "\nCONTENT LEDGER:\n" + json.dumps(content, ensure_ascii=False)
    rp = f"{replay_dir}/{slug}/screenplay.json" if replay_dir else None
    sp = call("screenplay",provider, model, sys_sp, user, rp)
    if editorial_mode:sp=reliability.retime(sp)
    errors, warns, stats = validate_screenplay(sp, art)
    if editorial_mode and not errors:
        errors += editorial.screenplay_errors(sp, content)
    if not errors:
        accept("screenplay",sp)
    if not errors and creative_mode:
        errors = semantic(sp, "screenplay")
    attempts = 0
    while errors and attempts < max_repairs and provider != "replay" and not provider_failed:
        attempts += 1
        fix = read_prompt("repair_user.md") + "\n".join(f"- {e}" for e in errors) + "\n\nPREVIOUS JSON:\n" + json.dumps(sp)
        sp = call("screenplay",provider, model, sys_sp, user + "\n\n" + fix,repair=True)
        if editorial_mode:sp=reliability.retime(sp)
        errors, warns, stats = validate_screenplay(sp, art)
        if editorial_mode and not errors:
            errors += editorial.screenplay_errors(sp, content)
        if not errors:accept("screenplay",sp)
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
            sys_sb = contracts.attach(read_prompt("editorial_storyboard_system.md"), contracts.storyboard(sp))
            word_map={str(s["n"]):{"word_count":len(s["voiceover"].split()),"words":" ".join(f"{i}:{w}" for i,w in enumerate(s["voiceover"].split(),1))} for s in sp["scenes"]}
            sb_user += "\nSCENE WORD OFFSETS:\n"+json.dumps(word_map,ensure_ascii=False)
            sb_user += "\nCONTENT LEDGER:\n" + json.dumps(content, ensure_ascii=False) + "\nARTICLE:\n" + art.to_prompt_text()
        rp2 = f"{replay_dir}/{slug}/storyboard.json" if replay_dir and (pathlib.Path(replay_dir) / slug / "storyboard.json").exists() else None
        if provider == "replay" and not rp2:
            sb = render.auto_storyboard(sp)
            e2, w2 = validate_storyboard(sb, sp)
            (d / "storyboard.json").write_text(json.dumps(sb, indent=2, ensure_ascii=False))
            (d / "storyboard.md").write_text(render.storyboard_md(sb))
            (d / "storyboard.html").write_text(render.storyboard_html(sb, sp))
        if provider != "replay" or rp2:
            sb = call("storyboard",provider, model, sys_sb, sb_user, rp2)
            def check_board(candidate):
                if editorial_mode:
                    try:candidate=reliability.board_word_ranges(candidate,sp)
                    except ValueError as exc:return candidate,[str(exc)],[]
                errs,warnings=validate_storyboard(candidate,sp)
                return candidate,errs,warnings
            sb,e2,w2=check_board(sb)
            if creative_mode and not e2:
                e2 = creative.storyboard_timing_errors(sb)
                if editorial_mode and not e2:
                    e2 += editorial.storyboard_errors(sb, sp, plan)
                if not e2:
                    accept("storyboard",sb)
                    e2 = semantic(sb, "storyboard", sp)
            if e2 and provider != "replay" and (not creative_mode or max_repairs) and not provider_failed:
                sb = call("storyboard",provider, model, sys_sb, sb_user + "\n\n" + read_prompt("repair_user.md") + "\n".join(e2) + "\n\nPREVIOUS JSON:\n" + json.dumps(sb),repair=True)
                sb,e2,w2=check_board(sb)
                if creative_mode and not e2:
                    e2 = creative.storyboard_timing_errors(sb)
                    if editorial_mode and not e2:
                        e2 += editorial.storyboard_errors(sb, sp, plan)
                    if not e2:
                        accept("storyboard",sb)
                        e2 = semantic(sb, "storyboard", sp)
            (d / "storyboard.json").write_text(json.dumps(sb, indent=2, ensure_ascii=False))
            if not e2 or not editorial_mode:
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
    ap.add_argument("--resume",action="store_true",help="Reuse validated editorial checkpoints only when inputs and code match")
    a = ap.parse_args(argv)
    a.creative = a.creative or a.editorial
    if a.creative and a.provider == "replay":
        ap.error("--creative cannot be combined with replay")
    if a.creative and a.review_provider and a.review_provider != a.provider and not a.review_model:
        ap.error("--review-model is required with a different review provider")
    try:
        art, sp, sb, errors, warns, stats = run(a.url, a.out, a.provider, a.model, a.style, a.replay_dir,
                                               creative_mode=a.creative, review_provider=a.review_provider, review_model=a.review_model, editorial_mode=a.editorial,resume=a.resume)
    except reliability.ProviderFailure as exc:
        print(json.dumps({"stats":{},"errors":[str(exc)],"warnings":[],"status":"blocked"},indent=2))
        return 1
    print(json.dumps({"stats": stats, "errors": errors, "warnings": warns}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
