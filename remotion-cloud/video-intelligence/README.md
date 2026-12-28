# AIVISOR Video Intelligence + Remotion workflow

This module supports two distinct inputs:
1. A local MP4/MOV file that you own or are authorized to analyze.
2. A public YouTube player capture attempt (may be blocked by YouTube's bot/traffic checks).

## Full-file analysis (recommended for reference videos)

Install FFmpeg, then from the repository root:

```bash
python -m pip install -r remotion-cloud/video-intelligence/requirements.txt
python remotion-cloud/video-intelligence/analyze_full_video.py --input "/path/to/reference.mp4" --output work/full-analysis --sample-every 1
```

This creates:
- `visual/analysis.json`: metadata, detected cuts/scenes, timestamped samples and image metrics.
- `visual/contact-sheet.jpg`: visual overview of the timeline.
- `audio-diagnostics.json`: approximate silence and signal-level diagnostics.
- `production-manifest.json`: normalized scene list and production checklist.

### Optional speech transcription

```bash
python -m pip install -r remotion-cloud/video-intelligence/requirements-audio.txt
python remotion-cloud/video-intelligence/analyze_full_video.py --input "/path/to/reference.mp4" --output work/full-analysis --sample-every 1 --transcribe --whisper-model small
```

Faster-Whisper downloads its model on first use. For better accuracy, use `medium` if the machine has enough memory/compute. `large-v3` is substantially heavier. CPU `small` is a practical starting point. The transcript must still be proofread.

### Optional AI visual descriptions

Set `OPENAI_API_KEY` in the environment and add `--vision`. This uses the configured vision model and may incur API charges. Do not add API keys to source control. The deterministic scene pass does not require a key.

## What is and isn't automated

Automated: media metadata, approximate shot boundaries, frame sampling, contact sheet, basic image metrics, silence/signal diagnostics, optional speech-to-text, and optional frame descriptions.

Not reliably automated by this pipeline alone: exact camera move classification, character identity consistency, narrative causality, music-vs-SFX separation, emotional acting, or a fully edited video. Those require dense temporal/vision review, listening, and human approval.

## Production workflow

1. Analyze the complete reference file.
2. Review the contact sheet and fix scene boundaries.
3. Review/correct the transcript and align narration to scenes.
4. Build an original shot list and asset bible (characters, locations, props, palette).
5. Generate or create original assets; do not copy another creator's characters, shots, script, or audio.
6. Assemble a Remotion composition with per-scene timing, camera moves, overlays, narration, music and SFX.
7. Render a 10–20 second proof, inspect it, then render the full video.
8. Make separate exports: YouTube 16:9 (long-form) and Facebook/Instagram 9:16 (short-form), with platform-specific pacing and captions.

A production manifest is a planning input, not a completed video or proof of visual quality. Keep the rendered output and review report as separate deliverables.
