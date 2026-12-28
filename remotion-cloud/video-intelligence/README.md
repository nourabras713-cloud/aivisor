# Video Intelligence Engine

This is the analysis layer that complements Remotion. Remotion renders and animates; this
engine inspects source footage and creates structured evidence for a later scene-reconstruction
and editing-plan stage.

## Current v0.1 capabilities
- Reads duration, dimensions, frame rate, codecs, and audio stream metadata with ffprobe.
- Detects likely shot boundaries with PySceneDetect.
- Samples frames at a configurable interval and creates a contact sheet.
- Measures basic image properties (brightness, contrast, saturation, edge density).
- Extracts mono 16 kHz audio for later speech/music/SFX analysis.
- Optional vision-language frame review using an OpenAI API key.

## Run locally
Install FFmpeg, then:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r video-intelligence/requirements.txt
python video-intelligence/analyze_video.py --input /path/to/video.mp4 --output out/video-analysis --vision
```

Without `OPENAI_API_KEY`, the deterministic scene/frame analysis still works. For vision review,
set `OPENAI_API_KEY` and optionally `OPENAI_VISION_MODEL`. Keep keys in environment variables
or GitHub Actions secrets; never commit them.

## Outputs
- `analysis.json`: metadata, approximate scene boundaries, samples, visual measurements.
- `contact-sheet.jpg`: chronological overview of sampled frames.
- `audio-analysis.wav`: extracted audio track when present.
- `vision-review.json`: optional visual descriptions and cautious shot/angle estimates.

## Important limits
This is a first production foundation, not a magic "understand every edit" button. Exact camera
motion requires comparing consecutive frames (planned optical-flow stage); speech, music and
sound-effect separation requires dedicated audio models; shot/angle labels remain estimates.
Review the contact sheet and scene boundaries before using them as a production blueprint.

## GitHub Actions: YouTube URL input

The workflow `.github/workflows/video-intelligence.yml` can accept a YouTube URL directly.
To avoid YouTube's unauthenticated-download bot check, it supports the Tunelio API:

1. Create an API key in the Tunelio dashboard.
2. In this GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
3. Add the secret named `TUNELIO_API_KEY` with the API key as its value.
4. Open **Actions → Video Intelligence Analysis → Run workflow**, enter the YouTube URL, and start the run.

The fetcher requests 720p through Tunelio and downloads the signed media URL into the workflow workspace.
On a trial account, Tunelio documents 100 one-time credits; `/create` costs 10 credits per successful download.
If the secret is absent, the workflow falls back to yt-dlp, which may still be blocked by YouTube.
Never commit the API key or paste it into source files. The API key is only read as a GitHub Actions secret.

## Browser-based YouTube analysis (no downloader/API key)

The GitHub Actions workflow now opens the public YouTube player in headless Chromium and captures
timestamped screenshots from the player. It does not use yt-dlp, Tunelio, YouTube cookies, or a
video-download API. The workflow samples up to 15 minutes by default and uploads a contact sheet,
frame metrics, approximate scene groups, and sparse optical-flow estimates.

Run it from Actions -> Video Intelligence Analysis -> Run workflow and provide a public YouTube URL.
Optional visual descriptions use the existing OPENAI_API_KEY secret; without it, image metrics and
motion estimates still run.

Important: YouTube can still block automated browsers with a bot check, consent wall, age restriction,
or region restriction. Browser-frame mode does not capture the soundtrack, speech, music, or SFX, and
its sampled frames cannot provide exact edit boundaries. Use a permitted source video file when full
audio and frame-accurate reconstruction are required.
