#!/usr/bin/env python3
"""Independent FFmpeg scene-change candidate detector for AIVISOR.

These are review candidates, not guaranteed editorial cuts. Motion, flashes and
screen-recording overlays can produce false positives.
"""
from __future__ import annotations
import argparse, csv, json, re, subprocess
from pathlib import Path

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True,type=Path)
    ap.add_argument("--output",required=True,type=Path)
    ap.add_argument("--threshold",type=float,default=0.25)
    ap.add_argument("--merge-window",type=float,default=0.8)
    a=ap.parse_args()
    if not a.input.is_file():
        raise SystemExit(f"Input not found: {a.input}")
    a.output.mkdir(parents=True,exist_ok=True)
    vf=f"select='gt(scene,{a.threshold})',showinfo"
    p=subprocess.run(["ffmpeg","-hide_banner","-i",str(a.input),"-vf",vf,
                      "-an","-f","null","-"],capture_output=True,text=True)
    if p.returncode:
        raise SystemExit(p.stderr[-4000:])
    raw=[float(x) for x in re.findall(r"pts_time:([0-9.]+)",p.stderr)]
    groups=[]
    for t in raw:
        if not groups or t-groups[-1][-1] > a.merge_window:
            groups.append([t])
        else:
            groups[-1].append(t)
    rows=[{"candidate_id":i,"timestamp_seconds":round(sum(g)/len(g),3),
           "detections_merged":len(g)} for i,g in enumerate(groups,1)]
    payload={"source_file":a.input.name,"method":"FFmpeg scene score",
             "threshold":a.threshold,"merge_window_seconds":a.merge_window,
             "raw_detections":len(raw),"candidate_count":len(rows),
             "candidates":rows,
             "caveat":"Candidates only; motion, flashes and overlays can cause false positives. Review before editing."}
    (a.output/"scene-boundary-candidates.json").write_text(
        json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8")
    with (a.output/"scene-boundary-candidates.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=["candidate_id","timestamp_seconds","detections_merged"])
        w.writeheader(); w.writerows(rows)
    print(json.dumps({"status":"completed","raw_detections":len(raw),
                      "candidate_count":len(rows)},ensure_ascii=False))

if __name__=="__main__":
    main()
