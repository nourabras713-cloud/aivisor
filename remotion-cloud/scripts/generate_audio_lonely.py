import asyncio, math, struct, wave, subprocess
from pathlib import Path
import edge_tts

TEXT = """Have you ever stepped into a place... and felt that something was watching you?

The elevator doors close. The lights flicker once... then again.
You tell yourself it's nothing. Just an old building. Just your imagination.

Then you look up.

In the reflection, someone is standing behind you.
You turn around. Nobody.
You look back at the mirror... and the figure is still there.

The doors finally open. The hallway is empty.
But at the far end, you see someone who looks exactly like you.
It doesn't move. It just watches.

Then... slowly... it raises one hand.
It's waving you closer.

Your heart starts racing. You step back.
The elevator doors slide shut, hiding the hallway again.

Maybe it was a trick of the light.
Maybe it was your tired mind.
But the next time you enter an elevator...
will you look behind you?"""

async def main():
    Path("public").mkdir(exist_ok=True)
    voice = edge_tts.Communicate(TEXT, "en-US-ChristopherNeural", rate="-3%", pitch="-1Hz")
    await voice.save("public/lonely-voiceover-raw.mp3")

asyncio.run(main())

# Gentle cinematic pulse under the narration, generated locally.
rate, seconds = 48000, 72
chords = [(73.42,110.0,146.83),(82.41,123.47,164.81),(65.41,98.0,130.81),(87.31,130.81,174.61)]
with wave.open("public/lonely-ambient.wav","wb") as out:
    out.setnchannels(2); out.setsampwidth(2); out.setframerate(rate)
    chunk=bytearray()
    for n in range(rate*seconds):
        t=n/rate
        ci=min(3,int(t/(seconds/4)))
        fade=min(1.0,t/2.5,(seconds-t)/4)
        pulse=0.72+0.28*math.sin(2*math.pi*0.22*t)
        val=sum(math.sin(2*math.pi*f*t+0.05*math.sin(t*.2)) for f in chords[ci])/3
        val += .12*math.sin(2*math.pi*42*t)
        sample=int(max(-1,min(1,val*.045*pulse*max(0,fade)))*32767)
        chunk.extend(struct.pack("<hh",sample,sample))
        if len(chunk)>=192000:
            out.writeframesraw(chunk); chunk.clear()
    if chunk: out.writeframesraw(chunk)

# Normalize narration for consistent loudness and clarity.
subprocess.run(["ffmpeg","-y","-i","public/lonely-voiceover-raw.mp3","-af","highpass=f=75,lowpass=f=12000,loudnorm=I=-16:TP=-1.5:LRA=7,acompressor=threshold=-18dB:ratio=2.5:attack=15:release=180","-b:a","192k","public/lonely-voiceover.mp3"],check=True)
