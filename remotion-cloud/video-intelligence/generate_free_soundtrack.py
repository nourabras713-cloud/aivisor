#!/usr/bin/env python3
"""Generate a free procedural ambient score and subtle scene transition cues."""
import argparse,json,math,random,wave
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument("--plan",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--sample-rate",type=int,default=22050);a=p.parse_args()
 data=json.loads(a.plan.read_text(encoding="utf-8"));sr=a.sample_rate;duration=max(1.0,float(data.get("duration_seconds",1)));n=int(duration*sr)
 # Four-note minor-inspired original pad; no sampled or copyrighted material.
 freqs=[110.0,130.81,164.81,196.0]; samples=[]
 starts=[float(s.get("start",0)) for s in data.get("scenes",[])]
 for i in range(n):
  t=i/sr; fade=min(1.0,t/2.5,(duration-t)/3.0); fade=max(0.0,fade)
  pad=sum(math.sin(2*math.pi*f*t + 0.13*math.sin(t*.17+j))*[.30,.22,.16,.10][j] for j,f in enumerate(freqs))
  slow=.72+.18*math.sin(2*math.pi*t/17.0)+.08*math.sin(2*math.pi*t/9.0)
  value=pad*slow*fade*.17
  # Soft, short filtered-noise-like transition accent at each scene start.
  for st in starts:
   dt=t-st
   if 0<=dt<0.65:
    value += math.sin(2*math.pi*(180+420*dt)*dt)*math.exp(-dt*7.5)*.035
  samples.append(max(-1,min(1,value)))
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with wave.open(str(a.output),"wb") as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr)
  import struct
  w.writeframes(b"".join(struct.pack("<h",int(x*32767)) for x in samples))
 print(json.dumps({"status":"completed","duration_seconds":duration,"sample_rate":sr,"output":str(a.output)}))
if __name__=="__main__":main()
