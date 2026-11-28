# Setup from scratch

Everything needed to rebuild the system. Placeholders: `vacuum1` = your
ESPHome device name, `<TOKEN>` = GitHub token (only while the repo is private).

## 1. Hardware
- Neato Botvac Connected (gen2) with an ESP32-C3 on the robot's debug serial
  port, flashed with fang / neato-brainslug (see that project for wiring;
  default UART TX GPIO7, RX GPIO6, 115200 baud).
- No extra hardware is needed for the map: it uses the robot's own LiDAR (LDS).

## 2. Home Assistant add-on
1. Settings → Add-ons → Add-on Store → ⋮ → Repositories, add the repo URL.
   While the repo is private, use a fine-grained GitHub token with
   *Contents: read-only* on this repo only:
   `https://<USER>:<TOKEN>@github.com/<USER>/neato-map`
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
    username: <USER>                  # only while the repo is private
    password: !secret github_token    # only while the repo is private
    files:
      - esphome/fang_gen2.yaml
      - esphome/neato_map.yaml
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
