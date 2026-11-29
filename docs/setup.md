# Setup from scratch

Everything needed to rebuild the system. Placeholders: `vacuum1` = your
ESPHome device name, `<USER>` = GitHub owner of this repo.

## 1. Hardware
- Neato Botvac Connected (gen2) with an ESP32-C3 on the robot's debug serial
  port, flashed with fang / neato-brainslug (see that project for wiring;
  default UART TX GPIO7, RX GPIO6, 115200 baud).
- No extra hardware is needed for the map: it uses the robot's own LiDAR (LDS).

## 2. Home Assistant add-on
1. Settings → Add-ons → Add-on Store → ⋮ → Repositories, add the repo URL
   `https://github.com/<USER>/neato-map` (the repo is public, no token needed).
2. Install **Neato Map**, keep the default options, Start.
3. The add-on listens on UDP 7781 (host network) and writes
   `/config/www/neato-map/<device>_map.png`.

## 3. ESPHome device YAML
Replace the device YAML with this (keep your own secrets):

```yaml
substitutions:
  name: vacuum1
  comment: ""
  infointerval: 2sec
  chargerinterval: 2min
  ota_password: !secret ota_password
  wifi_ssid: !secret wifi_ssid
  wifi_password: !secret wifi_password
  ha_encryption_key: !secret api_key
  map_host: 255.255.255.255      # or the HA host IP

packages:
  fang_base:
    url: https://github.com/QuentinRillet/fang
    ref: fix/esphome-2026.9-set-timezone
    files:
      - config/boards/esp32c3.yaml
      - config/comp/ha.yaml
      - config/comp/webserver.yaml
    refresh: always
  neato_map:
    url: https://github.com/<USER>/neato-map
    ref: main
    files:
      - esphome/fang_gen2.yaml
      - esphome/neato_map.yaml
      - esphome/neato_drive.yaml   # optional: manual drive pad
    refresh: always
```

Install. After boot, turn on the switch **lidar_enabled_<name>**; it is off
after every boot on purpose (see troubleshooting).

## 4. Dashboard
1. Settings → Devices & services → Add integration → **Local File**,
   path `/config/www/neato-map/vacuum1_map.png`.
2. Add a Picture Entity card with the new camera entity.

## 5. Verify
- Start a clean. The add-on log shows `map saved (N scans, M matched, score …)`.
- Scores above 0.6 mean scans line up well. Many unmatched scans: see
  troubleshooting.

## Optional: manual drive pad (mapping without vacuuming)
`esphome/neato_drive.yaml` adds a **drive mode** switch and buttons (forward,
back, turn left, turn right, stop). Drive mode puts the robot into the Neato
test mode, spins the LiDAR, and each button press moves her one short step
(150 mm forward/back, about 30 degrees turn) with vacuum and brush off, while
the map add-on records the scans. It switches itself off after 120 s without a
button press.

Safety: in test mode the robot's own cleaning logic is off and nothing in this
package replaces her bumper/cliff protection. Stay next to the robot, never
use it near stairs, and use the stop button at any time. Commands used (from
the fang research notes): `TestMode On`, `SetLDSRotation On`,
`SetMotor LWheelEnable RWheelEnable`,
`SetMotor LWheelDist <mm> RWheelDist <mm> Speed <mm/s>`,
`SetMotor LWheelDisable RWheelDisable`.
