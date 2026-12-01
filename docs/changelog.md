# Project log

## 2026-12-01 (power wiring)
- `docs/power-wiring.md` + diagram: DFPlayer on a 5 V buck converter because the
  Wi-Fi header only gives 3.3 V. Variant A (ESP 5V pad burned off while
  soldering): ESP on header 3V3. Variant B: ESP and DFPlayer on the buck's 5 V,
  header only for UART + GND.
- Slide-in carrier for a 43 x 28 x 43 compartment: DFPlayer and ESP taped to
  two end plates facing each other, capacitor cradle between, floor cut out
  under the ESP so its USB-C keeps lining up with the existing hole. Prints
  flat without supports. (Two earlier layouts, side plates and a stacked
  version, were dropped after photos of the real fit.)
- Carrier: stop rib so the DFPlayer's SD edge sits at the front wall; drill
  template page 2 for a vertical 3 x 14 SD slot next to the USB-C hole.
- DFPlayer bracket v3: gussets moved on top of the shelf and the wall plate
  trimmed to the shelf underside, so it prints flat without supports.

## 2026-11-30 (audio add-on mounting)
- Added `docs/mounting.md` and `hardware/mount/`: DFPlayer bracket (SolidCraft,
  STL/STEP/.sc) that puts the microSD edge against the side wall, a 1:1 drill
  template for a 14 x 3 SD slot (+ its generator script), and the existing
  speaker cradle and grille template.
- Speaker measured at 40.3 x 28.3 x 9.5; the existing cradle fits, so no new
  speaker part. A size estimate from a photo (about 55 mm) was wrong.
- Speaker grille template for the outside of the shell (27 x 3 mm holes),
  aligned on a 2 mm pilot drilled from the inside.
- Bracket v2: the DFPlayer came with header pins soldered on, so the board
  now sits on an 11 mm pedestal between the pin rows; wall plate 30 tall,
  card window moved to 8-17 above the shelf.

## 2026-11-29 (README illustration)
- Added `docs/images/neato-map-overview.svg`, a hand-drawn SVG overview shown
  at the top of the README: robot LiDAR, ESP32-C3 on UART, UDP to the add-on,
  live map with the cleaned path and the drive joystick. Plain SVG, no AI
  image service; edit it in any text or vector editor. It has its own dark
  background, so it reads on GitHub light and dark themes. The map is made up
  (not a real floor plan).
- Removed a robot name that had slipped into `docs/firmware-research.md`.

## 2026-11-29 (firmware research)
- Added dashboard/neato-joystick-card.js: a self-contained Lovelace analog
  thumb-stick that drives the joystick numbers with a release-to-stop deadman,
  plus a "Neato Drive" HA dashboard (one stick per robot + STOP).
- Added analog hold-to-move joystick to esphome/neato_drive.yaml: two numbers
  (drive_throttle/drive_steer) mixed to differential wheel moves with a
  deadman watchdog. Docs: docs/manual-drive.md. Needs an ESP reflash to use.
- Captured live GetDigitalSensors/GetMotors/GetAnalogSensors field lists ->
  docs/sensor-fields-gen2.md. Bumpers are digital bits; wheel encoders
  (PositionInMM) give odometry; MagSensor* reads magnetic boundary strips;
  DropSensor* + accelerometer give cliff/pickup detection.
- Captured the full gen2 serial command set (40 commands) via `Help` at DEBUG;
  saved as `docs/serial-command-set-gen2.md`. Confirmed no `GetRobotPos` on
  gen2; `GetMotors`, `PlaySound`, `Upload` present.
- New `docs/firmware-research.md`: what is known about the gen2 serial shell, safe/unsafe command list, discovery plan. Read-only discovery only.

## 2026-11-28
- LiDAR test: `GetLDSScan` answers during normal cleaning (360°, ~5 Hz spin).
- LiDAR sector sensors on the ESP; fixed `!extend` error (dict-form uart).
- Firmware rollback traced to a 4 s blocking scan vs. the 5 s watchdog;
  watchdog raised, LiDAR off at boot.
- Root cause of the 4 s block found (per-line logging with `delay(10)` in
  fang); patched copy `esphome/fang_gen2.yaml`.
- Add-on v0.1.0: UDP receiver, scan-matching occupancy map, PNG output.
  Simulator test: < 1 cm mean pose error at 300–450 mm per scan.
