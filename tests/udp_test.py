"""End-to-end: start main.py, send simulated scans over UDP, check the PNG."""
import os, subprocess, sys, time, socket, tempfile, math
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "neato_map", "app"))
sys.argv = ["sim", "300"]
src = open(os.path.join(here, "sim.py")).read().split("step = float")[0]
exec(src)
from protocol import build_packet
tmp = tempfile.mkdtemp()
env = dict(os.environ, NEATO_MAP_DATA=tmp, NEATO_MAP_OUT=os.path.join(tmp, "www"), NEATO_MAP_REC=os.path.join(tmp, "rec"))
with open(os.path.join(tmp, "options.json"), "w") as f:
    f.write('{"udp_port": 17781, "save_interval_s": 1}')
p = subprocess.Popen([sys.executable, os.path.join(here, "..", "neato_map", "app", "main.py")], env=env)
time.sleep(1.5)
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
rng = np.random.default_rng(2)
for (x, y, th) in traj(300)[:40]:
    s.sendto(build_packet("vacuum1", scan(x, y, th, rng)), ("127.0.0.1", 17781))
    time.sleep(0.05)
time.sleep(2.5)
p.terminate(); p.wait()
png = os.path.join(tmp, "www", "vacuum1_map.png")
state = os.path.join(tmp, "maps", "vacuum1.npz")
assert os.path.exists(png) and os.path.exists(state), "no output"
print("OK", png, os.path.getsize(png), "bytes")
