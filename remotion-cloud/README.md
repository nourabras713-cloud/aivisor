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

This first pass is a working timing/storyboard and Remotion assembly scaffold. It does not yet generate original 3D scene artwork or character animation automatically: scene panels are explicitly marked as pending until original image assets are supplied under `public/production/scenes/` using the scene filenames in the plan. Review the transcript and storyboard before any final render. Do not publish the placeholder pass as a finished animated film.
