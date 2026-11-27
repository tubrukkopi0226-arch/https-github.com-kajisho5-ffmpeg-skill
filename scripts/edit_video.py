#!/usr/bin/env python3
"""Plan-based FFmpeg renderer: safely applies a JSON edit plan."""
import argparse, json, shutil, subprocess, sys
from pathlib import Path

SIZES={"vertical":[1080,1920],"landscape":[1920,1080],"square":[1080,1080]}

def run(cmd):
    print("+", " ".join(map(str,cmd)))
    subprocess.run(cmd,check=True)

def main():
    p=argparse.ArgumentParser(description="Apply a declarative video edit plan.")
    p.add_argument("input",type=Path); p.add_argument("output",type=Path)
    p.add_argument("--plan",type=Path,required=True,help="JSON edit plan")
    args=p.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("FFmpeg/FFprobe not found. Install them and add to PATH.")
    if not args.input.is_file() or not args.plan.is_file(): sys.exit("Input or plan file missing.")
    if args.output.resolve()==args.input.resolve(): sys.exit("Refusing to overwrite source.")
    if args.output.exists(): sys.exit("Output exists; choose a new filename.")
    plan=json.loads(args.plan.read_text(encoding="utf-8"))
    size=SIZES.get(plan.get("format","vertical"))
    if not size: sys.exit("format must be vertical, landscape, or square")
    filters=[]
    w,h=size
    filters.append(f"scale={w}:{h}:force_original_aspect_ratio=increase")
    filters.append(f"crop={w}:{h}")
    filters.append("setsar=1")
    if plan.get("zoom",False):
        filters.append("scale=iw*1.04:ih*1.04,crop=iw:ih")
    if plan.get("subtitles"):
        sub=Path(plan["subtitles"])
        if not sub.is_file(): sys.exit(f"Subtitle file missing: {sub}")
        filters.append(f"subtitles='{sub.as_posix()}'")
    start=plan.get("start",0)
    duration=plan.get("duration")
    if start<0 or (duration is not None and duration<=0): sys.exit("Invalid start/duration")
    cmd=["ffmpeg","-hide_banner","-y"]
    if start: cmd += ["-ss",str(start)]
    cmd += ["-i",str(args.input)]
    if duration: cmd += ["-t",str(duration)]
    if plan.get("music"):
        music=Path(plan["music"])
        if not music.is_file(): sys.exit("Music file does not exist.")
        cmd += ["-i",str(music)]
        # Duck original dialogue if enabled, otherwise music-only mix at conservative level.
        if plan.get("mix_original_audio",True):
            cmd += ["-filter_complex",f"[0:a]volume=1.0[a0];[1:a]volume=0.18[a1];[a0][a1]amix=inputs=2:duration=first:dropout_transition=2[aout]","-map","0:v","-map","[aout]"]
        else:
            cmd += ["-map","0:v","-map","1:a"]
    if filters: cmd += ["-vf", ",".join(filters)]
    if plan.get("normalize_audio",False) and not plan.get("music"):
        cmd += ["-af","loudnorm=I=-14:TP=-1.0:LRA=11"]
    cmd += ["-c:v","libx264","-preset","medium","-crf",str(plan.get("crf",21)),"-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",str(args.output)]
    run(cmd)
    probe=["ffprobe","-v","error","-show_entries","format=duration","-show_entries","stream=codec_type,width,height","-of","json",str(args.output)]
    result=subprocess.run(probe,check=True,capture_output=True,text=True)
    meta=json.loads(result.stdout)
    print("VERIFICATION:",json.dumps(meta,indent=2))
    run(["ffmpeg","-v","error","-i",str(args.output),"-f","null","-"])
    print("RENDER OK:",args.output)

if __name__=="__main__": main()
