"""Replay a recorded .rec file through the mapper: python3 tests/replay.py FILE [offset_deg]"""
import os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "neato_map", "app"))
from mapper import RobotMap
from protocol import parse_packet
from render import render_png
path = sys.argv[1]
off = float(sys.argv[2]) if len(sys.argv) > 2 else 0
r = RobotMap("replay", 40, 50); r.start_run()
last = None
with open(path, "rb") as f:
    while True:
        h = f.read(10)
        if len(h) < 10: break
        t, n = struct.unpack("<dH", h)
        p = parse_packet(f.read(n))
        if p is None: continue
        if last and t - last > 300: r.start_run()
        res = r.update(p.dist_mm, off, 400, 20, odom=p.odom, pose_hint=p.pose)
        print(f"{t - (last or t):5.2f}s {res}")
        last = t
render_png(r, "replay.png")
print("matched", r.matched, "of", r.scans, "-> replay.png")
