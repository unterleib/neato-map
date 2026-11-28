"""Simulated apartment + robot to check the mapper. Run: python3 tests/sim.py [step_mm]"""
import math, sys, os, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "neato_map", "app"))
from mapper import RobotMap
from protocol import build_packet, parse_packet
from render import render_png

# walls as segments (mm): two rooms + hallway, a table and a sofa
W = [((-500,-1500),(4500,-1500)),((4500,-1500),(4500,2500)),((4500,2500),(2200,2500)),
     ((1400,2500),(-500,2500)),((-500,2500),(-500,-1500)),
     ((2200,2500),(2200,6000)),((1400,2500),(1400,4000)),((1400,4000),(-2500,4000)),
     ((-2500,4000),(-2500,6500)),((-2500,6500),(2200,6500)),((2200,6000),(2200,6500)),
     ((2600,0),(3200,0)),((3200,0),(3200,600)),((3200,600),(2600,600)),((2600,600),(2600,0)),
     ((-2000,5800),(-600,5800)),((-600,5800),(-600,6500))]
segs = np.array([[a[0],a[1],b[0],b[1]] for a,b in W], float)

def scan(x, y, th, rng):
    out = np.zeros(360, np.uint16)
    for i in range(360):
        a = th + math.radians(i)
        dx, dy = math.cos(a), math.sin(a)
        best = 1e9
        for x1,y1,x2,y2 in segs:
            ex, ey = x2-x1, y2-y1
            den = dx*ey - dy*ex
            if abs(den) < 1e-9: continue
            t = ((x1-x)*ey - (y1-y)*ex)/den
            u = ((x1-x)*dy - (y1-y)*dx)/den
            if t > 0 and 0 <= u <= 1: best = min(best, t)
        if best < 5000 and rng.random() > 0.15:
            out[i] = int(best + rng.normal(0, 15))
    return out

TURN_DEG = float(os.environ.get('TURN_DEG','60'))
# trajectory: dock (0,0) facing +x, loop through room 1, hallway, room 2, back
wp = [(0,0),(1000,0),(3800,-900),(3800,1900),(1800,2000),(1800,3500),(1800,5200),(-1800,5200),(-1800,4600),(1800,4600),(1800,2000),(0,800),(0,0)]
def traj(step):
    pts=[]; last=0.0
    turn=math.radians(TURN_DEG)
    for (x1,y1),(x2,y2) in zip(wp,wp[1:]):
        L=math.hypot(x2-x1,y2-y1); n=max(1,int(L/step)); th=math.atan2(y2-y1,x2-x1)
        dth=(th-last+math.pi)%(2*math.pi)-math.pi
        m=int(abs(dth)/turn)
        for k in range(1,m+1): pts.append((x1,y1,last+dth*k/(m+1)))
        last=th
        for k in range(n): pts.append((x1+(x2-x1)*k/n, y1+(y2-y1)*k/n, th))
    return pts

TURN_DEG = float(os.environ.get('TURN_DEG','60'))
step = float(sys.argv[1]) if len(sys.argv)>1 else 300
use_odom = len(sys.argv)>2 and sys.argv[2]=="odom"
rng = np.random.default_rng(1)
r = RobotMap("vacuum1", 40, 50); r.start_run()
errs=[]; t0=time.time(); left=right=0.0; prev=None
for (x,y,th) in traj(step):
    odom=None
    if prev and use_odom:
        ds=math.hypot(x-prev[0],y-prev[1])*(1+rng.normal(0,0.03)); dth=(th-prev[2]+math.pi)%(2*math.pi)-math.pi
        left+=ds-dth*120.5; right+=ds+dth*120.5
    if use_odom: odom=(int(left),int(right))
    prev=(x,y,th)
    p = parse_packet(build_packet("vacuum1", scan(x,y,th,rng), odom=odom))
    res = r.update(p.dist_mm, 0, 400, 20, odom=p.odom)
    errs.append(math.hypot(r.pose[0]-x, r.pose[1]-y))
print(f"step {step} mm odom={use_odom}: scans {r.scans} matched {r.matched} mean err {np.mean(errs):.0f} mm max {np.max(errs):.0f} mm, {1000*(time.time()-t0)/r.scans:.0f} ms/scan")
render_png(r, f"sim_{int(step)}.png")
