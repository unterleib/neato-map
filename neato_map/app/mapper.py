"""Occupancy-grid mapping with scan-to-map matching for the Neato LDS.

Coordinates: millimetres, x forward from the dock, y to the left, theta in
radians counter-clockwise. The dock is the map origin, because every cleaning
run starts there.
"""

from __future__ import annotations

import math
import time

import numpy as np

L_OCC = 0.85     # log-odds added to a hit cell
L_FREE = -0.35   # log-odds added to a cell a beam passed through
L_MIN, L_MAX = -4.0, 6.0
MIN_RANGE_MM = 150
MAX_RANGE_MM = 4500   # long returns are noisy and the main source of ghost walls
MIN_HITS = 3          # a cell needs this many scans hitting it to be drawn as a wall
SPIKE_MM = 250        # a point this far from both angular neighbours is an outlier
WHEELBASE_MM = 241.0
ACCEPT_SCORE = 0.5   # mean likelihood needed to trust a match
GOOD_SCORE = 0.6     # below this, also search all headings
GLOBAL_SCORE = 0.7   # a wide-search match must reach this


def _box_blur(a: np.ndarray, r: int) -> np.ndarray:
    """Separable box blur with an integral image (no scipy needed)."""
    if r <= 0:
        return a
    k = 2 * r + 1
    p = np.pad(a, r, mode="constant")
    c = np.cumsum(p, axis=0)
    c = np.vstack([np.zeros((1, c.shape[1]), c.dtype), c])
    v = (c[k:] - c[:-k])
    c = np.cumsum(v, axis=1)
    c = np.hstack([np.zeros((c.shape[0], 1), c.dtype), c])
    return (c[:, k:] - c[:, :-k]) / (k * k)


