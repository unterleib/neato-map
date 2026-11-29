# Live safety sensors (read-only)

Optional package `esphome/neato_sensors.yaml`. Shows the robot's own cliff,
wheel-drop and bumper sensors as Home Assistant entities so they can be
watched live, e.g. while holding the robot over a table edge (exploration
design, test H1). It only reads sensors; nothing is stopped or driven.

## Entities
| Entity (YAML name) | From | Meaning |
|---|---|---|
| `drop_left_<robot>`, `drop_right_<robot>` (mm) | `GetAnalogSensors` | cliff / drop sensors |
| `wall_sensor_<robot>` (mm) | `GetAnalogSensors` | right-side wall distance |
| `accel_z_<robot>` (mG, diagnostic) | `GetAnalogSensors` | ~1000 when level |
| `mag_left/right_<robot>` (diagnostic) | `GetAnalogSensors` | magnetic strip |
| `wheel_drop_left/right_<robot>` | `GetDigitalSensors` | wheel extended |
| `bump_left/right_front_<robot>`, `bump_left/right_side_<robot>` | `GetDigitalSensors` | bumpers |
| `sensor_poll_<robot>` (switch) | — | starts polling; off at boot |

Polling alternates the two commands every `sensor_poll_interval` (500 ms), so
each value refreshes about once per second. Switch it off when not needed: it
shares the serial line with the LiDAR scans.

## Install
Add `esphome/neato_sensors.yaml` to the device YAML's `neato_map` package
files (after `neato_map.yaml`), then Install → Wirelessly. Set clean display
names in the HA entity registry afterwards.
