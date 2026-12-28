#!/usr/bin/env python3
"""Analyze timestamped browser-captured frames without a downloaded source video."""
import argparse, json, math, os
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

def metrics(path):
    im=cv2.imread(str(path))
    if im is None: return {}
    gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    edges=cv2.Canny(gray,80,160)
    return {
      "mean_brightness":round(float(gray.mean()),2),
      "contrast_stddev":round(float(gray.std()),2),
      "edge_density":round(float(np.count_nonzero(edges))/edges.size,4),
      "mean_saturation":round(float(hsv[:,:,1].mean()),2)
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--capture",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--vision",action="store_true")
    p.add_argument("--vision-model",default=os.getenv("OPENAI_VISION_MODEL","gpt-4.1-mini"))
    a=p.parse_args()
    src=json.loads(a.capture.read_text(encoding="utf-8"))
    a.output.mkdir(parents=True,exist_ok=True)
    frames=[]; previous=None; scene_id=1
    for item in src["samples"]:
        path=Path(item["frame_path"])
        im=cv2.imread(str(path))
        if im is None: continue
        gray=cv2.cvtColor(cv2.resize(im,(320,180)),cv2.COLOR_BGR2GRAY)
        diff=None
        if previous is not None:
            diff=float(np.mean(cv2.absdiff(previous,gray)))
            if diff > 34: scene_id+=1
        previous=gray
        frames.append({**item,"visual_metrics":metrics(path),
                       "frame_difference_from_previous":round(diff,2) if diff is not None else None,
                       "possible_scene_group":scene_id})
    thumbs=[]
    for item in frames:
        im=Image.open(item["frame_path"]).convert("RGB"); im.thumbnail((320,180))
        tile=Image.new("RGB",(340,220),"white")
        tile.paste(im,((340-im.width)//2,5))
        ImageDraw.Draw(tile).text((8,192),f'{item["timestamp"]} | group {item["possible_scene_group"]}',fill="black")
        thumbs.append(tile)
    cols=4; rows=math.ceil(len(thumbs)/cols) if thumbs else 1
    sheet=Image.new("RGB",(cols*340,rows*220),(225,225,225))
    for i,im in enumerate(thumbs): sheet.paste(im,((i%cols)*340,(i//cols)*220))
    sheet.save(a.output/"contact-sheet.jpg")
    # Estimate sampled image motion between frames; not a definitive camera-movement label.
    motion=[]
    for left,right in zip(frames,frames[1:]):
        x=cv2.imread(left["frame_path"]); y=cv2.imread(right["frame_path"])
        x=cv2.cvtColor(cv2.resize(x,(480,270)),cv2.COLOR_BGR2GRAY)
        y=cv2.cvtColor(cv2.resize(y,(480,270)),cv2.COLOR_BGR2GRAY)
        flow=cv2.calcOpticalFlowFarneback(x,y,None,0.5,3,15,3,5,1.2,0)
        fx,fy=flow[:,:,0],flow[:,:,1]
        gx,gy=float(np.median(fx)),float(np.median(fy))
        mag=np.sqrt(fx*fx+fy*fy)
        motion.append({
          "from_seconds":left["seconds"],"to_seconds":right["seconds"],
          "global_flow_x_px":round(gx,3),"global_flow_y_px":round(gy,3),
          "mean_motion_magnitude_px":round(float(np.mean(mag)),3),
          "global_motion_candidate":round(float(np.hypot(gx,gy)),3),
          "interpretation":"image-motion estimate only; subject movement, cuts and skipped frames can confound camera-motion inference"
        })
    (a.output/"motion-tracks.json").write_text(json.dumps({"method":"Farneback optical flow on browser samples","samples":motion},indent=2),encoding="utf-8")
    report={
      "engine":"AIVISOR Browser Video Intelligence v0.2",
      "source":src,
      "technical":{
        "captured_frames":len(frames),
        "sampling_interval_seconds":src["sample_interval_seconds"],
        "possible_scene_groups":max([x["possible_scene_group"] for x in frames],default=0),
        "scene_detection":"visual difference between sampled frames; approximate only",
        "audio_extracted":False
      },
      "samples":frames,
      "artifacts":{"contact_sheet":"contact-sheet.jpg","motion":"motion-tracks.json"},
      "limitations":[
        "This mode streams the public YouTube player and stores sampled screenshots, not a full video file.",
        "Scene groups are coarse estimates from sampled-frame differences, not exact cut boundaries.",
        "Optical flow between sparse samples is only a motion clue, not proof of camera movement.",
        "Audio, speech, music and sound effects are not captured in browser-frame mode.",
        "A browser player may still be blocked by YouTube bot checks, consent, age or regional restrictions."
      ]
    }
    if a.vision:
        try:
            from analyze_video import vision_review
            v=vision_review(frames,a.output/"vision-review.json",a.vision_model)
            report["vision_review"]=v
        except Exception as e:
            report["vision_review"]={"enabled":False,"error":str(e)}
    (a.output/"analysis.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"status":"completed","captured_frames":len(frames),"possible_scene_groups":report["technical"]["possible_scene_groups"],"vision_enabled":bool(a.vision)}))

if __name__=="__main__": main()
