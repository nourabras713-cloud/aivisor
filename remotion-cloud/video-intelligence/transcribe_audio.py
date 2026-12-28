#!/usr/bin/env python3
"""Optional local speech transcription for AIVISOR reference videos.

Install:
  pip install -r remotion-cloud/video-intelligence/requirements-audio.txt

Run:
  python remotion-cloud/video-intelligence/transcribe_audio.py --input reference.mp4 --output work/audio --model small

This extracts mono 16 kHz audio with FFmpeg, then uses Faster-Whisper locally.
No API key is required. The first run downloads the selected model.
"""
from __future__ import annotations
import argparse, json, subprocess
from pathlib import Path

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--model", default="small", choices=["tiny","base","small","medium","large-v3"])
    ap.add_argument("--language", default="auto", help="auto, ar, fr, en, etc.")
    ap.add_argument("--device", default="cpu", choices=["cpu","cuda"])
    ap.add_argument("--compute-type", default="int8", choices=["int8","float16","int8_float16","float32"])
    args=ap.parse_args()
    if not args.input.exists(): raise SystemExit(f"Input not found: {args.input}")
    args.output.mkdir(parents=True,exist_ok=True)
    audio=args.output/"audio-16k-mono.wav"
    subprocess.run(["ffmpeg","-y","-i",str(args.input),"-vn","-ac","1","-ar","16000","-c:a","pcm_s16le",str(audio)],check=True)
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise SystemExit("Missing Faster-Whisper. Install requirements-audio.txt first.")
    model=WhisperModel(args.model,device=args.device,compute_type=args.compute_type)
    lang=None if args.language=="auto" else args.language
    segments,info=model.transcribe(str(audio),language=lang,vad_filter=True,word_timestamps=True)
    rows=[]
    srt=[]
    for i,seg in enumerate(segments,1):
        rows.append({"id":i,"start":round(seg.start,3),"end":round(seg.end,3),"text":seg.text.strip(),
                     "words":[{"start":round(w.start,3),"end":round(w.end,3),"word":w.word} for w in (seg.words or [])]})
        def stamp(t):
            ms=int(t*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); sec,ms=divmod(ms,1000)
            return f"{h:02}:{m:02}:{sec:02},{ms:03}"
        srt += [str(i),f"{stamp(seg.start)} --> {stamp(seg.end)}",seg.text.strip(),""] 
    result={"model":args.model,"language":info.language,"language_probability":info.language_probability,"segments":rows}
    (args.output/"transcript.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    (args.output/"transcript.srt").write_text("\n".join(srt),encoding="utf-8")
    print(json.dumps({"status":"completed","language":info.language,"segments":len(rows),"output":str(args.output.resolve())},ensure_ascii=False))
if __name__=="__main__": main()
