# Robot firmware research (Botvac Connected, gen2)

Goal: learn what the robot's own firmware can do over the serial port beyond
what fang exposes, for interoperability with robots we own. Read-only
discovery first. No firmware dumping, flashing or modification without an
explicit decision recorded in `decisions.md`. Proprietary firmware images are
never stored in or linked from this repo.

## Already known (public sources + our own tests)

- The robot speaks a plain-text command shell on its serial port (the same
  shell is on the micro-USB port under the dust bin). Each reply ends with
  `0x1A`. `Help` lists the commands the installed firmware knows; `Help <cmd>`
  shows its arguments. Neato's old "Programmer's Manual" (XV series) documents
  most of them; Botvac firmware keeps the set and adds a few.
- Works during normal cleaning (tested): `GetLDSScan`, `GetErr`, `GetCharger`.
- Works in `TestMode On` (used by the drive pad): `SetLDSRotation`,
  `SetMotor LWheelDist/RWheelDist/Speed`, wheel enable/disable.
- Open: `GetMotors` returned all zeros while paused; retest while driving.
  `GetRobotPos Raw|Smooth` is documented for later models; untested on gen2.
- No software no-go zones (see `decisions.md`).
- The Neato cloud is gone, so the Wi-Fi/app side is not a target; the serial
  shell is.

### Command groups (from the public command list, to be confirmed by `Help`)

| Group | Commands | Risk |
|---|---|---|
| Read sensors | `GetVersion`, `GetAnalogSensors`, `GetDigitalSensors`, `GetMotors`, `GetAccel`, `GetButtons`, `GetCharger`, `GetLDSScan`, `GetErr`, `GetWarranty`, `GetCalInfo`, `GetTime`, `GetSchedule`, `GetRobotPos` | None (read-only) |
| Drive / test | `TestMode`, `SetMotor`, `SetLDSRotation`, `SetLED`, `PlaySound` | Low; robot's safety logic is off in test mode, stay next to it |
| Behaviour | `Clean`, `SetSchedule`, `SetTime` | Low; reversible |
| Do not run | `Upload` (firmware), `RestoreDefaults`, `SetFuelGauge`, `NewBattery`, `SetSystemMode` (power off/shutdown), calibration `Set*Cal`, `DiagTest` | Can change calibration, battery state or firmware; needs a recorded decision first |

## Plan

1. Run `Help` and `GetVersion` on each robot through the existing
   `esphome.<robot>_send_cmd` action; save the output (with serial numbers
   removed) as `docs/serial-help-gen2.txt`.
2. For each read-only command in the list, run it once docked and once while
   cleaning; note which work outside test mode.
3. Drive tests in test mode: `GetMotors` and `GetRobotPos` while driving, to
   get odometry for the map.
4. Check `PlaySound` for the built-in sound list (possible use next to the
   speaker add-on).

## Results

- 2026-11-29: full `Help` captured on one robot (same firmware on both robots).
  See `serial-command-set-gen2.md` for the 40-command catalogue. Method:
  set `select.<robot>_logger_select` to DEBUG, send `Help`, read the raw
  reply from the ESPHome device log (`uart_debug` `<<<` lines); set logger
  back to INFO after (DEBUG slows the LiDAR loop).
- Firmware: BotVac Connected 905-0249, **2.2.0.296**.
- Key: no `GetRobotPos` on gen2 (map needs `GetMotors` odometry); `PlaySound`
  and `Upload` both exist (see the catalogue).

