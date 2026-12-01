# Troubleshooting and lessons learned

## `Source for extension of ID 'uart_bus' was not found`
fang defines `uart:` as a single dict, so `id: !extend uart_bus` fails. Use a
dict-form `uart:` **without an id**; ESPHome merges it into fang's UART and the
`debug.sequence` lists are concatenated (our parser runs after fang's).

## ESP silently goes back to old firmware after flashing
fang enables OTA rollback: if the new firmware crashes in its first minute,
the ESP boots the previous one. Check the firmware build date on the device
page. Cause seen: a scan blocked the loop for ~4 s and tripped the 5 s task
watchdog. Mitigations: LiDAR switch is OFF after every boot,
`watchdog_timeout: 15s`, and the patched `fang_gen2.yaml`.

## Log: `uart took a long time for an operation (4046 ms)`
Cause: fang's parser calls `UARTDebug::log_string()` for every reply line, and
each call ends with `delay(10)`. ~360 lines → ~4 s. Fixed in
`esphome/fang_gen2.yaml` by skipping that loop for `GetLDSScan`.

## Lost or garbled scan lines (scan cut off around 190°)
fang's `rx_buffer_size` is 2048; a scan is ~5 KB. The package raises it to
8192. Heavy DEBUG logging also slows the loop: keep the logger at INFO.

## `Robot Error` briefly shows a fragment like `Ge`
A scheduled `GetErr` collided with a scan reply. Harmless; filter it in
automations.

## `GetMotors` returns all zeros
Seen while the robot was paused (not driving). Retest while it moves. If it
stays zero outside test mode, mapping works without odometry (scan matching).

## Map: few scans matched / map smeared
- Scans too far apart: check the device log for scan timing; lower
  `lidar_interval` or `search_mm` limits.
- Map rotated vs. reality: `lidar_angle_offset_deg` in the add-on options.
- Start over: set `reset_maps: true`, restart the add-on, set it back.

## Entity names show underscores in HA
Keep the YAML names stable (changing them creates duplicate entities) and set
display names in the HA entity registry instead.

## Add-on store: `'GitRepo.clone' blocked ... not enough free space (1.0GB)`
The Supervisor refuses to add a repository when less than ~1 GB is free.
Free space first (old add-on update backups under Settings → System → Backups
are the usual culprit), then add the repository again.

## Add-on store: `remote: Write access to repository not granted ... 403`
Shown when the token in the repository URL cannot read the (private) repo,
despite the wording. Use a fine-grained token with Resource owner = the repo
owner, Repository access = only this repo, Contents = Read-only. Delete the
failed repository entry in the add-on store before adding the URL again.

## Tuning with real data
With `record_scans` on, copy `/share/neato-map/*.rec` (Samba share `share`)
and run `python3 tests/replay.py FILE [angle_offset]` to rebuild the map offline.

## Dock marker (green square) not at the real dock
The map origin is wherever the robot was when the map started. If the map was
reset mid-run, the origin is wrong. Fix: dock the robot, set `reset_maps: true`,
restart the add-on, set `reset_maps: false`, then start the next run from the
dock. Do not restart the add-on again before that run, or the old saved map
loads back.

## Local File camera: "The provided path to the file cannot be read"
The add-on only writes `<robot>_map.png` after the first scan. Create the Local
File camera (path `/config/www/neato-map/<robot>_map.png`) after the robot has
sent its first scans, not before. The camera takes its name from the file name
(`camera.<robot>_map`); the config flow has no name field.

## A docked robot sends no scans
Seen on one robot, not on another with the same firmware: with the "scan
always" switch on, a docked robot sent no scans, while scans arrived normally
once it was cleaning. Cause not found yet. Workaround: first map from a real run.

## Ghost walls / stray dots outside the real walls
Cause: single noisy beams and far returns, integrated as occupied. Fixed in
add-on 0.1.2 (despike, 4.5 m max range, 3-hit rule, no isolated dots). If walls
still double up, the usual cause is a wrong `lidar_angle_offset_deg` or drift;
then clear the map and re-run from the dock. Tunables are the constants
`MAX_RANGE_MM`, `MIN_HITS`, `SPIKE_MM` in `neato_map/app/mapper.py`.

## Walls are thick and stepped instead of one straight line
Drift between scans smears a wall over several cells. 0.1.4 thins them when
drawing (`THIN_REL` in `render.py`, lower = thicker). Real fix needs better
pose estimates (wheel odometry or `GetRobotPos`) or line fitting of walls.

## Dock marker in the middle of the room after add-on updates
Before 0.1.8 a restart reset the pose to the origin on the next scan. Fix:
dock the robot, clear the map (`reset_maps` true, restart, false), start the
next run from the dock. From 0.1.8 on restarts keep the pose.

## Part sizes from photos
Estimating the speaker from a photo with a keyboard as scale gave about
55 mm; the tape said 40.3 x 28.3 x 9.5. Perspective (object closer to the
camera than the reference) makes it look bigger. Always measure with a tape
or calipers before modelling.

## SolidCraft (MCP) cannot export to an arbitrary folder
The SolidCraft MCP server only writes to its recovery folder
(`~/Library/Application Support/SolidCraft/recovery`) unless the server is
started with `--allow-path DIR`; restarting the app with that flag does not
help. Workaround: export there and copy the files out
(`cp ~/Library/Application\ Support/SolidCraft/recovery/<part>.* <dest>/`).
The app's control port needs it started with
`open -a SolidCraft --args --control 7878`.

## Wi-Fi header has no 5 V / ESP 5V pad burned off
The robot's Wi-Fi module header only provides 3.3 V, so the DFPlayer gets 5 V
from a buck converter. On one ESP32-C3 SuperMini the 5V pad came off from too
much soldering heat; that board is powered through its 3V3 pin instead. Tin
pads quickly with a hot, clean tip and do not rework a pad repeatedly. See
`docs/power-wiring.md`.
