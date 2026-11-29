"""Render a RobotMap as a PNG: walls dark, floor white, unknown grey."""

from __future__ import annotations

import math
import os

import numpy as np
from PIL import Image, ImageDraw

from mapper import MIN_HITS

SCALE = 4            # output pixels per grid cell
MARGIN = 10          # cells around the known area
BG = (236, 236, 236)
FLOOR = (255, 255, 255)
WALL = (40, 44, 52)
PATH = (80, 160, 255)
ROBOT = (230, 70, 60)
DOCK = (40, 170, 90)


MIN_BLOB = 6      # wall pieces smaller than this many cells are dropped
FLOOR_REACH = 2   # a wall cell must have known floor within this many cells


def _dilate(a: np.ndarray, r: int) -> np.ndarray:
    p = np.pad(a, r)
    out = np.zeros_like(a)
    h, w = a.shape
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= p[r + dy:r + dy + h, r + dx:r + dx + w]
    return out


THIN_REL = 0.5    # a wall cell needs this share of the strongest cell next to it


def _thin(g: np.ndarray) -> np.ndarray:
    """Wall cells that are strong compared with their neighbourhood.

    Small drift between scans smears a wall over several cells; the middle of
    the smear has been hit most often, so keeping only cells that reach half of
    the local maximum thins thick, stepped walls toward one line.
    """
    r = 2
    p = np.pad(g, r, constant_values=0.0)
    h, w = g.shape
    mx = np.zeros_like(g)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            np.maximum(mx, p[r + dy:r + dy + h, r + dx:r + dx + w], out=mx)
    return (g > 0.6) & (g >= THIN_REL * mx)


LINE_TOL = 1.5      # cells: how far a wall cell may sit from its fitted line
LINE_MIN = 12       # cells: shortest stretch turned into a straight line
LINE_GAP = 3        # cells: gap allowed inside one stretch
MAX_LINES = 60
LONG_WALL = 30      # cells (1.5 m): the 'balanced' style only straightens stretches this long


def _fit_lines(wall: np.ndarray, line_min: int = LINE_MIN):
    """Find straight wall stretches (Hough, 1 degree steps).

    Returns (segments, rest): segments are ((x0, y0), (x1, y1)) in cell
    coordinates of the cropped wall mask, rest is the mask without the cells
    that were replaced by a segment.
    """
    ys, xs = np.nonzero(wall)
    pts = np.stack([xs, ys], 1).astype(np.float64)
    alive = np.ones(len(pts), bool)
    th = np.deg2rad(np.arange(0, 180, 1.0))
    cs, sn = np.cos(th), np.sin(th)
    segs = []
    for _ in range(MAX_LINES):
        idx = np.nonzero(alive)[0]
        if len(idx) < line_min:
            break
        rho = pts[idx, 0:1] * cs[None, :] + pts[idx, 1:2] * sn[None, :]
        rb = np.round(rho).astype(np.int32)
        rmin = int(rb.min())
        rb -= rmin
        acc = np.zeros((rb.max() + 1, len(th)), np.int32)
        np.add.at(acc, (rb, np.broadcast_to(np.arange(len(th)), rb.shape)), 1)
        # merge neighbouring rho bins so a 1-2 cell thick wall counts once
        acc3 = acc + np.roll(acc, 1, 0) + np.roll(acc, -1, 0)
        r0, t0 = np.unravel_index(int(np.argmax(acc3)), acc3.shape)
        if acc3[r0, t0] < line_min:
            break
        rho0 = float(r0 + rmin)
        d = pts[idx, 0] * cs[t0] + pts[idx, 1] * sn[t0] - rho0
        near = np.abs(d) <= LINE_TOL
        cand = idx[near]
        if len(cand) < line_min:
            alive[idx[np.argmax(near)] if near.any() else idx[0]] = False
            continue
        along = pts[cand, 0] * -sn[t0] + pts[cand, 1] * cs[t0]
        order = np.argsort(along)
        cand, along = cand[order], along[order]
        cuts = np.nonzero(np.diff(along) > LINE_GAP)[0] + 1
        used = False
        for run, a in zip(np.split(cand, cuts), np.split(along, cuts)):
            if a[-1] - a[0] >= line_min:
                q = pts[run]
                c = q.mean(0)
                u = np.linalg.svd(q - c, full_matrices=False)[2][0]   # least-squares direction
                t = (q - c) @ u
                p0 = c + u * (t.min() - 1.0)
                p1 = c + u * (t.max() + 1.0)
                segs.append((tuple(p0), tuple(p1)))
                alive[run] = False
                used = True
        if not used:
            alive[cand] = False
    rest = np.zeros_like(wall)
    rest[pts[alive, 1].astype(int), pts[alive, 0].astype(int)] = True
    return segs, rest


