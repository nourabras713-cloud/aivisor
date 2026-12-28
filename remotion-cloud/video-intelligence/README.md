# Video Intelligence Engine

The analysis layer complements Remotion. It inspects source footage and produces evidence for a scene-reconstruction and editing plan.

## Local uploaded-file workflow (recommended)

Use the original MP4 whenever possible. A phone screen recording may crop the image, reduce quality, include player controls, or capture only a short section of a much longer source.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r remotion-cloud/video-intelligence/requirements.txt
python remotion-cloud/video-intelligence/analyze_video.py --input /path/to/reference.mp4 --output work/video-analysis --sample-every 1.0
```

The deterministic pass uses FFmpeg/ffprobe, PySceneDetect, OpenCV and Pillow. It writes metadata, approximate shot boundaries, sampled frames, visual metrics, a contact sheet and extracted mono 16 kHz audio.

## Optional speech transcription (no API key)

Install the optional local Whisper dependency:

```bash
pip install -r remotion-cloud/video-intelligence/requirements-audio.txt
python remotion-cloud/video-intelligence/transcribe_audio.py --input /path/to/reference.mp4 --output work/audio --model small --language auto
```

The first run downloads the selected Faster-Whisper model. The script creates timestamped `transcript.json` and `transcript.srt`. CPU mode is the default; a CUDA GPU can be selected with `--device cuda`. Verify names and wording manually, especially for dialects, music, overlapping voices, or noisy audio.

## Capabilities and limits

- FFmpeg/ffprobe: duration, dimensions, frame rate, codecs, stream metadata, audio extraction.
- PySceneDetect: likely cut boundaries; fades and rapid motion may need manual review.
- OpenCV: sampled frames, basic visual metrics, and motion estimates.
- Optional vision-language review in `analyze_video.py`: requires an OpenAI API key and may incur API charges.
- Optional Faster-Whisper: local speech transcription; no API key, but model download and compute resources are required.
- Remotion: composition, timing, animation, transitions, sound mixing and final rendering. It does not generate consistent 3D character/environment assets by itself.

A complete production blueprint should align the transcript to visual beats and include per scene: duration, narration, character/location references, shot size, angle, camera move, action, sound cues, transition and asset requirements.

## YouTube browser mode

The workflow `.github/workflows/video-intelligence.yml` can attempt public-player capture. However, YouTube may block cloud IPs with automated-traffic checks. The previous run on this repository was blocked at the capture step; do not assume repeated runs will work. Use an authorized local source file for full visual and audio analysis.
