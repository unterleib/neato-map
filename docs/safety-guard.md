# Safety guard for drive mode (stage 1 of the exploration design)

Optional package `esphome/neato_guard.yaml`. Gives drive mode the reflexes the
stock robot has during cleaning, running on the ESP only (no HA or Wi-Fi in
the loop).

## What it does
While `drive_mode_<robot>` is on, the ESP sends one sensor request every
`guard_poll` (120 ms): two `GetAnalogSensors` for each `GetDigitalSensors`.
So the cliff sensors are read about every 0.12–0.24 s, wheels and bumpers
every 0.36 s. After each reply:

| Trip | Condition | Reaction |
|---|---|---|
| cliff | `DropSensorLeft` or `Right` ≥ `guard_cliff_mm` (40) | stop, back up 100 mm |
| bumper | any of LFRONT/RFRONT/LSIDE/RSIDE | stop, back up 100 mm |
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
- A LiDAR scan blocks the serial line for ~0.5 s, so a cliff reply can be
  that late. Keep speed at 100 mm/s.
- The guard only acts in drive mode. During a normal clean the robot's own
  firmware protects itself.
- Not yet tested on the robot: tests H2/H3 (on blocks) come first.

## Tests (by hand, robot on blocks so the wheels spin freely)
| ID | Do | Pass |
|---|---|---|
| H2 | Drive mode on, hold the stick forward, hold a drop sensor over the table edge | wheels stop, then turn backwards briefly; `guard_last_trip` = cliff |
| H3 | Same, press the bumper | stop + back; `guard_last_trip` = bumper |
| H4 | Lift the robot while the stick is held | wheels stop, no backing; wheel drop |
| H5 | Then on the floor at a low step, slow, hand ready | stops and backs off the edge |
