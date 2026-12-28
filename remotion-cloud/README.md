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

This free first pass now creates original offline SVG scene artwork automatically with `video-intelligence/generate_free_scene_art.py`, then animates each scene full-frame in Remotion with varied camera drift/zoom. It uses no paid image/video API and needs no API key. The SVGs are stylized vector illustrations, not photorealistic AI images or true generated 3D character animation. Whisper `tiny` is the default to reduce free-run time; choose a larger model only if the runner can handle it. The current workflow still needs a narration file already present in the selected repository branch. Review the transcript, scene boundaries and artwork before publishing. Music/SFX automation and a true AI image/video provider are not included in this zero-cost stage.
