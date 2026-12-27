import asyncio
import subprocess
from pathlib import Path
import edge_tts

TEXT = """Have you ever stepped into a place… and felt that something was watching you?

The elevator doors close. The lights flicker once… then again.
You tell yourself it is nothing. Just an old building. Just your imagination.

Then you look up.

In the reflection, someone is standing behind you.
You turn around. Nobody.
You look back at the mirror… and the figure is still there.

The doors finally open. The hallway is empty.
But at the far end, you see someone who looks exactly like you.
It does not move. It just watches.

Then… slowly… it raises one hand.
It is waving you closer.

Your heart starts racing. You step back.
The elevator doors slide shut, hiding the hallway again.

Maybe it was a trick of the light.
Maybe it was your tired mind.
But the next time you enter an elevator…
will you look behind you?"""

async def main():
    Path("public").mkdir(exist_ok=True)
    voice = edge_tts.Communicate(
        TEXT,
        "en-US-AndrewNeural",
        rate="-5%",
        pitch="+0Hz",
        volume="+0%"
    )
    await voice.save("public/lonely-voiceover-raw.mp3")

asyncio.run(main())

# Voice only: no synthetic drone or background tone that could create a hum.
# Apply gentle rumble removal and transparent loudness normalization.
subprocess.run([
    "ffmpeg", "-y", "-i", "public/lonely-voiceover-raw.mp3",
    "-af", "highpass=f=95,loudnorm=I=-16:TP=-1.5:LRA=9",
    "-ar", "48000", "-b:a", "192k",
    "public/lonely-voiceover.mp3"
], check=True)
