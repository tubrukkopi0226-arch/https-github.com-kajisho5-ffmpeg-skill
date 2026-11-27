#!/usr/bin/env python3
"""Generate Indonesian SRT captions with optional faster-whisper (local model)."""
import argparse, sys
from pathlib import Path

def timestamp(seconds):
    ms=round(seconds*1000)
    h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def main():
    ap=argparse.ArgumentParser(description="Local speech-to-text and SRT export using faster-whisper.")
    ap.add_argument("input",type=Path); ap.add_argument("output",type=Path)
    ap.add_argument("--model",default="small",choices=["tiny","base","small","medium","large-v3"])
    ap.add_argument("--language",default="id",help="Language code; default Indonesian (id)")
    ap.add_argument("--device",default="cpu",choices=["cpu","cuda"])
    ap.add_argument("--compute-type",default="int8",help="faster-whisper compute type")
    args=ap.parse_args()
    if not args.input.is_file(): sys.exit("Input media file not found.")
    if args.output.exists(): sys.exit("Output exists; choose another filename.")
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("Install dependency first: pip install faster-whisper")
    print(f"Loading {args.model} model on {args.device}...")
    model=WhisperModel(args.model,device=args.device,compute_type=args.compute_type)
    segments,info=model.transcribe(str(args.input),language=args.language, vad_filter=True)
    lines=[]
    for i,seg in enumerate(segments,1):
        text=seg.text.strip()
        if text:
            lines += [str(i),f"{timestamp(seg.start)} --> {timestamp(seg.end)}",text,""]
    args.output.write_text("\n".join(lines),encoding="utf-8")
    print(f"Language: {info.language} | SRT saved: {args.output}")

if __name__=="__main__": main()
