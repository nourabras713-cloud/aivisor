import asyncio, math, struct, wave
from pathlib import Path
import edge_tts

TEXT = """You keep telling yourself you're just tired. But think about it. When was the last time you felt truly at peace? Not distracted. Not busy. Just okay.

You answer everyone's messages. You show up. You smile at the right moments. And when someone asks how you are, you say, I'm fine, before they even finish the question.

But maybe you're not tired because you do too much. Maybe you're tired because you carry too much alone.

The words you never said. The feelings you keep explaining away. The pressure to be the person everyone needs.

You don't have to fix your whole life tonight. Just stop pretending that nothing hurts.

Because you deserve the same understanding you keep giving everyone else."""
async def main():
    Path("public").mkdir(exist_ok=True)
    voice = edge_tts.Communicate(TEXT, "en-US-GuyNeural", rate="-7%", pitch="-4Hz")
    await voice.save("public/voiceover.mp3")
asyncio.run(main())

# A quiet original ambient bed, generated locally (no stock track or licensing dependency).
rate, seconds = 48000, 68
chords = [(110.00, 164.81, 220.00), (98.00, 146.83, 196.00), (130.81, 164.81, 196.00), (87.31, 130.81, 174.61)]
with wave.open("public/ambient.wav", "wb") as out:
    out.setnchannels(2); out.setsampwidth(2); out.setframerate(rate)
    chunk = bytearray()
    for n in range(rate * seconds):
        t = n / rate
        ci = min(3, int(t / (seconds / 4)))
        fade = min(1.0, t / 3.0, (seconds - t) / 4.0)
        val = sum(math.sin(2*math.pi*f*t + 0.08*math.sin(t*0.17)) for f in chords[ci]) / 3
        val += 0.22 * math.sin(2*math.pi*55*t)
        sample = int(max(-1,min(1,val * 0.035 * max(0,fade))) * 32767)
        chunk.extend(struct.pack("<hh", sample, sample))
        if len(chunk) >= 192000:
            out.writeframesraw(chunk); chunk.clear()
    if chunk: out.writeframesraw(chunk)