def _clean_walls(wall: np.ndarray, floor: np.ndarray) -> np.ndarray:
    """Keep only wall cells that border mapped floor and belong to a real piece.

    Ghost points sit outside the walls, where no beam ever saw floor, and show
    up as isolated dots or tiny blobs.
    """
    wall = wall & _dilate(floor, FLOOR_REACH)
    h, w = wall.shape
    seen = np.zeros_like(wall)
    keep = np.zeros_like(wall)
    for y, x in zip(*np.nonzero(wall)):
        if seen[y, x]:
            continue
        stack, blob = [(y, x)], []
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            blob.append((cy, cx))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and wall[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        if len(blob) >= MIN_BLOB:
            for cy, cx in blob:
                keep[cy, cx] = True
    return keep


def render_png(r, path: str, style: str = "detailed"):
    g = r.grid
    known = np.abs(g) > 0.5
    n = r.n
    c = n // 2
    if known.any():
        ys, xs = np.nonzero(known)
        x0, x1 = max(0, xs.min() - MARGIN), min(n, xs.max() + MARGIN + 1)
        y0, y1 = max(0, ys.min() - MARGIN), min(n, ys.max() + MARGIN + 1)
    else:
        x0, x1, y0, y1 = c - 40, c + 40, c - 40, c + 40
    sub = g[y0:y1, x0:x1]
    img = np.empty(sub.shape + (3,), np.uint8)
    img[:] = BG
    img[sub < -0.5] = FLOOR
    clean = style == "clean"
    straight = style in ("clean", "balanced")
    cells = (_thin(sub) if clean else sub > 0.6) & (r.hits[y0:y1, x0:x1] >= MIN_HITS)
    wall = _clean_walls(cells, sub < -0.5)
    segs = []
    if straight and wall.sum() >= LINE_MIN:
        segs, wall = _fit_lines(wall, LINE_MIN if clean else LONG_WALL)
    img[wall] = WALL
    # image rows grow downward, map y grows to the left of the dock -> flip
    img = img[::-1]
    h = img.shape[0]
    im = Image.fromarray(img).resize((img.shape[1] * SCALE, h * SCALE), Image.NEAREST)
    d = ImageDraw.Draw(im)

    def px(x_mm, y_mm):
        cx = (x_mm / r.res + c - x0 + 0.5) * SCALE
        cy = (h - (y_mm / r.res + c - y0 + 0.5)) * SCALE
        return cx, cy

    for (ax, ay), (bx, by) in segs:
        # crop cell coords: x right, row index down from the top of the unflipped crop
        (u0, v0), (u1, v1) = [((x + 0.5) * SCALE, (h - 1 - y + 0.5) * SCALE)
                              for x, y in ((ax, ay), (bx, by))]
        d.line([u0, v0, u1, v1], fill=WALL, width=SCALE + 2)

    if len(r.path) > 1:
        d.line([px(x, y) for x, y in r.path[-2000:]], fill=PATH, width=2)
    dx, dy = px(0, 0)
    d.rectangle([dx - 6, dy - 6, dx + 6, dy + 6], outline=DOCK, width=3)
    rx, ry = px(r.pose[0], r.pose[1])
    d.ellipse([rx - 8, ry - 8, rx + 8, ry + 8], fill=ROBOT)
    hx = rx + 14 * math.cos(r.pose[2])
    hy = ry - 14 * math.sin(r.pose[2])
    d.line([rx, ry, hx, hy], fill=ROBOT, width=3)

    tmp = path + ".tmp"
    im.save(tmp, format="PNG", optimize=True)
    os.replace(tmp, path)
