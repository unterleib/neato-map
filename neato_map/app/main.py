"""Neato Map add-on: receives LiDAR scans over UDP and writes map PNGs."""

from __future__ import annotations

import json
import logging
import os
import re
import socket
import struct
import time

from mapper import RobotMap
from protocol import parse_packet
from render import render_png

DATA_DIR = os.environ.get("NEATO_MAP_DATA", "/data")
OPTIONS_FILE = os.path.join(DATA_DIR, "options.json")
STATE_DIR = os.path.join(DATA_DIR, "maps")
OUT_DIR = os.environ.get("NEATO_MAP_OUT", "/homeassistant/www/neato-map")
REC_DIR = os.environ.get("NEATO_MAP_REC", "/share/neato-map")

log = logging.getLogger("neato_map")


def load_options() -> dict:
    defaults = {
        "udp_port": 7781, "resolution_mm": 50, "map_size_m": 40,
        "lidar_angle_offset_deg": 0, "search_mm": 400, "search_deg": 20,
        "new_run_gap_s": 300, "save_interval_s": 5, "reset_maps": False,
        "record_scans": True, "wall_style": "balanced",
        "log_level": "info",
    }
    try:
        with open(OPTIONS_FILE, encoding="utf-8") as f:
            defaults.update(json.load(f))
    except (OSError, ValueError):
        pass
    return defaults


def safe_name(name: str) -> str:
    return re.sub(r"[^a-z0-9_-]", "", name.lower())[:32] or "robot"


def record(name: str, now: float, data: bytes):
    """Append the raw packet (with a timestamp) for offline replay and tuning."""
    try:
        os.makedirs(REC_DIR, exist_ok=True)
        day = time.strftime("%Y%m%d", time.localtime(now))
        with open(os.path.join(REC_DIR, f"{name}-{day}.rec"), "ab") as f:
            f.write(struct.pack("<dH", now, len(data)) + data)
    except OSError as e:
        log.warning("could not record scan: %s", e)


def main():
    opt = load_options()
    logging.basicConfig(level=opt["log_level"].upper(),
                        format="%(asctime)s %(levelname)s %(message)s")
    os.makedirs(STATE_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    robots: dict[str, RobotMap] = {}
    dirty: dict[str, float] = {}

    def get_robot(name: str) -> RobotMap:
        if name not in robots:
            r = RobotMap(name, opt["map_size_m"], opt["resolution_mm"])
            state = os.path.join(STATE_DIR, f"{name}.npz")
            if opt["reset_maps"]:
                log.info("%s: reset_maps is on, starting an empty map", name)
            elif r.load(state):
                log.info("%s: loaded saved map", name)
            robots[name] = r
        return robots[name]

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.bind(("0.0.0.0", int(opt["udp_port"])))
    sock.settimeout(1.0)
    log.info("listening for scans on UDP port %s", opt["udp_port"])

    last_save = 0.0
    while True:
        try:
            data, _addr = sock.recvfrom(4096)
        except socket.timeout:
            data = None
        now = time.time()
        if data:
            pkt = parse_packet(data)
            if pkt is None:
                log.debug("ignored a malformed packet (%d bytes)", len(data))
            else:
                name = safe_name(pkt.robot)
                r = get_robot(name)
                if now - r.last_packet > opt["new_run_gap_s"]:
                    log.info("%s: new run, pose reset to the dock", name)
                    r.start_run()
                r.last_packet = now
                if opt["record_scans"]:
                    record(name, now, data)
                res = r.update(pkt.dist_mm, opt["lidar_angle_offset_deg"],
                               opt["search_mm"], opt["search_deg"],
                               odom=pkt.odom, pose_hint=pkt.pose)
                log.debug("%s scan %d: %s", name, r.scans, res)
                dirty[name] = now
        if now - last_save >= opt["save_interval_s"] and dirty:
            for name in list(dirty):
                r = robots[name]
                try:
                    render_png(r, os.path.join(OUT_DIR, f"{name}_map.png"),
                               opt["wall_style"])
                    r.save(os.path.join(STATE_DIR, f"{name}.npz"))
                    log.info("%s: map saved (%d scans, %d matched, score %.2f)",
                             name, r.scans, r.matched, r.last_score)
                except OSError as e:
                    log.error("%s: could not save map: %s", name, e)
            dirty.clear()
            last_save = now


if __name__ == "__main__":
    main()
