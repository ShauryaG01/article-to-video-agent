"""Deterministic editorial mechanics and validated-stage checkpoints."""
from __future__ import annotations
import copy, hashlib, json, pathlib, re
from . import creative

def clean_refs(refs, article):
    """Only normalize formatting of existing IDs; never invent evidence."""
    if not isinstance(refs,list): return refs
    lookup={x.casefold():x for x in creative.ids(article)}
    return [lookup.get(r.strip().strip("[]").strip().casefold(),r) if isinstance(r,str) else r for r in refs]

def normalize_scores(scores):
    if not isinstance(scores,dict): return scores
    return {k:int(float(v)) if (type(v) is float and v.is_integer()) or (isinstance(v,str) and re.fullmatch(r"[1-5](?:\.0+)?",v.strip())) else v for k,v in scores.items()}

def retime(sp):
    """Estimate contiguous scene times from narration, without padding short scripts."""
    if not isinstance(sp,dict) or not isinstance(sp.get("scenes"),list) or not sp["scenes"]: return sp
    if any(not isinstance(s,dict) or not isinstance(s.get("voiceover"),str) for s in sp["scenes"]):return sp
    counts=[len(s["voiceover"].split()) for s in sp["scenes"]]
    total=sum(counts)
    if not total or min(counts)==0:return sp
    low=max(180,(total*60+144)//145); high=min(240,total*60//125)
    if low>high:return sp
    target=max(low,min(high,round(total*60/135)))
    p=copy.deepcopy(sp);prev=0;cum=0
    for n,(s,w) in enumerate(zip(p["scenes"],counts),1):
        cum+=w;end=round(target*cum/total)
        s.update(n=n,start_sec=prev,duration_sec=end-prev);prev=end
    p["target_runtime_sec"]=target
    return p

def board_word_ranges(sb,sp):
    """Derive exact narration and timings from cumulative word offsets."""
    if not isinstance(sb,dict) or not isinstance(sb.get("frames"),list):return sb
    if not any(isinstance(f,dict) and "word_end" in f for f in sb["frames"]):return sb
    if not all(isinstance(f,dict) and type(f.get("word_end")) is int for f in sb["frames"]):
        raise ValueError("all editorial shots must supply integer word_end")
    result=copy.deepcopy(sb);frames=result["frames"];by={s["n"]:s for s in sp["scenes"]}
    if any(f.get("scene") not in by for f in frames):raise ValueError("shot references unknown scene")
    if [f["scene"] for f in frames]!=sorted(f["scene"] for f in frames):raise ValueError("shots must be in scene order")
    for n,s in by.items():
        fs=[f for f in frames if f["scene"]==n];tokens=s["voiceover"].split()
        if not fs or not tokens:raise ValueError(f"scene {n}: missing shots or narration")
        prev=0
        for i,f in enumerate(fs,1):
            end=f["word_end"]
            if not prev<end<=len(tokens):raise ValueError(f"scene {n} shot {i}: word_end {end} not in ({prev}, {len(tokens)}]")
            f.update(shot=f"{n}.{i}",start_sec=round(s["start_sec"]+s["duration_sec"]*prev/len(tokens),3),end_sec=round(s["start_sec"]+s["duration_sec"]*end/len(tokens),3),voiceover_excerpt=" ".join(tokens[prev:end]))
            prev=end
        if prev!=len(tokens):raise ValueError(f"scene {n}: last word_end {prev} must equal {len(tokens)}")
    return result

def source_version():
    root=pathlib.Path(__file__).resolve().parent
    h=hashlib.sha256()
    for f in sorted(root.glob("*.py")):
        h.update(f.name.encode());h.update(f.read_bytes())
    return h.hexdigest()

class Checkpoints:
    """Save validated stages only. Reuse requires identical code, inputs and model."""
    def __init__(self,folder,resume=False):
        self.folder=pathlib.Path(folder)/".editorial_checkpoints"
        self.folder.mkdir(parents=True,exist_ok=True)
        self.resume=resume;self.version=source_version();self.keys={}
    def begin(self,stage,provider,model,system,user):
        key=hashlib.sha256(json.dumps([self.version,provider,model,system,user],ensure_ascii=False).encode()).hexdigest()
        self.keys[stage]=key
        f=self.folder/(stage+".json")
        if self.resume and f.exists():
            try:
                data=json.loads(f.read_text(encoding="utf8"))
                if data["key"]==key:return data["value"]
            except (OSError,ValueError,KeyError,TypeError):pass
        return None
    def accept(self,stage,value):
        if stage not in self.keys:return
        f=self.folder/(stage+".json");tmp=f.with_suffix(".tmp")
        tmp.write_text(json.dumps({"key":self.keys[stage],"value":value},ensure_ascii=False),encoding="utf8")
        tmp.replace(f)
    def discard(self,stage):
        (self.folder/(stage+".json")).unlink(missing_ok=True)
