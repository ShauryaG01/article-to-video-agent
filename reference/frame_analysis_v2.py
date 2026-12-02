"""Measure actual frames only when a public reference can be retrieved.
No log-in workarounds, no cookies. Never include source media in artifacts.
Usage: python reference/frame_analysis_v2.py --output reference-results [--local video.mp4]
"""
import argparse,json,math,pathlib,re,statistics,subprocess,tempfile
REFS=[
("TED-Ed confidence","https://www.youtube.com/watch?v=l_NYrWqUR40"),
("TED-Ed science of spiciness","https://www.youtube.com/watch?v=qD0_yWgifDM"),
("Pixar in a Box character","https://www.youtube.com/watch?v=ngZQUebMSEg"),
("Every Frame a Painting action comedy","https://www.youtube.com/watch?v=Z1PCtIaM_GQ"),
]
def run(cmd,timeout=90):
    return subprocess.run(cmd,capture_output=True,text=True,timeout=timeout)
def measure(file):
    r=run(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,width,height,r_frame_rate","-of","json",str(file)])
    probe=json.loads(r.stdout);duration=float(probe["format"]["duration"])
    v=next(s for s in probe["streams"] if s["codec_type"]=="video")
    # Full stream scene-change detection; a thresholded candidate detector, not human annotation.
    x=run(["ffmpeg","-hide_banner","-i",str(file),"-vf","select='gt(scene,0.30)',showinfo","-an","-f","null","-"])
    if x.returncode: raise RuntimeError(x.stderr[-1500:])
    cuts=[float(z) for z in re.findall(r"pts_time:([0-9.]+)",x.stderr)]
    gaps=[b-a for a,b in zip([0]+cuts,cuts+[duration])]
    y=run(["ffmpeg","-hide_banner","-i",str(file),"-vn","-af","silencedetect=noise=-35dB:d=0.35","-f","null","-"])
    silences=[float(z) for z in re.findall(r"silence_duration: ([0-9.]+)",y.stderr)]
    return {"status":"measured","duration_sec":duration,"video":v,"candidate_cuts_sec":cuts,"candidate_cuts_per_min":round(len(cuts)*60/duration,2),"median_candidate_shot_sec":round(statistics.median(gaps),2),"first_candidate_cut_sec":cuts[0] if cuts else None,"detected_silence_durations":silences,"method":"FFmpeg scene threshold 0.30; silence threshold -35 dB/0.35s; estimates, not semantic shot annotations"}
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);p.add_argument("--local",action="append",default=[]);a=p.parse_args();o=pathlib.Path(a.output);o.mkdir(parents=True,exist_ok=True)
    result=[]
    for f in a.local:
        try: result.append({"name":f,**measure(f)})
        except Exception as e: result.append({"name":f,"status":"failed","reason":str(e)})
    for name,url in ([] if a.local else REFS):
        try:
            with tempfile.TemporaryDirectory() as td:
                r=run(["yt-dlp","--no-playlist","--socket-timeout","10","--retries","0","-f","worst[ext=mp4]/worst","-o",td+"/source.%(ext)s",url],timeout=45)
                files=list(pathlib.Path(td).glob("source.*"))
                if r.returncode or not files: result.append({"name":name,"url":url,"status":"unavailable","reason":r.stderr[-800:]})
                else: result.append({"name":name,"url":url,**measure(files[0])})
        except Exception as e: result.append({"name":name,"url":url,"status":"unavailable","reason":str(e)})
    (o/"metrics.json").write_text(json.dumps(result,indent=2)); print(json.dumps(result,indent=2))
if __name__=="__main__":main()
