"""Bounded live batch for the assignment. No video, no silent fallback."""
from __future__ import annotations
import json, os, pathlib, sys, time
from unittest.mock import patch
from sherpa2video import pipeline,llm
ROOT=pathlib.Path(__file__).resolve().parent.parent
ARTICLES=[
("holdout","plan-your-story/outline-your-first-10-episodes"),
("holdout","plan-your-story/plan-a-long-series-and-map-your-arcs"),
("development","write-your-episodes/write-an-opening-that-hooks"),
("development","build-characters/villains-and-rivals-listeners-love-to-hate"),
("development","grow-your-audience/how-listeners-find-your-story"),
("development","earn/how-to-apply-for-a-gold-contract"),
("development","getting-started/sherpa-in-five-minutes"),
]
def main():
    out=pathlib.Path(os.environ.get("EDITORIAL_OUT","editorial-batch"))
    out.mkdir(parents=True,exist_ok=True)
    writer_provider=os.environ.get("EDITORIAL_WRITER_PROVIDER","gemini")
    writer=os.environ.get("EDITORIAL_WRITER","gemini-3-flash-preview")
    reviewer=os.environ.get("EDITORIAL_REVIEWER","gemini-3-flash-preview")
    review_provider=os.environ.get("EDITORIAL_REVIEW_PROVIDER","gemini")
    required={"gemini":"GEMINI_API_KEY","openrouter":"OPENROUTER_API_KEY","anthropic":"ANTHROPIC_API_KEY","openai":"OPENAI_API_KEY"}
    for p in {writer_provider,review_provider}:
        if p not in required or not os.environ.get(required[p]):raise SystemExit("Missing supported provider or credential: "+p)
    secrets=[v for k,v in os.environ.items() if k.endswith("_API_KEY") and v]
    def redact(s):
        for secret in secrets:s=s.replace(secret,"[REDACTED]")
        return s
    report={"scope":"screenplay_and_storyboard_only","writer":{"provider":writer_provider,"model":writer},"reviewer":{"provider":review_provider,"model":reviewer},"review_independence":"cross_provider" if review_provider!=writer_provider else ("self_review" if reviewer==writer else "same_provider_different_model"),"calls":[],"articles":[],"model_call_budget":min(60,max(1,int(os.environ.get("EDITORIAL_CALL_BUDGET","20")))),"no_model_fallback":True}
    real=llm.complete
    def save():
        (out/"batch_status.json").write_text(redact(json.dumps(report,indent=2,ensure_ascii=False)),encoding="utf8")
    def tracked(provider,model,system,user,replay_path=None):
        if len(report["calls"])>=report["model_call_budget"]:raise RuntimeError("Batch model-call budget exhausted")
        label=system.split(":",1)[0][:70]
        row={"provider":provider,"model":model,"stage":label,"status":"started"}
        report["calls"].append(row)
        t=time.monotonic();save()
        print("call",len(report["calls"]),provider,model,label,flush=True)
        try:
            r=real(provider,model,system,user,None);row["status"]="returned_json";return r
        except (Exception,SystemExit) as e:
            row.update(status="failed",error=redact(str(e))[:500]);raise
        finally:
            row["elapsed_sec"]=round(time.monotonic()-t,2);save()
    failed_service=False
    with patch.object(llm,"complete",tracked):
        for group,path in ARTICLES[max(0,int(os.environ.get("EDITORIAL_START","0"))):]:
            if failed_service or len(report["calls"])>=report["model_call_budget"]:break
            url="https://sherpa.pocketfm.com/academy/"+path
            row={"group":group,"url":url,"status":"started"}
            report["articles"].append(row);save()
            first=len(report["calls"])
            try:
                _,sp,sb,errs,warns,stats=pipeline.run(url,str(out),writer_provider,writer,str(ROOT/"reference"/"style_profile.measured.json"),replay_dir=None,creative_mode=True,editorial_mode=True,review_provider=review_provider,review_model=reviewer,max_repairs=1)
                row.update(status="pending_human_review" if not errs and sb is not None else "blocked",errors=errs,warnings=warns,stats=stats)
            except (Exception,SystemExit) as e:
                row.update(status="failed",error=redact(str(e))[:800])
            row["model_calls"]=len(report["calls"])-first
            if any(c["status"]=="failed" for c in report["calls"][first:]):
                failed_service=True
                report["stop_reason"]="API/model call failed; stop rather than burn quota or silently switch models."
            print(redact(json.dumps(row,ensure_ascii=False)),flush=True);save()
    report["passed"]=sum(a["status"]=="pending_human_review" for a in report["articles"])
    report["attempted"]=len(report["articles"])
    save()
    print(redact(json.dumps({k:v for k,v in report.items() if k!="calls"},indent=2)),flush=True)
    return 0 if report["passed"]==len(ARTICLES) else 1
if __name__=="__main__":sys.exit(main())
