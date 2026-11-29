# Changelog

## 0.1.10
- Faster picture: the PNG is written every second (`save_interval_s` default
  1; was 5), the larger state file every 10 s. Rendering takes about 40 ms.
- New live viewer page `viewer.html` (see DOCS) that reloads the picture every
  second, because Home Assistant's picture card only polls a camera every
  ~10 s.

## 0.1.9
- Removed the deprecated `build.yaml`; the base image
  (`ghcr.io/home-assistant/base:3.21`, multi-arch) is now set in the Dockerfile.
  No functional change.

## 0.1.8
- Fix: an add-on restart (or update) during a run moved the map origin to
  wherever the robot happened to be. The pose, path and last-scan time are now
  saved with the map and restored, so a restart no longer starts a "new run"
  unless the robot has been silent for `new_run_gap_s`.

## 0.1.7
- `wall_style` gets a middle setting, `balanced` (new default): all detail is
  kept, and only wall stretches longer than 1.5 m are drawn as straight lines.

## 0.1.6
- New option `wall_style`: `detailed` (default) draws every wall cell, only
  stray dots and tiny blobs removed; `clean` thins walls and draws long
  stretches as straight lines (0.1.4/0.1.5 behaviour), which loses detail.

## 0.1.5
- Straight walls in the picture: long stretches of wall cells (12 cells = 60 cm
  or more) are found with a Hough transform, refitted by least squares and
  drawn as straight lines; short bits stay as cells. Stored map untouched.
  Tunables in `render.py`: `LINE_MIN`, `LINE_TOL`, `LINE_GAP`, `MAX_LINES`.

## 0.1.4
- Thinner walls in the picture: a wall cell is drawn only if it reaches half of
  the strongest cell within 2 cells (drift smears walls over several cells; the
  middle is hit most). Tunable: `THIN_REL` in `render.py`. Stored map untouched.

## 0.1.3
- Cleaner walls in the picture (the stored map is untouched): wall cells are
  only drawn if known floor lies within 2 cells of them and they belong to a
  connected piece of at least 6 cells. Scattered dots outside the walls and
  tiny blobs are gone. Tunables: `MIN_BLOB`, `FLOOR_REACH` in `render.py`.

## 0.1.2
- Less ghost wall: isolated beams that disagree with both neighbouring beams
  by more than 250 mm are dropped before mapping (echoes, stray reflections).
- Maximum range lowered from 5 m to 4.5 m (long returns are the noisiest).
- A cell is drawn as wall only after at least 3 scans hit it and it has a wall
  neighbour, so single stray dots no longer show. Old saved maps load fine.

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