- Repo switched to public; setup no longer needs a GitHub token.
- First live run: scans reached the add-on every ~1.7 s (freeze fix works), but
  only 4 of 14 scans matched (scores 0.25-0.31). Cause found: the first 4 scans
  were all placed at the dock unmatched. Add-on 0.1.1 fixes it and records raw
  scans for offline tuning.
- With 0.1.1 the first live map built cleanly (20 of 27 scans matched,
  scores 0.74-0.91, scans every ~2 s). Shown with a Local File camera +
  picture-entity card.
- Open: test `GetMotors` while driving; test hidden `GetRobotPos Raw|Smooth`
  (documented for gen3) on gen2.
- Map origin was off: the map had been reset ~2 min into a run, so the
  origin was the robot's position at that moment, not the dock. Fix: clear
  the map while the robot is docked (`reset_maps: true`, restart the add-on,
  set it back to `false`). The next run from the dock then sets the origin.
  Note: `reset_maps: false` only takes effect at the next add-on restart; the
  first scan of the next run overwrites the saved map file.
- Second robot added with the same device YAML (only `name` differs). Its map
  file was created by its first scan while cleaning; docked, it did not answer
  scans (cause not yet found), so the Local File camera could only be created
  after that first run started. Map card added next to its tiles.
- Add-on 0.1.2: map filters against echo/ghost points outside real walls
  (live map showed stray dots and a faint double line beyond walls). Beam
  despiking (250 mm), max range 4.5 m, wall drawn only after 3 hits plus a
  wall neighbour. Simulator unchanged (mean error 7 mm at 300 mm steps).
- README: added a work-in-progress / no-expectations notice at the top.
- Add-on 0.1.3: render-only wall cleanup (needs floor within 2 cells, blobs
  under 6 cells dropped) after feedback that stray black dots outside the walls
  were disturbing. Path (blue line) kept. Straight-line fitting of walls not
  done yet (idea: Hough/segment fit at render time).
- Add-on 0.1.4: render-time wall thinning (`THIN_REL` 0.5). Cause of thick,
  stepped walls: small heading/position drift between scans smears a wall over
  2-4 cells. A proper fix would be better scan matching (odometry) or
  line fitting; thinning is the cheap first step. Not yet verified on real data.
- Add-on 0.1.5: wall straightening at render time (Hough + least-squares
  segments). Tested in the simulator only; walls are drawn straight but not
  forced to right angles, since the map is rotated by the dock heading.
- Add-on 0.1.6: option `wall_style` (`detailed` default / `clean`). Feedback:
  thinning and straight lines removed useful detail (furniture shapes), so the
  detailed cell view is the default again; `clean` stays available.
- Add-on 0.1.7: `wall_style` `balanced` (default): detail kept, only stretches
  over 1.5 m straightened. Feedback: `detailed` still looked rough, `clean` lost
  detail. Root cause of the roughness is pose drift between scans (see
  troubleshooting); better pose estimates are the real fix.
- Add-on 0.1.8: pose/path/last-scan time persisted with the map. Bug found on
  the live map: every add-on restart (several updates in a row) treated the
  next scan as "new run, pose = dock", so the dock marker ended up where the
  robot stood, not at the dock. Lesson: do not restart/update the add-on while
  a robot is driving (before 0.1.8); maps made across restarts need a clear.
- Add-on 0.1.9: dropped deprecated `build.yaml` (Supervisor warning "build.yaml
  is deprecated, move build parameters into the Dockerfile"); base image now
  `FROM ghcr.io/home-assistant/base:3.21` in the Dockerfile.
- Second robot's new entities renamed in the HA registry to short IDs and Title Case names (e.g. `sensor.<robot>_lidar_front` "LiDAR Front", `switch.<robot>_map_stream` "Map Stream"); the ESPHome names stay unchanged so unique IDs do not change.
- Add-on 0.1.10: map picture written every 1 s (was 5), state every 10 s, plus
  `viewer.html` that reloads the picture every second for an iframe card.
  Observed delay before: ~5 s save interval + ~10 s camera polling in the
  dashboard. Scan interval on the ESP (1.5 s) not changed yet; lowering it is a
  separate hardware-risk test.
- ESPHome package `esphome/neato_drive.yaml` (optional): manual drive pad for
  mapping without vacuuming. Config validated with `esphome config`; NOT yet
  tested on a robot. First test must be short steps with a person standing next
  to the robot.
