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

## Robot drove off a table edge in drive mode (2026-11-29)
Test H1 (cliff values at a table edge) was done with the joystick in drive
mode; the robot drove over the edge without stopping and was caught by hand.
The drop sensors are not streamed: a value only exists when
`GetAnalogSensors` is sent at that moment, and only one was sent (later). Expected: in TestMode the
stock firmware does **not** stop for cliffs, and `neato_drive.yaml` has no
cliff check yet. Rule: until the ESP reflexes exist (exploration design,
stage 1), never drive on a raised surface; for H1 keep drive mode **off** and
move the robot by hand.
One `GetAnalogSensors` reply in TestMode (robot level, AccelerometerZ ≈ 1000 mG)
showed `DropSensorLeft,mm,0` and `DropSensorRight,mm,0`. Unknown yet whether 0
means "floor close", "sensor off in TestMode" or "no reading". Next: read the
values with TestMode off, flat and held over an edge, to see if they change.
Second try (TestMode on): front lip over the table edge, drive wheels still on
the table → `DropSensorLeft/Right` still 0 mm. So either the drop sensors sit
further back than the front lip, or they read 0 in TestMode. Next: find the
two drop sensor windows on the underside, put those over the edge, and read
once with TestMode on and once with it off.
Later samples: still 0 mm (4 readings, TestMode on and off). Lifting the robot
during a normal clean raised robot error 239 ("Please put me down on the
floor"), so the firmware itself does detect a pickup. `GetDigitalSensors`
showed the bumper bit working, wheel-drop bits 0 at that moment. Next: watch
the live entities from `neato_sensors.yaml` while holding the robot.
Solved with the live entities: the drop sensors work. Over the edge they read
~140 mm, lifted ~182 mm, on the surface 0 mm (see `sensor-fields-gen2.md`).
The earlier 0 readings were taken with the sensor windows still over the table.

## Guard reacts ~2 s late (2026-11-29)
First guard test: bump or table edge -> ~2 s until stop/back-up. Fix in guard
v2: one request at a time (wait for the answer), no LiDAR scans while moving,
fewer joystick commands. Also check Logger select is INFO, not DEBUG. Test
only on blocks until the delay is measured below ~0.3 s.
Root cause found in the log of the v1 test (Logger at INFO): `uart took a long
time for an operation (889 ms / 1143 ms)`. fang's parser calls `log_string()`
for every reply line, and that pauses 10 ms per line. The safety polling
returns ~12-18 lines per reply several times per second, so the ESP loop was
blocked ~1 s at a time. Fix in `fang_gen2.yaml`: no per-line logging for
GetAnalogSensors, GetDigitalSensors, GetMotors and SetMotor echoes (same fix
as for GetLDSScan earlier). Also seen: the robot runs commands strictly in
order, so moves already queued run before a stop; the joystick now sends
fewer commands.

## Robot drove over the edge with guard v2 (2026-11-29)
Log: the guard itself worked (pickup -> wheel drop, edge -> cliff + back-up),
but on one straight run there were no `GetAnalogSensors` answers for ~1.8 s.
The joystick kept sending moves of ~250-300 mm each, so the robot kept going
without any cliff check and the first reading after the gap was already over
the edge. Lesson: a reflex is only as fast as its slowest reading, so motion
must depend on fresh readings. Fix in v3: moves only reach 0.4 s ahead, and no
move is sent unless the last cliff reading showing floor is < 300 ms old.

## Stop-and-go driving with guard v3 (2026-11-29)
Safe, but the robot moved a bit, stopped, waited, moved again. Log: the
`lidar_scan_always` switch flipped on and off every second and `GetLDSScan`
ran between the moves. Each tiny stop counted as "standing still", a scan
started, the cliff readings paused for its ~0.5-1 s, and the freshness gate
held the next move back. Fix (v3.1): scans only after 1.5 s with no stick input.

## Second UART for the MP3 player (2026-11-30)
Tried and failed (ESPHome 2026.11.1, `esphome config`):
1. Package with `uart: [- id: uart_dfplayer ...]` next to fang's dict-form
   `uart:` -> the list replaced fang's bus, `uart_bus` disappeared.
2. `- id: !extend uart_bus` while fang's `uart:` is a dict -> "Source for
   extension ... not found" (seen earlier).
3. fang's `uart:` as a list + 2nd UART -> "Too many candidates found for 'id'
   type 'uart::UARTComponent'" on every `uart.write` without an id (54 in
   gen2.yaml, 2 in fang's ha.yaml).
Works: list form + `id: uart_bus` on every write (our `fang_gen2.yaml` and
`fang_ha.yaml`), packages use `!extend`. The debug parsers still run in
package order (fang, LiDAR, sensors, guard). A full compile could not be run
in the cloud session (PlatformIO registry blocked); it is compiled on the
first install in the HA ESPHome add-on.

If the MP3 player is silent: check 5 V at VCC, common GND, card is FAT32,
files named as in `docs/audio.md`, speaker on SPK_1/SPK_2, Volume > 0. If
Busy never turns on, check the BUSY wire to GPIO3.

## Phrases much quieter than the tunes (2026-11-30)
Raw TTS MP3s measured about -29 LUFS, the tunes -12.5 LUFS. Fix: run
`tools/level_phrases.py` (compressor + gain + limiter). A single-pass ffmpeg
`loudnorm` did not work: on clips under 3 s it left three files at -34 LUFS.

## Some phrases lose the Spanish accent (2026-11-30)
With the same voice recipe, 6 of 22 phrases came out British or American.
A stronger accent description did not fix them by ear; they were dropped.
Keep Spanish words in every phrase and check each file by ear before it goes
on the card. Details in `docs/voice-phrases.md`.

## New ESP board: all entities come back with new IDs (2026-12-05)
After swapping a robot's ESP32-C3 the device re-joined Home Assistant with
new entities named `<area>_<name>_...` (e.g. `binary_sensor.<area>_vacuum1_ext_power_present`)
and the old ones were gone. Cause: ESPHome entity unique IDs contain the MAC
address, so a new board = new entities, and HA now prefixes new entity IDs
with the area. Automations, the template vacuum and dashboards still used
the old IDs and showed nothing. Fix: rename the entity IDs back in the
entity registry (Settings > Entities, or the HA API), dropping the area
prefix. Add-on entities whose IDs already contained the area keep them.
To avoid it: rename the entities right after the new board is adopted,
before anything else, or keep the old board's ESP (same MAC) when possible.

## Compile error `no matching function for call to 'min(int32_t&, int)'` (2026-12-05)
First real compile of the themes code in the HA ESPHome add-on failed in
`set_theme`: `std::min(tunes, 99)` mixes `int32_t` (long on ESP-IDF) with
`int`. `esphome config` does not compile C++, so it passed. Fix: explicit
`std::min<int>` / `std::max<int>`. Lesson: a lambda change is only verified
by a real compile; the add-on log is the test.

## Warning: 'ota' password wastes significant flash and RAM (2026-12-05)
Came from our `fang_gen2.yaml` (copied from fang's gen2.yaml), which set
`ota: password:`. With an api encryption key present ESPHome prefers
`ota: encryption:` (no extra mbedTLS cost). Fixed there. Switching a device
that currently runs password-OTA firmware: the first wireless install can be
rejected (the old firmware still asks for the password); flash once over
USB (web.esphome.io, "Manual download" > factory image), later installs are
wireless again.
