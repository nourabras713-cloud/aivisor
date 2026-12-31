# Remotion Cloud Workspace

Existing Remotion project in `remotion-cloud/`.

## Virtual Persona

The `VirtualPersona` composition renders the emotional-exhaustion film at 1080x1920 (9:16), 30 fps. The GitHub Actions workflow generates an English neural voiceover and an original ambient music bed, then uploads the finished MP4 as the `virtual-persona-emotionally-exhausted` artifact.

Open the `Render Virtual Persona video` workflow in GitHub Actions to inspect the render and download its artifact.

Google Drive automatic sync has not been configured; the rendered artifact is downloaded from GitHub Actions.

## AIVISOR Blender-only production pipeline

The AIVISOR narration workflow now uses Blender as the production and final-render engine:
- Blender builds original procedural 3D environments and a stylized character for each timed narration segment.
- Blender animates the character, camera and shot timeline, renders the 3D shots, assembles the edit in its Video Sequence Editor, mixes narration with the generated ambient score, and exports the final H.264 MP4.
- The workflow no longer uses Remotion for the AIVISOR final video render.
- The production script is `video-intelligence/blender_full_production.py`. It is invoked by `.github/workflows/aivisor-narration-render.yml`.
- The input narration MP3/WAV must already exist in the selected repository branch at the workflow input path. The workflow creates the scene plan and ambient music before Blender renders.

Important quality boundary: this is a free procedural Blender foundation, not a finished studio-grade character animation system. The character is built from simple geometry and has basic keyframed movement; it does not yet have a detailed custom model, a production armature/rig, lip-sync, sophisticated facial acting, or realistic motion capture. Environments are procedural 3D sets rather than AI-generated photorealistic locations. The result must be previewed and quality-checked before publishing.
