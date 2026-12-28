#!/usr/bin/env python3
"""AIVISOR full-file pipeline: scene analysis + audio diagnostics + optional transcript.

Run:
  python remotion-cloud/video-intelligence/analyze_full_video.py --input reference.mp4 --output work/full-analysis
Optional speech transcription:
  pip install -r remotion-cloud/video-intelligence/requirements-audio.txt
  python .../analyze_full_video.py --input reference.mp4 --output work/full-analysis --transcribe
Optional visual-language review:
  OPENAI_API_KEY=... python .../analyze_full_video.py ... --vision

The deterministic video/audio pass requires FFmpeg and requirements.txt. Whisper is optional.
"""
from __future__ import annotations
import argparse, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)

def parse_audio_diagnostics(media: Path, out: Path) -> dict:
    # FFmpeg reports approximate silence and signal statistics; these are not semantic labels.
    p = run(["ffmpeg", "-hide_banner", "-i", str(media), "-vn",
             "-af", "silencedetect=noise=-35dB:d=0.35,astats=metadata=1:reset=0,ametadata=print",
             "-f", "null", "-"])
    log = p.stderr or ""
    silences = []
    starts = re.findall(r"silence_start: ([0-9.]+)", log)
    ends = re.findall(r"silence_end: ([0-9.]+)", log)
    for i, start in enumerate(starts):
        end = float(ends[i]) if i < len(ends) else None
        silences.append({"start_seconds": float(start), "end_seconds": end,
                         "duration_seconds": round(end-float(start), 3) if end is not None else None})
    def last(pattern):
        vals = re.findall(pattern, log)
        return vals[-1] if vals else None
    report = {
        "method": "FFmpeg silencedetect + astats",
        "silence_threshold_db": -35,
        "minimum_silence_seconds": 0.35,
        "silence_regions": silences,
        "overall_rms_level_db": last(r"Overall RMS level: ([+-]?[0-9.]+) dB"),
        "overall_peak_level_db": last(r"Overall peak level: ([+-]?[0-9.]+) dB"),
        "note": "Signal-level diagnostics only; does not distinguish narration, music, ambience or sound effects."
    }
    (out/"audio-diagnostics.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--sample-every", type=float, default=1.0)
    ap.add_argument("--vision", action="store_true")
    ap.add_argument("--transcribe", action="store_true")
    ap.add_argument("--whisper-model", default="small")
    ap.add_argument("--language", default="auto")
    args=ap.parse_args()
    if not args.input.is_file(): raise SystemExit(f"Input file not found: {args.input}")
    args.output.mkdir(parents=True, exist_ok=True)
    base=[sys.executable, str(ROOT/"analyze_video.py"), "--input", str(args.input),
          "--output", str(args.output/"visual"), "--sample-every", str(args.sample_every)]
    if args.vision: base += ["--vision"]
    p=run(base)
    if p.returncode:
        sys.stderr.write(p.stderr); raise SystemExit(p.returncode)
    visual=json.loads((args.output/"visual"/"analysis.json").read_text(encoding="utf-8"))
    # Independent FFmpeg scene-change candidates provide a second timing signal.
    candidate_cmd=[sys.executable,str(ROOT/"detect_scene_candidates.py"),
                   "--input",str(args.input),"--output",str(args.output/"scene-candidates")]
    cp=run(candidate_cmd)
    if cp.returncode:
        sys.stderr.write(cp.stderr)
        raise SystemExit(cp.returncode)
    scene_candidates=json.loads((args.output/"scene-candidates"/"scene-boundary-candidates.json").read_text(encoding="utf-8"))
    audio=parse_audio_diagnostics(args.input,args.output) if visual["metadata"].get("audio") else {"available":False}
    transcript=None
    if args.transcribe:
        cmd=[sys.executable,str(ROOT/"transcribe_audio.py"),"--input",str(args.input),
             "--output",str(args.output/"transcript"),"--model",args.whisper_model,"--language",args.language]
        tp=run(cmd)
        if tp.returncode == 0:
            transcript=json.loads((args.output/"transcript"/"transcript.json").read_text(encoding="utf-8"))
            narration_cmd=[sys.executable,str(ROOT/"analyze_narration.py"),
              "--transcript",str(args.output/"transcript"/"transcript.json"),
              "--visual",str(args.output/"visual"/"analysis.json"),
              "--output",str(args.output/"narration"/"narration-beats.json")]
            np=run(narration_cmd)
            if np.returncode:
                sys.stderr.write(np.stderr)
                raise SystemExit(np.returncode)
        else:
            transcript={"available":False,"error":(tp.stderr or tp.stdout)[-3000:],
                        "hint":"Install requirements-audio.txt before using --transcribe."}
    manifest={
      "engine":"AIVISOR Full Video Intelligence v1",
      "source_file":args.input.name,
      "duration_seconds":visual["metadata"]["duration_seconds"],
      "fps":visual["technical"]["fps_estimate"],
      "frame_size":visual["metadata"]["video"],
      "scenes":[
        {"scene_id":s["scene"],"start_seconds":s["start_seconds"],"end_seconds":s["end_seconds"],
         "duration_seconds":s["duration_seconds"],"reference_frame":s["frame_path"],
         "visual_metrics":s["visual_metrics"],
         "production_fields":{"shot_size":"needs visual review","camera_angle":"needs visual review",
          "camera_motion":"needs temporal analysis","subject_action":"needs visual review",
          "transition":"inferred from adjacent boundaries","sound_design":"needs audio listening/review"}}
        for s in visual["scenes"]
      ],
      "scene_change_candidates":scene_candidates,
      "audio_diagnostics":audio,
      "transcript":transcript,
      "narration_analysis":"narration/narration-beats.json" if transcript and transcript.get("segments") else None,
      "remotion_ready":False,
      "remotion_note":"This is an analysis manifest, not a finished Remotion composition. Approve scene descriptions, assets, timing and audio mapping before rendering.",
      "quality_gates":[
        "Review contact-sheet.jpg and each detected scene boundary.",
        "Correct false cuts and missed dissolves/flash transitions.",
        "Review transcript against the actual narration and fix names/punctuation.",
        "Review narration-beats.json and adjust beat boundaries and scene-to-line alignment.",
        "Listen to audio to label narration, music, ambience and individual effects.",
        "Add original visual assets and confirm character/location continuity.",
        "Render a short proof-of-concept and inspect it before full-length rendering."
      ]
    }
    (args.output/"production-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    summary={"status":"completed","duration_seconds":manifest["duration_seconds"],
      "scenes":len(manifest["scenes"]),"audio_diagnostics":bool(visual["metadata"].get("audio")),
      "transcript_available":bool(transcript and transcript.get("segments")),
      "vision_requested":args.vision,"output":str(args.output.resolve())}
    print(json.dumps(summary,ensure_ascii=False))

if __name__=="__main__": main()
