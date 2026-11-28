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


def render_png(r, path: str):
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
    wall = _clean_walls(_thin(sub) & (r.hits[y0:y1, x0:x1] >= MIN_HITS),
                        sub < -0.5)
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
