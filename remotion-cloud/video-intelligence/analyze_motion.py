#!/usr/bin/env python3
"""Estimate apparent frame-to-frame motion using dense optical flow.

This is evidence of image motion, not proof of camera motion: moving subjects can produce
similar flow. Global, spatially coherent flow is a camera-movement candidate for human review.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--interval",type=float,default=0.5)
    a=p.parse_args()
    cap=cv2.VideoCapture(a.input)
    fps=cap.get(cv2.CAP_PROP_FPS) or 30
    duration=(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)/fps
    rows=[]
    t=0.0
    prev=None
    while t < duration:
        cap.set(cv2.CAP_PROP_POS_MSEC,t*1000)
        ok, frame=cap.read()
        if not ok: break
        frame=cv2.resize(frame,(480,270))
        gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
        if prev is not None:
            flow=cv2.calcOpticalFlowFarneback(prev,gray,None,0.5,3,15,3,5,1.2,0)
            fx,fy=flow[:,:,0],flow[:,:,1]
            mag=np.sqrt(fx*fx+fy*fy)
            # Median flow is robust to a minority of independently moving pixels.
            gx,gy=float(np.median(fx)),float(np.median(fy))
            coherent=np.sqrt((fx-gx)**2+(fy-gy)**2)
            rows.append({
                "from_seconds":round(t-a.interval,3),"to_seconds":round(t,3),
                "global_flow_x_px":round(gx,3),"global_flow_y_px":round(gy,3),
                "median_motion_magnitude_px":round(float(np.median(mag)),3),
                "mean_motion_magnitude_px":round(float(np.mean(mag)),3),
                "global_motion_candidate":round(float(np.hypot(gx,gy)),3),
                "flow_coherence":round(float(1.0/(1.0+np.median(coherent))),4),
                "interpretation":"camera-motion candidate only; moving subjects and cuts can confound this estimate"
            })
        prev=gray
        t+=max(0.2,a.interval)
    cap.release()
    out={"method":"Farneback dense optical flow","interval_seconds":a.interval,
         "samples":rows,"caveat":"Optical flow estimates apparent image motion, not camera intent or physical camera movement."}
    Path(a.output).write_text(json.dumps(out,indent=2),encoding="utf-8")
    print(json.dumps({"motion_pairs":len(rows),"output":a.output}))
if __name__=="__main__": main()
