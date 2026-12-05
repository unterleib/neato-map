#!/usr/bin/env python3
"""Turn music files into DFPlayer tunes at the same loudness as everything else.

Usage:  python3 tools/level_tunes.py <raw_dir> <sd_dir> --folder NN [--min-seconds 180]
  <raw_dir>  music files (mp3/wav/ogg/flac/m4a), used in sorted name order
  <sd_dir>   output: NN/001.mp3, 002.mp3 ... (01 = default tunes, 10-29 = themes)
  --min-seconds  short pieces (e.g. a 20 s song) are repeated until at least
                 this long, so the robot does not jump between tracks constantly
Needs ffmpeg. -12.5 LUFS, peaks below -1 dBFS, 44.1 kHz mono 128 kbit/s.
Only use music you may use: public-domain compositions in public-domain or
CC0 recordings, or your own renders (docs/themes.md).
"""
import argparse, glob, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from level_phrases import level, lufs

def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return float(out.strip() or 0)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("sd")
    ap.add_argument("--folder", type=int, required=True)
    ap.add_argument("--min-seconds", type=float, default=180)
    ap.add_argument("--target", type=float, default=-12.5)
    a = ap.parse_args()
    if not (a.folder == 1 or 10 <= a.folder <= 29):
        ap.error("--folder must be 1 or 10-29")
    outdir = os.path.join(a.sd, f"{a.folder:02d}")
    os.makedirs(outdir, exist_ok=True)
    exts = ("*.mp3", "*.wav", "*.ogg", "*.flac", "*.m4a")
    srcs = sorted(p for e in exts for p in glob.glob(os.path.join(a.raw, e)))
    if len(srcs) > 99:
        ap.error("at most 99 tunes per folder")
    for i, src in enumerate(srcs, 1):
        d = duration(src)
        loops = max(0, int(-(-a.min_seconds // d)) - 1) if d > 0 else 0
        out = os.path.join(outdir, f"{i:03d}.mp3")
        base = "highpass=f=60"
        level(src, out, a.target, base=base, pre_input=("-stream_loop", str(loops)))
        print(f"{os.path.relpath(out, a.sd)} <- {os.path.basename(src)}  "
              f"{d:.0f} s x{loops + 1}  {lufs(out):.1f} LUFS")

if __name__ == "__main__":
    main()
