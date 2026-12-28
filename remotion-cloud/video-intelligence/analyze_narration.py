#!/usr/bin/env python3
"""Turn Whisper word/segment timestamps into narration beats aligned to detected scenes.

This is deterministic timing and text-structure analysis, not a claim of deep semantic
understanding. The transcript is preserved verbatim so a later language-model review
can interpret story meaning without losing timing evidence.
"""
from __future__ import annotations
import argparse, json, re
from pathlib import Path

END_RE = re.compile(r'(?<=[.!?؟。])\s+')
CLAUSE_RE = re.compile(r'(?<=[,;:،؛])\s+')

def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def split_text(text: str):
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    return [x.strip() for x in END_RE.split(text) if x.strip()]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--transcript", required=True, type=Path)
    ap.add_argument("--visual", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--max-beat-seconds", type=float, default=8.0)
    args=ap.parse_args()
    tr=load(args.transcript); visual=load(args.visual)
    words=[]
    for seg in tr.get("segments", []):
        for w in seg.get("words", []):
            words.append({"start":float(w["start"]),"end":float(w["end"]),"text":w["word"]})
    # Preserve Whisper segment timings if word timestamps are unavailable.
    if not words:
        for seg in tr.get("segments", []):
            words.append({"start":float(seg["start"]),"end":float(seg["end"]),"text":seg["text"]})
    words.sort(key=lambda x:x["start"])
    scenes=visual.get("scenes", [])
    beats=[]
    current=[]
    def flush():
        if not current: return
        start=current[0]["start"]; end=current[-1]["end"]
        txt="".join(w["text"] for w in current).strip()
        overlaps=[]
        for sc in scenes:
            a=max(start,float(sc["start_seconds"])); b=min(end,float(sc["end_seconds"]))
            if b>a: overlaps.append({"scene_id":sc["scene"],"overlap_seconds":round(b-a,3)})
        beats.append({"beat_id":len(beats)+1,"start_seconds":round(start,3),
          "end_seconds":round(end,3),"duration_seconds":round(end-start,3),
          "text":txt,"word_count":len(current),"visual_scene_overlaps":overlaps,
          "editorial_review":"Confirm meaning, emotion, emphasis and intended visual metaphor before production."})
        current.clear()
    for w in words:
        if current:
            gap=float(w["start"])-float(current[-1]["end"])
            elapsed=float(w["end"])-float(current[0]["start"])
            # Keep sentence boundaries and long pauses as beat boundaries.
            prev=current[-1]["text"]
            if gap>=0.75 or elapsed>=args.max_beat_seconds or re.search(r'[.!?؟。]$',prev):
                flush()
        current.append(w)
    flush()
    result={
      "engine":"AIVISOR Narration Structure Analyzer v1",
      "language":tr.get("language","unknown"),
      "language_probability":tr.get("language_probability"),
      "source_transcript":"transcript.json",
      "timing_source":"Whisper word timestamps; segment timestamps used only when word timestamps are unavailable",
      "beat_count":len(beats),
      "beats":beats,
      "limitations":[
        "Transcript text and timing are extracted automatically; proper nouns and punctuation may be wrong.",
        "Beat boundaries are structural timing suggestions, not verified semantic scene boundaries.",
        "Narrative meaning, emotion, sarcasm, metaphor and visual intent require editorial or language-model review."
      ]
    }
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"status":"completed","beats":len(beats),"output":str(args.output)},ensure_ascii=False))
if __name__=="__main__": main()
