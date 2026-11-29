# Serial command set — Botvac Connected (gen2)

Captured 2026-11-29 from `Help` over the fang/brainslug UART link (logger at
DEBUG shows the raw reply via `uart_debug`). Robot: BotVac Connected 905-0249,
firmware **2.2.0.296** (`GetVersion` → `2,2,0,296`). Serial numbers omitted.

Each reply is CSV-ish `Label,Value` lines terminated by `0x1A`. Run any
command with `esphome.<robot>_send_cmd` (field: `command`).

## Full command list (40 commands)

| Command | Description | Notes / risk |
|---|---|---|
| `Clean` | Start cleaning (simulates Start button) | fang already wraps this |
| `ClearFiles` | Erase Black Box and other logs | skip; wipes robot logs |
| `DiagTest` | Enter a test mode, then press Start to run | **do not run** |
| `GetRobotLinkCode` | Get robot linking code | cloud pairing (dead) |
| `GenerateRobotLinkCode` | Generate + send link code to server | cloud (dead) |
| `GetConfiguredWifiNetworks` | List configured Wi-Fi networks | may expose SSIDs — do not log to repo |
| `CancelRobotLink` | Cancel link request | cloud (dead) |
| `SetNTPTime` | Set time via NTP (needs Wi-Fi) | harmless |
| `GetAccel` | Accelerometer readings | read-only; tilt/pickup detection |
| `GetAnalogSensors` | A2D readings for analog sensors | read-only; drop/wall/mag sensors |
| `GetButtons` | UI button states | read-only |
| `GetCalInfo` | Calibration info from System Control Block | read-only |
| `GetCharger` | Charging-system diagnostics | fang decodes it (fuel %, V, temp) |
| `GetDigitalSensors` | Digital sensor states | read-only; bumpers, wheel drops |
| `GetErr` | Error message | fang decodes it |
| `GetLanguage` | UI language | read-only |
| `GetLDSScan` | LDS scan packet | the map/LiDAR source |
| `GetMotors` | Motor diagnostics (incl. wheel encoders) | **odometry for the map** |
| `GetSensor` | Wall-follower / ultrasound on-off status | read-only |
| `GetTime` | Scheduler time | read-only |
| `GetVersion` | System software + hardware version | read-only |
| `GetWarranty` | Warranty data | read-only |
| `GetWifiInfo` | List available Wi-Fi networks | may expose SSIDs — do not log to repo |
| `GetWifiStatus` | Current Wi-Fi status | may expose IP/SSID — do not log to repo |
| `GetUserSettings` | User settings | read-only |
| `PlaySound` | Play a built-in sound by index | **useful for the audio project** |
| `SetBatteryTest` | CEC 10-CFR-430 battery charge test mode | **do not run** |
| `SetButton` | Simulate a button press | low risk; can trigger actions |
| `SetFuelGauge` | Set fuel-gauge level | **do not run** (corrupts battery state) |
| `SetIEC` | Set IEC cleaning-test parameters | skip |
| `SetLanguage` | Set UI language | reversible |
| `SetLCD` | Set LCD display (TestMode only) | cosmetic |
| `SetLED` | Set an LED on/off/blink/dim (TestMode only) | cosmetic; fun |
| `SetLDSRotation` | LDS rotation on/off (TestMode only) | used by drive pad |
| `SetMotor` | Run a motor at a speed/direction (TestMode only) | drive pad; stay next to robot |
| `SetSystemMode` | Set robot operation mode (TestMode only) | can power off/shutdown — careful |
| `SetTime` | Set scheduler day/hour/minute | reversible |
| `SetUserSettings` | Set user settings | reversible |
| `SetWifi` | Set Wi-Fi variables | skip; could drop the link |
| `TestMode` | TestMode on/off | gate for the Set* drive commands |
| `Upload` | **Upload a new program to the robot** | firmware flash path — see below |

## Findings

- **No `GetRobotPos`** on gen2 firmware (it is not in `Help`). Settles the
  open question in the changelog: the map must use wheel odometry
  (`GetMotors`) or scan matching, not a pose command.
- **`GetMotors`** exists → the planned odometry source for the live map.
- **`PlaySound`** exists → the robot can play its own built-in sounds by
  index; worth cataloguing for the speaker/voice project (a cheap way to make
  noise without the DFPlayer).
- **`Upload`** exists: the firmware-flash command. It expects a Neato-signed
  image and is the official OTA path; it is **not** a route to arbitrary
  custom firmware without the signing key, and a failed upload can brick the
  robot. Not attempted. See `decisions.md` (2026-11-29).
- Sensor discovery commands worth trying read-only next: `GetDigitalSensors`
  (bumpers, wheel drops), `GetAnalogSensors` (drop/mag sensors), `GetAccel`
  (pickup/tilt) — all could feed reactions or the voice project.

## Privacy note

`GetWifiInfo`, `GetWifiStatus`, `GetConfiguredWifiNetworks` return SSIDs and
network data. Do not paste their output into this repo (rule 2). They are
listed here only for completeness.
