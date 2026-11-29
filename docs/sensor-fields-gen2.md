# Sensor field reference — Botvac Connected (gen2)

Live fields captured 2026-11-29 (`vacuum1`, off dock, idle) via `GetDigitalSensors`,
`GetMotors`, `GetAnalogSensors` at DEBUG. All values are the documented field
names from the robot; the readings below are just that moment's sample.

## GetDigitalSensors (`Digital Sensor Name, Value` — 0/1)

| Field | Meaning | Use |
|---|---|---|
| `SNSR_DC_JACK_IS_IN` | On the dock / charger plugged | dock detection (start/stop audio) |
| `SNSR_DUSTBIN_IS_IN` | Dust bin present | "where's my bin?" grumble |
| `SNSR_LEFT_WHEEL_EXTENDED` | Left wheel dropped (lifted/cliff) | picked-up / stuck reaction |
| `SNSR_RIGHT_WHEEL_EXTENDED` | Right wheel dropped | same |
| `LSIDEBIT` / `RSIDEBIT` | Left/right side bumper hit | "¡Oye! watch it" on contact |
| `LFRONTBIT` / `RFRONTBIT` | Left/right front bumper hit | obstacle-ahead phrases |
| `LLDSBIT` / `RLDSBIT` | Left/right LDS bumper bits | extra bumper zones |

→ **Bumpers are exposed as digital bits** (no ToF sensor needed for "you're in
my way" — the robot already tells us a bump happened). Confirms the open
question in `neato-hardware-decisions`: the VL53L0X is optional.

## GetMotors (`Parameter,Value`)

`Brush_RPM`, `Brush_mA`, `Vacuum_RPM`, `Vacuum_mA`,
`LeftWheel_RPM`, `LeftWheel_Load%`, **`LeftWheel_PositionInMM`**, `LeftWheel_Speed`,
`RightWheel_RPM`, `RightWheel_Load%`, **`RightWheel_PositionInMM`**, `RightWheel_Speed`,
`ROTATION_SPEED`, `SideBrush_mA`.

- All zero here because she was idle — confirms `GetMotors` only reports live
  motion, as the troubleshooting note said.
- **`LeftWheel_PositionInMM` / `RightWheel_PositionInMM`** are cumulative wheel
  encoders → differential-drive odometry for the live map. Poll both while
  driving and integrate (Δleft, Δright → Δx, Δy, Δθ).
- `*_Load%` and `*_mA` → stuck-wheel / high-friction detection (grumbles, or
  "I'm stuck" automation).

## GetAnalogSensors (`SensorName,Unit,Value`)

| Field | Unit | Use |
|---|---|---|
| `BatteryVoltage` | mV | — (fang already has it) |
| `BatteryCurrent` | mA | charge/discharge sign |
| `BatteryTemperature` | mC | — |
| `ExternalVoltage` | mV | dock power present |
| `AccelerometerX/Y/Z` | mG | tilt, pickup, bump jolt, ramp/threshold |
| `VacuumCurrent` | mA | load / clog detection |
| `SideBrushCurrent` | mA | side-brush jam |
| `MagSensorLeft` / `MagSensorRight` | VAL | **magnetic boundary-strip detection** |
| `WallSensor` | mm | side wall-follow distance |
| `DropSensorLeft` / `DropSensorRight` | mm | cliff / stair edge |

→ **`MagSensorLeft/Right`** confirm the gen2 reads Neato magnetic boundary
strips — the reliable no-go-zone option noted in `decisions.md`.
→ **`DropSensor*`** and the accelerometer give real cliff + pickup detection
for safety reactions.

## Takeaways for the projects

- Live map: poll `GetMotors` `*_PositionInMM` while driving for odometry.
- Voice reactions: bumpers (`*BIT`), wheel drops, accelerometer and
  `DropSensor*` are all cheap triggers already on the robot — the planned
  VL53L0X is a nice-to-have, not required.
- No-go zones: magnetic strips are readable (`MagSensor*`).

## DropSensor values measured (2026-11-29, live entities, test H1)
| Position | DropSensorLeft / Right | Wheel drop | Bumpers |
|---|---|---|---|
| Flat on table / floor | 0 / 0 mm | off | off |
| Front over a table edge | 140 / 141 mm | off | off |
| Lifted completely | 183 / 182 mm | both on | off |
| Bumper pressed by hand | 0 / 0 mm | off | both front on |
| Carpet | 0 / 0 mm | off | off |
| Darkest floor at home (stood there the whole test) | 0 / 0 mm | off | off |

`DropSensor*` is the extra distance below the sensor: 0 = floor right there,
a drop gives a large value. Works in TestMode. Earlier serial samples were all
0 because the sensor windows were not yet over the edge. Cliff threshold for
the exploration design: ≥ 40 mm. Carpet and the darkest floor stayed at 0,
so no false cliffs seen.

