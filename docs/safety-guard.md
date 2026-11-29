# Safety guard for drive mode (stage 1 of the exploration design)

Optional package `esphome/neato_guard.yaml`. Gives drive mode the reflexes the
stock robot has during cleaning, running on the ESP only (no HA or Wi-Fi in
the loop).

## What it does
While `drive_mode_<robot>` is on, the ESP asks for the sensors back to back:
the next request goes out as soon as the previous answer arrived (or after
`guard_reply_timeout_ms`), two `GetAnalogSensors` for each
`GetDigitalSensors`. This never queues requests up. While the robot moves,
LiDAR scans pause (stop-and-scan), because one scan blocks the serial line for
~0.5 s. After each reply:

| Trip | Condition | Reaction |
|---|---|---|
| cliff | `DropSensorLeft` or `Right` ≥ `guard_cliff_mm` (40) | stop, back up 100 mm, turn ~45° left |
| bumper | any of LFRONT/RFRONT/LSIDE/RSIDE | stop, back up 100 mm, turn ~45° left |
| wheel drop | either wheel extended (lifted / over an edge) | stop only |

- The stop command goes out first, inside the reply parser.
- After a trip the joystick is ignored until it returns to the centre (or
  stops sending). Then it works again.
- Three trips within 10 s switch drive mode off.
- `guard_last_trip_<robot>` (text) shows the last reason in HA.
- Step buttons are not blocked; the guard still catches them.

Threshold basis: floor, carpet and dark floor read 0 mm; a table edge 140 mm;
lifted ~182 mm (`docs/sensor-fields-gen2.md`).

## Install
Device YAML, `neato_map` package files, in this order:
`fang_gen2.yaml`, `neato_map.yaml`, `neato_drive.yaml`, `neato_sensors.yaml`,
`neato_guard.yaml`. Add `joy_max_speed: "100"` to the device substitutions:
at 100 mm/s the robot moves ~25 mm between two cliff readings.

## Limits
- Keep Logger select at INFO. DEBUG logging slows the ESP loop by seconds.
- Keep speed at 100 mm/s.
- The guard only acts in drive mode. During a normal clean the robot's own
  firmware protects itself.
- Tested on a table: v2 fell once (stale readings). v3 needs H2-H4 on blocks again before H5.

## Tests (by hand, robot on blocks so the wheels spin freely)
| ID | Do | Pass |
|---|---|---|
| H2 | Drive mode on, hold the stick forward, hold a drop sensor over the table edge | wheels stop, then turn backwards briefly; `guard_last_trip` = cliff |
| H3 | Same, press the bumper | stop + back; `guard_last_trip` = bumper |
| H4 | Lift the robot while the stick is held | wheels stop, no backing; wheel drop |
| H5 | Then on the floor at a low step, slow, hand ready | stops and backs off the edge |

## Test log
- v1 (fixed 120 ms polling, LiDAR scanning while driving), first test on the
  table: reaction to a bump or an edge took ~2 s; the robot had to be caught.
  Likely causes: requests queued faster than the robot answered, LiDAR scans
  blocking the line, and possibly Logger at DEBUG. v2: request/answer pacing,
  stop-and-scan, joystick sends `LWheelEnable` only when starting.
- v2 + fang quiet-logging fix, table test (2026-11-29): no more `uart took a
  long time`. Pickup tripped "wheel drop" at once; at the edge it tripped
  "cliff" (141 mm) and backed up. But driving straight at the edge again at
  ~85 mm/s, there was no cliff reading for ~1.8 s (sensor answers stuck behind
  other serial traffic) while the last move asked for ~250 mm. The trip came
  with both sensors already at 141 mm and she fell (caught by hand).
  v3: short moves (speed x 0.4 s) and no new move without a fresh cliff
  reading showing floor, so a stalled line stops her within a few cm.
- v3, table test (2026-11-29): drove at the edge, guard tripped "cliff"
  (140 mm), backed up 100 mm, no fall. Downside: stop-and-go driving, caused by
  LiDAR scans starting at every short stop (see troubleshooting). v3.1: scans
  only after 1.5 s without stick input.
