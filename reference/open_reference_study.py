"""Licensed fallback reference study: download Commons originals; analyze actual decoded frames.
Only contact sheets and metrics, not full source media, are packaged for analysis.
"""
import hashlib,json,subprocess,pathlib,tempfile,urllib.request,urllib.parse,sys
from PIL import Image,ImageDraw,ImageFont
from frame_analysis_v2 import measure
REFS=[
("storytelling","How_to_Tell_a_Story.webm"),
("motion_graphics","MotionGraphicsAnimation.webm"),

]
out=pathlib.Path("reference-results-open");out.mkdir(exist_ok=True)
results=[]
for name,filename in REFS:
    page="https://commons.wikimedia.org/wiki/File:"+urllib.parse.quote(filename)
    key=hashlib.md5(filename.encode()).hexdigest()
    url="https://upload.wikimedia.org/wikipedia/commons/"+key[0]+"/"+key[:2]+"/"+urllib.parse.quote(filename)
    try:
        with tempfile.TemporaryDirectory() as td:
            f=pathlib.Path(td)/"source.webm"
            req=urllib.request.Request(url,headers={"User-Agent":"SherpaEducationalReferenceStudy/1.0 (private analysis of public Commons media)"})
            with urllib.request.urlopen(req,timeout=40) as response, f.open("wb") as w:
                while True:
                    block=response.read(1024*1024)
                    if not block:break
                    w.write(block)
            m=measure(f);m.update(name=name,source_page=page,source_url=url)
            # Sample frame every 4 seconds for longer clips, every 2 seconds for short ones.
            step=4 if m["duration_sec"]>95 else 2
            results.append(m)
            frames=pathlib.Path(td)/"frames";frames.mkdir()
            subprocess.run(["ffmpeg","-v","error","-threads","1","-i",str(f),"-vf",f"fps=1/{step},scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2","-threads","1","-q:v","5",str(frames/"%04d.jpg")],check=True,timeout=75)
            files=sorted(frames.glob("*.jpg"));cols=4;rows=(len(files)+cols-1)//cols
            sheet=Image.new("RGB",(cols*320,rows*206),"#171820");draw=ImageDraw.Draw(sheet)
            for i,img in enumerate(files):
                x=(i%cols)*320;y=(i//cols)*206;sheet.paste(Image.open(img),(x,y));draw.text((x+7,y+183),f"~{i*step+step/2:.0f}s · {name}",fill="white")
            sheet.save(out/(name+"_contact.jpg"),quality=85)
            m.update(sample_interval_sec=step,frame_count=len(files),frame_sheet=name+"_contact.jpg")
    except Exception as e:results.append({"name":name,"source_page":page,"source_url":url,"status":"unavailable","reason":str(e)})
(out/"metrics.json").write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
