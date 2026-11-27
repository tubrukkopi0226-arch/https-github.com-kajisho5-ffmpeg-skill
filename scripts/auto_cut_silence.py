#!/usr/bin/env python3
"""Detect long pauses and remove them with FFmpeg, retaining short padding."""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(description="Remove long silent gaps while preserving natural pause padding.")
    ap.add_argument("input",type=Path); ap.add_argument("output",type=Path)
    ap.add_argument("--threshold",default="-35dB",help="Silence threshold, e.g. -35dB")
    ap.add_argument("--min-silence",type=float,default=0.65,help="Minimum silence duration to cut")
    ap.add_argument("--padding",type=float,default=0.12,help="Keep this much silence on each side")
    args=ap.parse_args()
    for exe in ("ffmpeg","ffprobe"):
        if not shutil.which(exe): sys.exit(f"{exe} not found in PATH")
    if not args.input.is_file(): sys.exit("Input file not found")
    if args.input.resolve()==args.output.resolve(): sys.exit("Refusing to overwrite source")
    if args.output.exists(): sys.exit("Output exists; choose a different name")
    if args.min_silence<=0 or args.padding<0: sys.exit("Invalid silence duration/padding")
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type","-of","json",str(args.input)],check=True,capture_output=True,text=True)
    meta=json.loads(probe.stdout); duration=float(meta["format"]["duration"])
    if not any(s.get("codec_type")=="audio" for s in meta.get("streams",[])):
        sys.exit("No audio stream; silence detection requires audio.")
    detect=["ffmpeg","-hide_banner","-i",str(args.input),"-af",f"silencedetect=noise={args.threshold}:d={args.min_silence}","-f","null","-"]
    result=subprocess.run(detect,capture_output=True,text=True)
    logs=result.stderr
    starts=[float(x) for x in re.findall(r"silence_start: ([0-9.]+)",logs)]
    ends=[float(x) for x in re.findall(r"silence_end: ([0-9.]+)",logs)]
    silences=[]
    for i,s in enumerate(starts):
        e=ends[i] if i<len(ends) else duration
        silences.append((max(0,s),min(duration,e)))
    keep=[]; cursor=0.0
    for s,e in silences:
        cut_s=min(e,s+args.padding); cut_e=max(s,e-args.padding)
        if cut_s>cursor: keep.append((cursor,cut_s))
        cursor=max(cursor,cut_e)
    if cursor<duration: keep.append((cursor,duration))
    keep=[(s,e) for s,e in keep if e-s>0.04]
    if not keep: sys.exit("No meaningful audio/video left after detection; abort.")
    print(f"Duration: {duration:.2f}s | silence intervals: {len(silences)} | kept segments: {len(keep)}")
    # Build one concat graph. Reset timestamps for each segment and concatenate A/V.
    graph=[]
    for i,(s,e) in enumerate(keep):
        graph.append(f"[0:v]trim=start={s:.6f}:end={e:.6f},setpts=PTS-STARTPTS[v{i}]")
        graph.append(f"[0:a]atrim=start={s:.6f}:end={e:.6f},asetpts=PTS-STARTPTS[a{i}]")
    inputs="".join(f"[v{i}][a{i}]" for i in range(len(keep)))
    graph.append(f"{inputs}concat=n={len(keep)}:v=1:a=1[outv][outa]")
    cmd=["ffmpeg","-hide_banner","-y","-i",str(args.input),"-filter_complex",";".join(graph),"-map","[outv]","-map","[outa]","-c:v","libx264","-preset","medium","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",str(args.output)]
    subprocess.run(cmd,check=True)
    check=subprocess.run(["ffmpeg","-v","error","-i",str(args.output),"-f","null","-"],check=True)
    outp=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(args.output)],check=True,capture_output=True,text=True)
    print(f"Verified output duration: {float(outp.stdout):.2f}s | {args.output}")

if __name__=="__main__": main()
