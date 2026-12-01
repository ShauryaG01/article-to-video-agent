"""End-to-end: URL -> extract -> screenplay -> validate (+1 repair) -> storyboard -> validate -> files."""
from __future__ import annotations
import argparse, json, pathlib, re, sys
from dataclasses import asdict
from . import extract, llm, render, schema
from .validate import validate_screenplay, validate_storyboard

ROOT = pathlib.Path(__file__).resolve().parent.parent


def slug_of(url: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"\.html?$", "", url.rstrip("/").split("/")[-1].lower())).strip("-")


def read_prompt(name):
    return (ROOT / "prompts" / name).read_text()


def run(url, out, provider, model, style_path=None, replay_dir=None, max_repairs=1):
    art = extract.load(url)
    slug = slug_of(url)
    d = pathlib.Path(out) / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "article.json").write_text(json.dumps(asdict(art), indent=2, ensure_ascii=False))
    style = ""
    if style_path and pathlib.Path(style_path).exists():
        style = "\n\nSTYLE PROFILE (from reference videos):\n" + pathlib.Path(style_path).read_text()

    sys_sp = read_prompt("screenplay_system.md") + "\n" + schema.SCREENPLAY_SHAPE
    user = "ARTICLE (ids in [brackets] are what you cite):\n\n" + art.to_prompt_text() + style
    rp = f"{replay_dir}/{slug}/screenplay.json" if replay_dir else None
    sp = llm.complete(provider, model, sys_sp, user, rp)
    errors, warns, stats = validate_screenplay(sp, art)
    attempts = 0
    while errors and attempts < max_repairs and provider != "replay":
        attempts += 1
        fix = read_prompt("repair_user.md") + "\n".join(f"- {e}" for e in errors) + "\n\nPREVIOUS JSON:\n" + json.dumps(sp)
        sp = llm.complete(provider, model, sys_sp, user + "\n\n" + fix)
        errors, warns, stats = validate_screenplay(sp, art)
    (d / "screenplay.json").write_text(json.dumps(sp, indent=2, ensure_ascii=False))
    (d / "screenplay.md").write_text(render.screenplay_md(sp, art, errors, warns, stats))
    (d / "checks.json").write_text(json.dumps({"errors": errors, "warnings": warns, "stats": stats, "repair_rounds": attempts}, indent=2))

    sb = None
    if not errors:
        sys_sb = read_prompt("storyboard_system.md") + "\n" + schema.STORYBOARD_SHAPE
        rp2 = f"{replay_dir}/{slug}/storyboard.json" if replay_dir and (pathlib.Path(replay_dir) / slug / "storyboard.json").exists() else None
        if provider == "replay" and not rp2:
            sb = render.auto_storyboard(sp)
            e2, w2 = validate_storyboard(sb, sp)
            (d / "storyboard.json").write_text(json.dumps(sb, indent=2, ensure_ascii=False))
            (d / "storyboard.md").write_text(render.storyboard_md(sb))
            (d / "storyboard.html").write_text(render.storyboard_html(sb, sp))
        if provider != "replay" or rp2:
            sb = llm.complete(provider, model, sys_sb, "SCREENPLAY JSON:\n" + json.dumps(sp), rp2)
            e2, w2 = validate_storyboard(sb, sp)
            if e2 and provider != "replay":
                sb = llm.complete(provider, model, sys_sb, "SCREENPLAY JSON:\n" + json.dumps(sp) + "\n\n" + read_prompt("repair_user.md") + "\n".join(e2) + "\n\nPREVIOUS JSON:\n" + json.dumps(sb))
                e2, w2 = validate_storyboard(sb, sp)
            (d / "storyboard.json").write_text(json.dumps(sb, indent=2, ensure_ascii=False))
            (d / "storyboard.md").write_text(render.storyboard_md(sb))
            (d / "storyboard.html").write_text(render.storyboard_html(sb, sp))
            if e2:
                (d / "storyboard_errors.txt").write_text("\n".join(e2))
    return art, sp, sb, errors, warns, stats


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sherpa2video")
    ap.add_argument("url")
    ap.add_argument("--out", default="out")
    ap.add_argument("--provider", default="anthropic", choices=["anthropic", "openai", "gemini", "replay"])
    ap.add_argument("--model")
    measured = ROOT / "reference" / "style_profile.measured.json"
    ap.add_argument("--style", default=str(measured if measured.exists() else ROOT / "reference" / "style_profile.json"))
    ap.add_argument("--replay-dir", default=str(ROOT / "samples"))
    a = ap.parse_args(argv)
    art, sp, sb, errors, warns, stats = run(a.url, a.out, a.provider, a.model, a.style, a.replay_dir)
    print(json.dumps({"stats": stats, "errors": errors, "warnings": warns}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
