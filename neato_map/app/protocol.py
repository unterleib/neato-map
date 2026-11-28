"""UDP packet format sent by the ESP (little endian).

    4  bytes  magic "NMP1"
    1  byte   robot name length N (1..32)
    N  bytes  robot name (ASCII)
    1  byte   flags: bit0 = pose valid, bit1 = odometry valid
    12 bytes  pose: x_mm int32, y_mm int32, theta centi-degrees int32
    8  bytes  odometry: left wheel mm int32, right wheel mm int32
    720 bytes 360 x uint16 distance in mm, index = LDS angle, 0 = no reading
"""

from __future__ import annotations

import math
import struct
from dataclasses import dataclass

import numpy as np

MAGIC = b"NMP1"


@dataclass
class Packet:
    robot: str
    dist_mm: np.ndarray
    pose: tuple[float, float, float] | None
    odom: tuple[int, int] | None


def parse_packet(data: bytes) -> Packet | None:
    if len(data) < 6 or data[:4] != MAGIC:
        return None
    n = data[4]
    if not 1 <= n <= 32:
        return None
    off = 5 + n
    if len(data) != off + 1 + 12 + 8 + 720:
        return None
    try:
        robot = data[5:off].decode("ascii")
    except UnicodeDecodeError:
        return None
    flags = data[off]
    x, y, th = struct.unpack_from("<iii", data, off + 1)
    left, right = struct.unpack_from("<ii", data, off + 13)
    dist = np.frombuffer(data, dtype="<u2", count=360, offset=off + 21).copy()
    pose = (float(x), float(y), math.radians(th / 100.0)) if flags & 1 else None
    odom = (left, right) if flags & 2 else None
    return Packet(robot, dist, pose, odom)


def build_packet(robot: str, dist_mm, pose=None, odom=None) -> bytes:
    """Used by the tests and the simulator."""
    name = robot.encode("ascii")
    flags = (1 if pose else 0) | (2 if odom else 0)
    px, py, pth = pose or (0, 0, 0)
    ol, orr = odom or (0, 0)
    d = np.asarray(dist_mm, dtype="<u2")
    return (MAGIC + bytes([len(name)]) + name + bytes([flags])
            + struct.pack("<iii", int(px), int(py), int(round(math.degrees(pth) * 100)))
            + struct.pack("<ii", int(ol), int(orr)) + d.tobytes())
