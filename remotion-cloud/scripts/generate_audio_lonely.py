import asyncio, math, struct, wave
from pathlib import Path
import edge_tts

# Short, conversational phrasing and deliberate punctuation help the narrator
# breathe naturally instead of delivering one continuous block.
TEXT = """You can be surrounded by people... and still feel alone.

You laugh when everyone laughs. You join the conversation. You answer the messages.
And from the outside, it looks like you're doing just fine.

But inside... something feels missing.

Maybe there are things you want to say, but you keep them to yourself.
Not because you have nothing to share. You just don't know who would really listen.

And maybe what you miss isn't having more people around.
Maybe it's having one person you don't have to pretend with.

Someone you can sit beside... without explaining every silence.
Someone who lets you be honest, even on the days when you don't feel okay.

So start small. Send the message. Say one true thing.
You don't have to open up all at once.

And please remember this...
Feeling alone does not mean you're hard to love.
You deserve a connection where you can finally be yourself."""

async def main():
    Path("public").mkdir(exist_ok=True)
    voice = edge_tts.Communicate(
        TEXT,
        "en-US-ChristopherNeural",
        rate="-4%",
        pitch="-2Hz",
    )
    await voice.save("public/lonely-voiceover-raw.mp3")

asyncio.run(main())

# Gentle original ambient bed, mixed low so the narration remains clear.
rate, seconds = 48000, 68
chords = [(110.00, 164.81, 220.00), (98.00, 146.83, 196.00), (130.81, 164.81, 196.00), (87.31, 130.81, 174.61)]
with wave.open("public/lonely-ambient.wav", "wb") as out:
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
