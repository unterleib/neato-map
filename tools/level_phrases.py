#!/usr/bin/env python3
"""Level spoken phrase MP3s to the same loudness as the tunes on the SD card.

Usage:  python3 tools/level_phrases.py <raw_dir> <sd_dir> [target_lufs] [--theme NN]
  <raw_dir>  folder with 001.mp3, 002.mp3 ... (raw TTS output)
  <sd_dir>   output (DFPlayer layout):
             default:     02/NNN.mp3 and ADVERT/0NNN.mp3
             --theme NN:  NN/1KK.mp3 and ADVERT/NNKK.mp3 (docs/themes.md)
Needs ffmpeg. Target default -12.5 LUFS (what the tunes in /01 measure).
Chain: 120 Hz high-pass, 4:1 compressor, gain, limiter at -1 dBFS,
44.1 kHz mono 128 kbit/s. Gain is found iteratively because a single-pass
loudnorm is unreliable on clips shorter than 3 s.
"""
import argparse, glob, os, re, shutil, subprocess

BASE = "highpass=f=120,acompressor=threshold=-24dB:ratio=4:attack=5:release=80:makeup=1"

def lufs(path, chain=None):
    af = (chain + "," if chain else "") + "ebur128=peak=true"
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", af, "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])

def level(src, out, target, base=BASE, pre_input=()):
    """Write src to out at target LUFS. pre_input: extra ffmpeg input options."""
    gain = 0.0
    for _ in range(4):
        chain = f"{base},volume={gain}dB,alimiter=limit=0.89:level=false"
        measured = lufs(src, chain)
        if abs(measured - target) < 0.4:
            break
        gain += target - measured
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *pre_input, "-i", src,
                    "-af", chain, "-ar", "44100", "-ac", "1", "-b:a", "128k", out], check=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("sd")
    ap.add_argument("target", nargs="?", type=float, default=-12.5)
    ap.add_argument("--theme", type=int, help="theme folder 10-29 (docs/themes.md)")
    a = ap.parse_args()
    if a.theme is not None and not 10 <= a.theme <= 29:
        ap.error("--theme must be 10-29")
    folder = f"{a.theme:02d}" if a.theme else "02"
    os.makedirs(os.path.join(a.sd, folder), exist_ok=True)
    os.makedirs(os.path.join(a.sd, "ADVERT"), exist_ok=True)
    srcs = sorted(glob.glob(os.path.join(a.raw, "*.mp3")))
    if a.theme and len(srcs) > 99:
        ap.error("at most 99 phrases per theme")
    for i, src in enumerate(srcs, 1):
        if a.theme:
            out = os.path.join(a.sd, folder, f"{100 + i:03d}.mp3")
            adv = os.path.join(a.sd, "ADVERT", f"{a.theme * 100 + i:04d}.mp3")
        else:
            out = os.path.join(a.sd, "02", f"{i:03d}.mp3")
            adv = os.path.join(a.sd, "ADVERT", f"{i:04d}.mp3")
        level(src, out, a.target)
        shutil.copy(out, adv)
        print(f"{os.path.relpath(out, a.sd)} + {os.path.relpath(adv, a.sd)} <- "
              f"{os.path.basename(src)}  {lufs(out):.1f} LUFS")

if __name__ == "__main__":
    main()
