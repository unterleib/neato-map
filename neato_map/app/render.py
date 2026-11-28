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
    wall = (sub > 0.6) & (r.hits[y0:y1, x0:x1] >= MIN_HITS)
    # drop isolated dots: a wall cell needs another wall cell next to it
    p = np.pad(wall, 1)
    nb = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx].astype(np.uint8)
             for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0))
    wall &= nb >= 1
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
