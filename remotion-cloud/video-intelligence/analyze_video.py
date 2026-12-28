#!/usr/bin/env python3
"""Video Intelligence Engine: technical scene analysis + optional vision-language review.

Usage:
  python video-intelligence/analyze_video.py --input input.mp4 --output out/video-analysis
  OPENAI_API_KEY=... python video-intelligence/analyze_video.py --input input.mp4 --output out/video-analysis --vision

The deterministic pass works without an API key. The optional vision pass describes sampled
frames; it does not claim exact camera motion from a single still. Scene boundaries are
estimated by PySceneDetect and should be reviewed for fades/rapid montage.
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scenedetect import open_video, SceneManager
from scenedetect.detectors import ContentDetector


def run(cmd: list[str]) -> str:
    p = subprocess.run(cmd, check=True, capture_output=True, text=True)
    return p.stdout.strip()


def probe(path: Path) -> dict[str, Any]:
    raw = run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
               "-of", "json", str(path)])
    data = json.loads(raw)
    video = next((s for s in data["streams"] if s.get("codec_type") == "video"), {})
    audio = next((s for s in data["streams"] if s.get("codec_type") == "audio"), {})
    return {
        "duration_seconds": float(data.get("format", {}).get("duration", 0)),
        "format": data.get("format", {}).get("format_name"),
        "size_bytes": int(data.get("format", {}).get("size", 0)),
        "video": {k: video.get(k) for k in ("codec_name", "width", "height", "r_frame_rate", "avg_frame_rate")},
        "audio": {k: audio.get(k) for k in ("codec_name", "sample_rate", "channels")} if audio else None,
    }


def ts(seconds: float) -> str:
    ms = max(0, int(round(seconds * 1000)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, milli = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{milli:03d}"


def detect_scenes(path: Path, threshold: float, min_scene_len: int):
    video = open_video(str(path))
    manager = SceneManager()
    manager.add_detector(ContentDetector(threshold=threshold, min_scene_len=min_scene_len))
    manager.detect_scenes(video, show_progress=True)
    return manager.get_scene_list()


def extract_frame(path: Path, seconds: float, out: Path, width: int = 640) -> bool:
    out.parent.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(path))
    cap.set(cv2.CAP_PROP_POS_MSEC, seconds * 1000)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        return False
    h, w = frame.shape[:2]
    new_h = max(1, int(h * width / w))
    frame = cv2.resize(frame, (width, new_h), interpolation=cv2.INTER_AREA)
    return bool(cv2.imwrite(str(out), frame))


def frame_metrics(path: Path) -> dict[str, float]:
    im = cv2.imread(str(path))
    if im is None:
        return {}
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    edges = cv2.Canny(gray, 80, 160)
    return {
        "mean_brightness": round(float(gray.mean()), 2),
        "contrast_stddev": round(float(gray.std()), 2),
        "edge_density": round(float(np.count_nonzero(edges)) / edges.size, 4),
        "mean_saturation": round(float(hsv[:, :, 1].mean()), 2),
    }


def contact_sheet(items: list[dict[str, Any]], output: Path, columns: int = 4):
    thumbs = []
    for item in items:
        p = Path(item["frame_path"])
        if not p.exists():
            continue
        im = Image.open(p).convert("RGB")
        im.thumbnail((320, 190))
        tile = Image.new("RGB", (340, 230), "white")
        tile.paste(im, ((340 - im.width) // 2, 8))
        d = ImageDraw.Draw(tile)
        d.text((10, 204), f'{item["start"]}  |  {item["duration_seconds"]:.1f}s', fill="black")
        thumbs.append(tile)
    rows = math.ceil(len(thumbs) / columns) if thumbs else 1
    sheet = Image.new("RGB", (columns * 340, rows * 230), (225, 225, 225))
    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i % columns) * 340, (i // columns) * 230))
    sheet.save(output)


def vision_review(items: list[dict[str, Any]], output: Path, model: str):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return {"enabled": False, "reason": "OPENAI_API_KEY not configured"}
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        reports = []
        # A small set per request keeps prompts bounded while preserving chronological order.
        for offset in range(0, len(items), 6):
            batch = items[offset:offset + 6]
            content: list[dict[str, Any]] = [{
                "type": "text",
                "text": (
                    "Analyze these sampled frames from one video in chronological order. "
                    "For each frame, describe observable shot size, apparent camera angle, "
                    "composition, subject placement, lighting, environment, and visible motion cues. "
                    "Then infer likely editing/storytelling patterns across this batch. "
                    "Do not claim camera movement from a single still; label uncertain inferences. "
                    "Return concise structured JSON with frame_index, observations, likely_shot_type, "
                    "angle_estimate, motion_evidence, confidence, and batch_patterns."
                )
            }]
            for item in batch:
                p = Path(item["frame_path"])
                encoded = base64.b64encode(p.read_bytes()).decode("ascii")
                content.append({"type": "text", "text": f'Frame {item["index"]}, timestamp {item["timestamp"]}'})
                content.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{encoded}", "detail": "high"}})
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": content}],
                temperature=0.2,
            )
            reports.append({"batch_start_index": offset, "analysis": response.choices[0].message.content})
        result = {"enabled": True, "model": model, "batches": reports}
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        return result
    except Exception as exc:
        return {"enabled": False, "error": str(exc)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--threshold", type=float, default=27.0)
    ap.add_argument("--min-scene-frames", type=int, default=15)
    ap.add_argument("--sample-every", type=float, default=2.0, help="sample interval in seconds")
    ap.add_argument("--vision", action="store_true")
    ap.add_argument("--vision-model", default=os.getenv("OPENAI_VISION_MODEL", "gpt-4.1-mini"))
    args = ap.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Input video not found: {args.input}")
    if not shutil.which("ffprobe") or not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg and ffprobe are required")
    args.output.mkdir(parents=True, exist_ok=True)
    frames_dir = args.output / "frames"
    frames_dir.mkdir(exist_ok=True)

    metadata = probe(args.input)
    scenes = detect_scenes(args.input, args.threshold, args.min_scene_frames)
    duration = metadata["duration_seconds"]
    cap = cv2.VideoCapture(str(args.input))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT) or duration * fps
    cap.release()

    scene_rows = []
    for i, (start, end) in enumerate(scenes, 1):
        s, e = start.get_seconds(), end.get_seconds()
        midpoint = (s + e) / 2
        frame = frames_dir / f"scene-{i:04d}.jpg"
        extract_frame(args.input, midpoint, frame)
        scene_rows.append({
            "scene": i, "start_seconds": round(s, 3), "end_seconds": round(e, 3),
            "start": ts(s), "end": ts(e), "duration_seconds": round(e - s, 3),
            "midpoint_seconds": round(midpoint, 3), "frame_path": str(frame),
            "visual_metrics": frame_metrics(frame),
        })

    # Regular samples expose motion between scene boundaries; these are not exact cuts.
    samples = []
    t, idx = 0.0, 1
    while t < duration:
        frame = frames_dir / f"sample-{idx:04d}.jpg"
        if extract_frame(args.input, t, frame):
            samples.append({
                "index": idx, "timestamp": ts(t), "seconds": round(t, 3),
                "frame_path": str(frame), "visual_metrics": frame_metrics(frame),
            })
        t += max(0.5, args.sample_every)
        idx += 1

    contact_sheet(samples, args.output / "contact-sheet.jpg")
    # Extract an analysis audio track; transcription can be added as a separate model stage.
    audio_path = args.output / "audio-analysis.wav"
    has_audio = metadata["audio"] is not None
    if has_audio:
        subprocess.run(["ffmpeg", "-y", "-i", str(args.input), "-vn", "-ac", "1",
                        "-ar", "16000", "-c:a", "pcm_s16le", str(audio_path)],
                       check=True, capture_output=True)

    report = {
        "engine": "Video Intelligence Engine v0.1",
        "input_file": args.input.name,
        "metadata": metadata,
        "technical": {
            "fps_estimate": round(float(fps), 3),
            "frame_count_estimate": int(total_frames),
            "detected_scene_count": len(scene_rows),
            "sampling_interval_seconds": args.sample_every,
            "scene_detection": "PySceneDetect ContentDetector; boundaries are approximate",
            "audio_extracted": has_audio,
        },
        "scenes": scene_rows,
        "samples": samples,
        "artifacts": {
            "contact_sheet": "contact-sheet.jpg",
            "audio_analysis": audio_path.name if has_audio else None,
        },
        "limitations": [
            "A cut detector can miss soft transitions and may split flashes or fast motion.",
            "Still frames estimate shot size and angle but cannot prove camera movement.",
            "Motion analysis and speech/music classification are planned follow-up stages.",
        ],
    }
    (args.output / "analysis.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.vision:
        report["vision_review"] = vision_review(samples, args.output / "vision-review.json", args.vision_model)
        (args.output / "analysis.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({
        "status": "completed", "duration_seconds": duration,
        "detected_scenes": len(scene_rows), "sampled_frames": len(samples),
        "output": str(args.output.resolve()),
        "vision_enabled": bool(args.vision and os.getenv("OPENAI_API_KEY")),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
