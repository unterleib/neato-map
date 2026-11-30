#!/usr/bin/env python3
"""Level spoken phrase MP3s to the same loudness as the tunes on the SD card.

Usage:  python3 tools/level_phrases.py <raw_dir> <sd_dir> [target_lufs]
  <raw_dir>  folder with 001.mp3, 002.mp3 ... (raw TTS output)
  <sd_dir>   output; gets 02/NNN.mp3 and ADVERT/0NNN.mp3 (DFPlayer layout)
Needs ffmpeg. Target default -12.5 LUFS (what the tunes in /01 measure).
Chain: 120 Hz high-pass, 4:1 compressor, gain, limiter at -1 dBFS,
44.1 kHz mono 128 kbit/s. Gain is found iteratively because a single-pass
loudnorm is unreliable on clips shorter than 3 s.
"""
import glob, os, re, shutil, subprocess, sys

def lufs(path, chain=None):
    af = (chain + "," if chain else "") + "ebur128=peak=true"
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", af, "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])

def main():
    raw, sd = sys.argv[1], sys.argv[2]
    target = float(sys.argv[3]) if len(sys.argv) > 3 else -12.5
    os.makedirs(os.path.join(sd, "02"), exist_ok=True)
    os.makedirs(os.path.join(sd, "ADVERT"), exist_ok=True)
    base = "highpass=f=120,acompressor=threshold=-24dB:ratio=4:attack=5:release=80:makeup=1"
    for i, src in enumerate(sorted(glob.glob(os.path.join(raw, "*.mp3"))), 1):
        gain = 0.0
        for _ in range(4):
            chain = f"{base},volume={gain}dB,alimiter=limit=0.89:level=false"
            measured = lufs(src, chain)
            if abs(measured - target) < 0.4:
                break
            gain += target - measured
        out = os.path.join(sd, "02", f"{i:03d}.mp3")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src,
                        "-af", chain, "-ar", "44100", "-ac", "1", "-b:a", "128k", out], check=True)
        shutil.copy(out, os.path.join(sd, "ADVERT", f"{i:04d}.mp3"))
        print(f"{i:03d} <- {os.path.basename(src)}  {lufs(out):.1f} LUFS")

if __name__ == "__main__":
    main()
