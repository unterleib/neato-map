#!/usr/bin/env python3
"""Print conversation line lengths for the HA dialogue table.

Usage: python3 tools/line_lengths.py <dir with 0DDL.mp3 files> [<second dir>]
Give one robot's /MP3 folder, or both robots' folders. Prints, per dialogue,
the [robot, line, seconds] list for homeassistant/conversations.yaml. robot is
1 for files from the first folder, 2 for the second. Needs ffprobe (ffmpeg).
"""
import pathlib
import re
import subprocess
import sys


def length(f):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(f)],
        capture_output=True, text=True, check=True).stdout
    return round(float(out), 1)


def main(dirs):
    lines = {}
    for robot, d in enumerate(dirs, 1):
        for f in sorted(pathlib.Path(d).glob("*.mp3")):
            m = re.fullmatch(r"0(\d\d)(\d)", f.stem)
            if not m:
                continue
            lines.setdefault(int(m[1]), []).append(
                (int(m[2]), robot, length(f)))
    for dd in sorted(lines):
        items = sorted(lines[dd])
        body = ", ".join(f"[{r}, {ln}, {s}]" for ln, r, s in items)
        print(f"    {dd}: [{body}]")


if __name__ == "__main__":
    if not 2 <= len(sys.argv) <= 3:
        sys.exit(__doc__)
    main(sys.argv[1:])