class RobotMap:
    def __init__(self, name: str, size_m: int, res_mm: int):
        self.name = name
        self.res = float(res_mm)
        self.n = int(size_m * 1000 / res_mm)
        self.grid = np.zeros((self.n, self.n), np.float32)
        self.hits = np.zeros((self.n, self.n), np.uint8)   # scans that hit each cell
        self.pose = np.zeros(3)            # x, y, theta
        self.vel = (0.0, 0.0)              # last accepted move, mm
        self.path: list[tuple[float, float]] = []
        self.last_packet = 0.0
        self.last_odom: tuple[int, int] | None = None
        self.scans = 0
        self.matched = 0
        self.last_score = 0.0
        self._field: np.ndarray | None = None
        self._field_age = 0

    # ---- grid helpers -------------------------------------------------
    def to_cell(self, x: np.ndarray, y: np.ndarray):
        c = self.n // 2
        return (np.round(x / self.res).astype(np.int32) + c,
                np.round(y / self.res).astype(np.int32) + c)

    def _likelihood(self) -> np.ndarray:
        if self._field is None or self._field_age > 0:
            occ = (self.grid > 0.6).astype(np.float32)
            f = np.maximum(occ, _box_blur(occ, 1) * 0.8)
            f = np.maximum(f, _box_blur(occ, 2) * 0.5)
            self._field = f
            self._field_age = 0
        return self._field

    def known_cells(self) -> int:
        return int(np.count_nonzero(np.abs(self.grid) > 0.5))

    # ---- run handling -------------------------------------------------
    def start_run(self):
        self.pose[:] = 0.0
        self.vel = (0.0, 0.0)
        self.path = [(0.0, 0.0)]
        self.last_odom = None

    # ---- main update --------------------------------------------------
    def update(self, dist_mm: np.ndarray, angle_offset_deg: float,
               search_mm: float, search_deg: float,
               odom: tuple[int, int] | None = None,
               pose_hint: tuple[float, float, float] | None = None) -> dict:
        """dist_mm: 360 distances indexed by LDS angle in degrees, 0 = invalid."""
        self.scans += 1
        ang = np.deg2rad(np.arange(360) + angle_offset_deg)
        dist_mm = self._despike(dist_mm)
        ok = (dist_mm >= MIN_RANGE_MM) & (dist_mm <= MAX_RANGE_MM)
        d = dist_mm[ok].astype(np.float64)
        a = ang[ok]
        if d.size < 40:
            return {"ok": False, "reason": "too few points", "points": int(d.size)}
        px, py = d * np.cos(a), d * np.sin(a)

        # prediction
        pred = self.pose.copy()
        wide = 1.0
        if pose_hint is not None:
            pred[:] = pose_hint
            wide = 0.5
        elif odom is not None and self.last_odom is not None:
            dl = odom[0] - self.last_odom[0]
            dr = odom[1] - self.last_odom[1]
            ds, dth = (dl + dr) / 2.0, (dr - dl) / WHEELBASE_MM
            th = pred[2] + dth / 2.0
            pred[0] += ds * math.cos(th)
            pred[1] += ds * math.sin(th)
            pred[2] += dth
            wide = 0.5
        else:
            # no odometry: assume she keeps going like she did last time
            pred[0] += self.vel[0]
            pred[1] += self.vel[1]
        if odom is not None:
            self.last_odom = odom

        # nothing on the map yet: this scan defines it
        first = not bool((self.grid > 0.6).any())
        if first:
            best, score = pred, 1.0
        else:
            best, score = self._match(px, py, pred, search_mm * wide, search_deg * wide)
            if score < GOOD_SCORE:
                # she probably turned a lot between scans: try every heading
                for start in (pred, self.pose):
                    b2, s2 = self._match(px, py, start, search_mm * 2, 180.0, coarse_deg=3.0)
                    # a wide search finds look-alike spots, so demand a clearly better fit
                    if s2 > max(score + 0.1, GLOBAL_SCORE):
                        best, score = b2, s2
        self.last_score = score
        accepted = first or score >= ACCEPT_SCORE
        if accepted:
            self.vel = (best[0] - self.pose[0], best[1] - self.pose[1])
            self.pose = best
            self.matched += 1
            self._integrate(px, py, self.pose)
            self.path.append((self.pose[0], self.pose[1]))
            if len(self.path) > 5000:
                self.path = self.path[-5000:]
        elif odom is not None or pose_hint is not None:
            self.pose = pred          # dead reckoning until scans match again
            self.vel = (0.0, 0.0)
        else:
            self.vel = (0.0, 0.0)
        return {"ok": accepted, "score": round(score, 3), "points": int(d.size),
                "pose": [round(self.pose[0]), round(self.pose[1]),
                         round(math.degrees(self.pose[2]), 1)]}

    @staticmethod
    def _despike(dist_mm: np.ndarray) -> np.ndarray:
        """Zero out isolated points: far from both neighbours in angle.

        Echoes and stray reflections show up as single beams that disagree with
        the beams on both sides; real walls and obstacles span several beams.
        """
        d = dist_mm.astype(np.int32)
        prev, nxt = np.roll(d, 1), np.roll(d, -1)
        valid = d > 0
        far_prev = (prev == 0) | (np.abs(d - prev) > SPIKE_MM)
        far_next = (nxt == 0) | (np.abs(d - nxt) > SPIKE_MM)
        out = dist_mm.copy()
        out[valid & far_prev & far_next] = 0
        return out

    def _match(self, px, py, pred, search_mm, search_deg, coarse_deg=2.0):
        field = self._likelihood()
        n = self.n
        centre = n // 2
        best = (-1.0, pred.copy())

        def search(th0, dth_list, x0, y0, half_cells, step_cells):
            nonlocal best
            offs = np.arange(-half_cells, half_cells + 1, step_cells)
            for dth in dth_list:
                th = th0 + dth
                c, s = math.cos(th), math.sin(th)
                wx = px * c - py * s
                wy = px * s + py * c
                gx = np.round((wx + x0) / self.res).astype(np.int32) + centre
                gy = np.round((wy + y0) / self.res).astype(np.int32) + centre
                # all translations at once: (T, T, P)
                X = gx[None, None, :] + offs[:, None, None, None].reshape(-1, 1, 1)
                Y = gy[None, None, :] + offs[None, :, None]
                X = np.broadcast_to(X, (offs.size, offs.size, gx.size))
                Y = np.broadcast_to(Y, (offs.size, offs.size, gx.size))
                inside = (X >= 0) & (X < n) & (Y >= 0) & (Y < n)
                vals = np.where(inside, field[np.clip(Y, 0, n - 1), np.clip(X, 0, n - 1)], 0.0)
                sc = vals.mean(axis=2)
                i, j = np.unravel_index(int(np.argmax(sc)), sc.shape)
                if sc[i, j] > best[0]:
                    best = (float(sc[i, j]),
                            np.array([x0 + offs[i] * self.res, y0 + offs[j] * self.res, th]))

        # coarse: 2-cell steps, 2 degree steps
        half = max(2, int(search_mm / self.res))
        dths = np.deg2rad(np.arange(-search_deg, search_deg + 0.1, coarse_deg))
        search(pred[2], dths, pred[0], pred[1], half, 2)
        # fine around the coarse best: 1-cell steps, 0.5 degree steps
        b = best[1]
        search(b[2], np.deg2rad(np.arange(-2.0, 2.01, 0.5)), b[0], b[1], 3, 1)
        pose = best[1]
        pose[2] = (pose[2] + math.pi) % (2 * math.pi) - math.pi
        return pose, best[0]

    def _integrate(self, px, py, pose):
        c, s = math.cos(pose[2]), math.sin(pose[2])
        wx = px * c - py * s + pose[0]
        wy = px * s + py * c + pose[1]
        n = self.n
        # free space: sample each beam every half cell, stop one cell short
        steps = np.ceil(np.hypot(wx - pose[0], wy - pose[1]) / (self.res / 2)).astype(int)
        m = int(steps.max())
        t = np.arange(m)[None, :] / np.maximum(steps[:, None], 1)
        valid = t < (1.0 - self.res / np.maximum(np.hypot(px, py), 1.0))[:, None]
        fx = pose[0] + (wx - pose[0])[:, None] * t
        fy = pose[1] + (wy - pose[1])[:, None] * t
        cx, cy = self.to_cell(fx[valid], fy[valid])
        keep = (cx >= 0) & (cx < n) & (cy >= 0) & (cy < n)
        free = np.unique(cy[keep] * n + cx[keep])
        g = self.grid.reshape(-1)
        g[free] += L_FREE
        hx, hy = self.to_cell(wx, wy)
        keep = (hx >= 0) & (hx < n) & (hy >= 0) & (hy < n)
        hits = np.unique(hy[keep] * n + hx[keep])
        g[hits] += L_OCC - L_FREE * np.isin(hits, free)
        h = self.hits.reshape(-1)
        h[hits] = np.minimum(h[hits], 254) + 1
        np.clip(self.grid, L_MIN, L_MAX, out=self.grid)
        self._field_age += 1

    # ---- persistence --------------------------------------------------
    def save(self, path: str):
        np.savez_compressed(path, grid=self.grid, hits=self.hits, res=self.res,
                            pose=self.pose, last_packet=self.last_packet,
                            path=np.array(self.path[-5000:], np.float32).reshape(-1, 2))

    def load(self, path: str) -> bool:
        try:
            z = np.load(path)
            if float(z["res"]) != self.res or z["grid"].shape != self.grid.shape:
                return False
            self.grid = z["grid"].astype(np.float32)
            self.hits = (z["hits"].astype(np.uint8) if "hits" in z.files
                         else (self.grid > 0.6).astype(np.uint8) * MIN_HITS)
            self._field = None
            # keep the run going across an add-on restart (otherwise the pose
            # would restart at the dock wherever the robot really is)
            if "pose" in z.files:
                self.pose = z["pose"].astype(np.float64)
                self.last_packet = float(z["last_packet"])
                self.path = [tuple(p) for p in z["path"].tolist()]
            return True
        except (OSError, KeyError, ValueError):
            return False
