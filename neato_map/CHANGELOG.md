# Changelog

## 0.1.1
- Fix: the first few scans of a new map were all placed at the dock without
  matching (a single pass did not count as "known" cells), which smeared the
  map when the robot was already moving. Now only the very first scan does.
- New option `record_scans` (default on): raw packets are appended to
  `/share/neato-map/<robot>-<date>.rec` for replay with `tests/replay.py`.

## 0.1.0
- First version: receives LiDAR scans over UDP, builds an occupancy map per
  robot with scan matching (no odometry needed), writes `<robot>_map.png` to
  `/config/www/neato-map/`, keeps the map between runs (the dock is the origin).
