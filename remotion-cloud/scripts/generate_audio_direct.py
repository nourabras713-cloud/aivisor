import asyncio, subprocess
from pathlib import Path
import edge_tts

TEXT = """You keep explaining what hurt you. Again and again.
You rewrite the message ten times, hoping this time they will finally understand.
But they focus on your tone, not the pain behind your words.
So you give more details. More proof. More reasons.
Here is what you need to remember: your feelings are not a courtroom case.
You do not have to keep defending them to deserve respect.
Explain once. Set your boundary. The right people will make an effort to understand."""

async def main():
    Path("public").mkdir(exist_ok=True)
    voice = edge_tts.Communicate(TEXT, "en-US-AndrewNeural", rate="-3%", pitch="+0Hz", volume="+0%")
    await voice.save("public/direct-voiceover-raw.mp3")

asyncio.run(main())

# Remove low-frequency rumble, suppress steady background noise, and normalize
# transparently. No echo/reverb is added.
subprocess.run([
    "ffmpeg", "-y", "-i", "public/direct-voiceover-raw.mp3",
    "-af", "highpass=f=85,afftdn=nf=-24,loudnorm=I=-16:TP=-1.5:LRA=8",
    "-ar", "48000", "-b:a", "192k", "public/direct-voiceover.mp3"
], check=True)
