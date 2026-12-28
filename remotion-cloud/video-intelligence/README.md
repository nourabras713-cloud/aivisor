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
- `narration/narration-beats.json`: transcript grouped into timestamped narration beats and mapped to overlapping visual scenes (generated when transcription succeeds).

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

## GitHub Actions: full video + audio workflow

A separate workflow is available at **Actions → AIVISOR Full Video + Audio Analysis**:
`.github/workflows/full-file-analysis.yml`.

It processes a video file that is already present in the repository branch:
- Add the MP4/MOV to the branch (Git LFS is supported by checkout; ordinary GitHub file-size limits still apply).
- Run the workflow and enter the repository-relative path, e.g. `reference/sample.mp4`.
- Choose frame sampling interval and Whisper model.
- The workflow installs Faster-Whisper, transcribes speech with word timestamps, runs visual scene analysis, and uploads a report artifact.

Important: GitHub Actions manual inputs do not accept a local video upload directly. For large files, do not commit the video as a normal Git blob; use Git LFS or process it in a trusted machine/cloud workspace. YouTube browser capture remains a separate route and may be blocked by YouTube.

Audio capabilities:
- speech-to-text transcript with segment and word timestamps;
- narration beat grouping using sentence punctuation, pauses and maximum beat duration;
- timestamp-based mapping between narration beats and detected visual scenes, ready for editorial correction;
- approximate silence regions and RMS/peak levels;
- audio track presence and technical metadata.

The narration beat mapper does not independently understand story meaning, emotion, sarcasm or metaphor; those labels still need editorial or language-model review. It does not yet reliably identify every music cue or sound effect by semantic class. That requires a dedicated audio-event model/listening review and should be treated as a later enhancement, not claimed as complete.
\n\n## Independent scene-change candidates\n\nThe full-file orchestrator also writes `scene-candidates/scene-boundary-candidates.json` and `.csv` using FFmpeg's scene-change score. These are review hints, not verified editorial cuts; motion, flashes, and screen-recording overlays may create false positives.\n

## Original animated documentary production style

The reference-style study has been converted into an original production guide and a machine-readable scene record:
- `remotion-cloud/production-style/original-animated-documentary-style-bible.md`: character/location/prop continuity, shot grammar, camera and animation direction, editing, audio, and quality gates. It captures general techniques only; it does not reproduce the reference story, characters, dialogue, shots, or audio.
- `remotion-cloud/production-style/scene-production-record.schema.json`: structured fields for narration timing, story beat, shot design, visual action, audio cues, and continuity review.

Use these as the production specification after the user's narration has been transcribed and segmented. The schema is a planning contract; it does not itself generate or render scenes.
