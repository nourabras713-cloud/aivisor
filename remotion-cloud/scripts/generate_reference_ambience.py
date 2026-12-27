import math, struct, wave
from pathlib import Path
p=Path('public'); p.mkdir(exist_ok=True)
# soft, warm ambient bed with a gentle pulse; deliberately kept below narration
sr=48000; dur=26.2
with wave.open(str(p/'reference-ambience.wav'),'wb') as w:
 w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
 frames=[]
 for n in range(int(sr*dur)):
  t=n/sr
  env=0.65+0.35*math.sin(2*math.pi*0.075*t)
  pad=(math.sin(2*math.pi*110*t)+0.55*math.sin(2*math.pi*164.81*t)+0.32*math.sin(2*math.pi*220*t))*0.022*env
  pulse=math.sin(2*math.pi*1.6*t)*0.006
  v=max(-1,min(1,pad+pulse))
  q=int(v*32767); frames.append(struct.pack('<hh',q,q))
 w.writeframes(b''.join(frames))
