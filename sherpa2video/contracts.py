"""Explicit JSON contracts for editorial calls.
The provider constrains syntax; Python and semantic review still check meaning."""
from __future__ import annotations
import json
MARKER="\nRESPONSE_SCHEMA_JSON:\n"
S={"type":"string"}; I={"type":"integer"}; N={"type":"number"}; B={"type":"boolean"}
SCORE={"type":"integer","minimum":1,"maximum":5}
def enum(*values):return {"type":"string","enum":list(values)}
def arr(item,minimum=None,maximum=None):
    d={"type":"array","items":item}
    if minimum is not None:d["minItems"]=minimum
    if maximum is not None:d["maxItems"]=maximum
    return d
def obj(**fields):return {"type":"object","properties":fields,"required":list(fields)}
def refs(article):
    from .creative import ids
    return arr(enum(*sorted(ids(article))),1)
def attach(system,schema):return system+MARKER+json.dumps(schema,ensure_ascii=False,separators=(",",":"))
def split(system):
    if MARKER not in system:return system,None
    text,shape=system.rsplit(MARKER,1)
    return text,json.loads(shape)
def growth(article):
    from .growth import STAGES,HOOK_TYPES
    r=refs(article)
    return obj(target_segment=S,funnel_stage=enum(*sorted(STAGES)),desired_action=obj(text=S,source_refs=r,cta_line=S),primary_metric=obj(name=S,definition=S,window_days=I,unit=S),guardrail_metric=obj(name=S,why=S),hook_variants=arr(obj(id=enum("A","B","C"),type=enum(*sorted(HOOK_TYPES)),line=S,source_refs=r,hypothesis=S),3,3),creative_direction=obj(default_hook=enum("A","B","C"),why=S,ending=S),feedback_loop=arr(obj(signal=S,change=S)),assumptions=arr(S,1))
def content(article):
    return obj(learning_objective=S,misconception=S,prerequisites=arr(S),target_runtime_sec=I,word_budget=I,
               items=arr(obj(refs=refs(article),statement=S,priority=enum("must","should","optional"),delivery=enum("vo","visual","both","omit"),rationale=S),1),
               scope_conflict=B,scope_reason=S)
def plan(article,ledger):
    from .creative import FORMATS,REFERENCE_IDS
    from .editorial import WEIGHTS
    scores=obj(**{k:SCORE for k in WEIGHTS});reasons=obj(**{k:S for k in WEIGHTS})
    item=obj(format=enum(*sorted(FORMATS)),hook_strategy=S,teaching_moment=S,visual_proof=S,dependencies=S,risks=S,reference_ids=arr(enum(*sorted(REFERENCE_IDS)),1),why=S,scores=scores,score_rationale=reasons,hard_gate=enum("pass","fail"),gate_reason=S)
    controls=obj(visual_style=S,palette=S,caption_style=S,voice=enum("Charon"),audio_policy=enum("narration_only"),transition=enum("straight_cut"),shot_range_sec=arr(N,2,2),beat_range_sec=arr(N,2,2),hold_exceptions=S,pacing_rationale=S,voice_direction=S,pause_policy=S,sound_rationale=S,visual_continuity=S,accessibility=S,cut_trigger=S)
    return obj(learning_objective=S,assessment=obj(question=S,answer=S,transfer=S,refs=refs(article)),treatments=arr(item,3,3),selected_index=I,rationale=S,rejected=arr(obj(index=I,why=S),2,2),controls=controls,narrative_beats=arr(obj(purpose=S,content_ids=arr(enum(*[i["id"] for i in ledger["items"]])),visual_device=S),1),unknowns=arr(S,1))
def screenplay(article,ledger):
    r=refs(article)
    point=obj(text=S,refs=r)
    visual=obj(description=S,on_screen_text=S,layout=S,intent=S,objects=arr(S,1),state_change=S,reason=S)
    scene=obj(n=I,title=S,start_sec=I,duration_sec=I,voiceover=S,bgm=S,sfx=arr(S),visual=visual,transition_out=S,source_refs=r,
              claims=arr(obj(text=S,refs=r,support=enum("verbatim","paraphrase","inference"))),content_ids=arr(enum(*[i["id"] for i in ledger["items"]])),voice_direction=S)
    return obj(title=S,central_idea=S,audience=S,key_points=arr(point),examples_used=arr(point),target_runtime_sec=I,scenes=arr(scene,1),flags=arr(obj(type=enum("uncertain","omitted","external_context","ambiguous","visual_license"),note=S,refs=r)))
def storyboard(sp):
    frame=obj(scene=I,word_end=I,framing=S,visual=S,motion=S,on_screen_text=S,transition_in=S,palette_note=S,visual_intent=S,objects=arr(S,1),state_before=S,state_after=S,cut_reason=S,asset_type=enum("diagram","illustration","sourced_ui","schematic","quote","text"),asset_evidence=S,hold_reason=S)
    return obj(title=S,frames=arr(frame,1))
def review(article,ledger,expected):
    from .creative import CHECKS
    from .editorial import QUALITY
    issue=obj(severity=enum("block","note"),claim=S,reason=S,fix=S,refs=refs(article))
    must=[i["id"] for i in ledger["items"] if i["priority"]=="must"]
    return obj(checks=obj(**{k:enum("pass","fail") for k in CHECKS}),items=arr(obj(id=enum(*expected),issues=arr(issue)),len(expected),len(expected)),summary=S,quality=obj(**{k:obj(score=SCORE,evidence=S,improvement=S) for k in QUALITY}),coverage=arr(obj(id=enum(*must),status=enum("pass","fail"),evidence=S),len(must),len(must)))

def content_patch(article,repair_ids):
    item=content(article)["properties"]["items"]["items"]
    return obj(patches=arr(obj(id=enum(*repair_ids),item=item),len(repair_ids),len(repair_ids)))

def selected_plan_details(article,ledger):
    fields=dict(plan(article,ledger)["properties"])
    del fields["treatments"]
    del fields["selected_index"]
    return obj(**fields)
