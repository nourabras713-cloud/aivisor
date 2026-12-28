# Remotion Cloud Workspace

Existing Remotion project in `remotion-cloud/`.

## Virtual Persona

The `VirtualPersona` composition renders the emotional-exhaustion film at 1080x1920 (9:16), 30 fps. The GitHub Actions workflow generates an English neural voiceover and an original ambient music bed, then uploads the finished MP4 as the `virtual-persona-emotionally-exhausted` artifact.

Open the `Render Virtual Persona video` workflow in GitHub Actions to inspect the render and download its artifact.

Google Drive automatic sync has not been configured; the rendered artifact is downloaded from GitHub Actions.

## AIVISOR narration-to-render pipeline

A first-pass narrated-film pipeline is available:
- Run **Actions → AIVISOR Narration to First Render**.
- Add your narration MP3/WAV to the selected branch (or use a repository path that already exists) and enter that repository-relative path, for example `media/narration.mp3`.
- Choose a Whisper model. The workflow transcribes the narration, creates a timestamped draft scene plan, and renders a 16:9 Remotion video with the narration track.
- Download the artifact `aivisor-narration-first-pass` for the MP4, transcript, SRT and scene plan.

This free first pass creates original offline SVG scene artwork with `generate_free_scene_art.py`, then animates each scene full-frame in Remotion with varied camera drift/zoom. `generate_free_soundtrack.py` creates an original procedural ambient score with subtle transition accents; the workflow converts it to MP3 and mixes it quietly beneath narration. No paid image/video API or key is required. SVGs are stylized vector illustrations, not photorealistic AI images or true generated 3D character animation. The procedural score is a basic ambient bed, not realistic Foley or a full sound-effects library. Whisper `tiny` is the default to reduce free-run time. The workflow still needs a narration file already present in the selected repository branch. Review transcript, scene boundaries, artwork and audio mix before publishing.
