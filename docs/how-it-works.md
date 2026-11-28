# How it works

## Data path
1. Every `lidar_interval` (1.5 s) while the vacuum entity is `cleaning`, the
   ESP sends `GetLDSScan` over the robot's serial port. This works during normal
   cleaning, no test mode needed (verified on gen2 firmware).
2. The robot answers with ~360 lines `angle,dist_mm,intensity,errorhex`, then
   `ROTATION_SPEED`, terminated by `0x1A`. Error codes 8035/8025 = no reading.
3. fang's uart debug parser receives the reply; our second debug step
   (`esphome/neato_map.yaml`) parses it, publishes front/left/right/back/closest
   sensors, and sends one UDP packet to the add-on.
4. The add-on (`neato_map/app/`) matches the scan against its map, updates the
   pose and the occupancy grid, and writes a PNG every few seconds.

## UDP packet (little endian, see `neato_map/app/protocol.py`)
`"NMP1"`, name length, name, flags (bit0 pose, bit1 odometry), pose
(x mm, y mm, theta centi-degrees, int32 each), odometry (left mm, right mm,
int32), 360 × uint16 distance in mm (index = LDS angle, 0 = no reading).

## Mapping
- Occupancy grid, 50 mm cells, log-odds. Map origin = the dock, because every
  run starts there; a run is "new" after `new_run_gap_s` without packets.
- Scan-to-map matching: brute-force search around the predicted pose (last
  move repeated), coarse 2-cell / 2° then fine 1-cell / 0.5°, scored by the
  mean of a blurred occupancy field at the scan endpoints. If the score is low,
  a ±180° search runs and is only accepted with a clearly better score.
- Simulator result (`tests/sim.py`): accurate (< 1 cm mean error) up to about
  450 mm of movement between scans; fails at 600 mm without odometry.
  At ~0.3 m/s this needs a scan at least every ~1.5 s.
