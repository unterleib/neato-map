"""Make a test SD card layout for the DFPlayer with beep tones (needs numpy, ffmpeg).

python3 tests/sd_test_tones.py OUT_DIR [tunes=4] [phrases=20]
Tune N = N beeps then a short melody; phrase N = a low boop then N quick beeps,
so every file can be checked by ear. Writes OUT_DIR/01, /02 and /ADVERT.
"""
import os, subprocess, sys, tempfile, wave
import numpy as np

SR = 44100

def tone(f, d, a=0.5):
    t = np.arange(int(SR * d)) / SR
    return a * np.minimum(1, np.minimum(t, d - t) / 0.01) * np.sin(2 * np.pi * f * t)

def sil(d):
    return np.zeros(int(SR * d))

def mp3(x, path):
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        with wave.open(tmp.name, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp.name, "-ac", "1",
                        "-ar", "44100", "-b:a", "128k", "-map_metadata", "-1",
                        "-id3v2_version", "0", path], check=True)

def main():
    out = sys.argv[1]
    tunes = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    phrases = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    for d in ("01", "02", "ADVERT"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    melody = [523, 587, 659, 698, 784, 698, 659, 587] * 2
    for n in range(1, tunes + 1):
        p = [x for _ in range(n) for x in (tone(880, 0.15), sil(0.15))] + [sil(0.5)]
        p += [x for f in melody for x in (tone(f, 0.35, 0.4), sil(0.02))]
        mp3(np.concatenate(p), os.path.join(out, "01", f"{n:03d}.mp3"))
    for n in range(1, phrases + 1):
        p = [tone(330, 0.3), sil(0.15)]
        p += [x for _ in range(n) for x in (tone(1320, 0.07, 0.4), sil(0.07))]
        x = np.concatenate(p)
        mp3(x, os.path.join(out, "02", f"{n:03d}.mp3"))
        mp3(x, os.path.join(out, "ADVERT", f"{n:04d}.mp3"))

if __name__ == "__main__":
    main()
