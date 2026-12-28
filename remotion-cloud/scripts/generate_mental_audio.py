import math, random, wave, struct
from pathlib import Path

RATE=48000
DUR=22.0
N=int(RATE*DUR)
OUT=Path("public")
OUT.mkdir(exist_ok=True)

def write_stereo(path, left, right):
    with wave.open(str(path),"wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE)
        frames=bytearray()
        for a,b in zip(left,right):
            frames.extend(struct.pack("<hh",int(max(-1,min(1,a))*32767),int(max(-1,min(1,b))*32767)))
        w.writeframes(frames)

# Cinematic, restrained electronic pulse that grows from tension to relief.
musicL=[]; musicR=[]
chords=[(110.00,164.81,220.00),(98.00,146.83,196.00),(130.81,196.00,261.63),(87.31,130.81,174.61),(110.00,164.81,220.00)]
for i in range(N):
    t=i/RATE
    ci=min(4,int(t/4.4))
    freqs=chords[ci]
    fade=min(1,t/1.2,(DUR-t)/1.8)
    pulse=0.72+0.28*math.sin(2*math.pi*1.6*t)
    val=0
    for j,f in enumerate(freqs):
        val += math.sin(2*math.pi*f*t + j*.6)*(.035 if j==0 else .024)
        val += math.sin(2*math.pi*f*2*t + j)*.008
    # soft airy upper harmonics and a gentle heartbeat-like low pulse
    val += .018*math.sin(2*math.pi*440*t)*(.5+.5*math.sin(2*math.pi*.22*t))
    val += .018*math.sin(2*math.pi*55*t)*pulse
    val *= fade*(.68 if t<12 else .82)
    musicL.append(val)
    musicR.append(val*.96 + .004*math.sin(2*math.pi*.13*t))
write_stereo(OUT/"mental-music.wav",musicL,musicR)

# SFX: designed impacts, airy transitions, electrical fizz and a soft uplifting shimmer.
random.seed(21)
sfxL=[0.0]*N; sfxR=[0.0]*N
def add(t0,dur,kind,amp=.35):
    start=int(t0*RATE); count=min(int(dur*RATE),N-start)
    phase=random.random()*6.28
    for j in range(max(0,count)):
        t=j/RATE; u=j/max(1,count-1)
        if kind=="impact":
            env=math.exp(-t*13)
            noise=(random.random()*2-1)*.42
            tone=math.sin(2*math.pi*(82-35*u)*t+phase)*.7
            v=(noise+tone)*env*amp
        elif kind=="whoosh":
            env=(math.sin(math.pi*u)**1.3)
            noise=(random.random()*2-1)*.5
            tone=math.sin(2*math.pi*(240+900*u)*t+phase)*.25
            v=(noise+tone)*env*amp
        elif kind=="spark":
            env=math.exp(-t*5)
            v=(math.sin(2*math.pi*(1500+900*math.sin(t*30))*t)+.3*(random.random()*2-1))*env*amp
        else: # warm chime
            env=math.exp(-t*3)
            v=(math.sin(2*math.pi*660*t)+.55*math.sin(2*math.pi*990*t))*env*amp
        idx=start+j
        pan=.5+.42*math.sin(t*2.2+phase)
        sfxL[idx]+=v*math.sqrt(1-pan)
        sfxR[idx]+=v*math.sqrt(pan)

for t in [0.15,4.05,7.28,11.35,15.55,20.8]:
    add(t,.85,"whoosh",.28)
for t in [.45,4.12,7.4,11.55,16.0]:
    add(t,.62,"impact",.48)
for t in [1.25,2.4,5.0,6.25,8.1,9.5,10.7,12.1,13.5,15.0]:
    add(t,.32,"spark",.13)
for t in [16.6,18.4,20.0]:
    add(t,1.25,"chime",.11)
# soft end fade and limiter
for i in range(N):
    t=i/RATE
    env=min(1,t/.12,(DUR-t)/.8)
    sfxL[i]=math.tanh(sfxL[i]*env*1.4)*.78
    sfxR[i]=math.tanh(sfxR[i]*env*1.4)*.78
write_stereo(OUT/"mental-sfx.wav",sfxL,sfxR)
print("Generated 22s music and layered SFX.")
