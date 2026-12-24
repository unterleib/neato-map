# Project log

## 2026-12-24 (all remaining phrase audio generated)
- 198 speech files with the recipes in docs/voice-phrases.md (vacuum1 = voice
  v2): 136 themed phrases (folders 10, 12-17, 20, 21; 68 per robot) and all 62
  conversation lines (33 + 29). 11 was already done. Cost 5.01 credits.
- Submitted in groups of 6 with about 25 s between groups. With 6-14 s, 3 of
  198 were refused ("max 6 concurrent jobs", not charged) and sent again.
- Leveled with the `level()` function of `tools/level_phrases.py`; result -14.2
  to -13.0 LUFS. Layout: themes `/NN/1PP.mp3` + `/ADVERT/NNPP.mp3`,
  conversations `/MP3/0DDL.mp3` + `/ADVERT/0DDL.mp3`.
- Check: files with an odd length for their text (5) were transcribed, the
  words are right. The other files were only checked for length and loudness;
  the accent needs the owner's ear.
- `homeassistant/conversations.yaml`: line lengths are now measured, not
  estimated (`tools/line_lengths.py`).
- Audio and download links stay off the repo.

## 2026-12-06 (real songs on the first SD card)
- vacuum1's card: the 4 test tones in `/01` replaced by 7 instrumental
  recordings of public-domain songs (La Paloma x2, Cielito Lindo x2,
  De Colores x2, Las Mañanitas), `/10` 1 birthday song, `/11` 4 Christmas
  songs, all through `tools/level_tunes.py --min-seconds 120`. Device YAML
  `tune_count: "7"`. Audio stays off the repo.
- Files keep a readable title after the number (`001_La_Paloma_guitar.mp3`);
  docs/sd-card-build.md explains why that works and how to undo it.
- `homeassistant/audio_themes.yaml` / docs/themes.md: Birthday 1 tune,
  Christmas 4 tunes (what the card now has; the second card needs the same
  counts before the theme script goes live).

## 2026-12-05 (OTA encryption instead of password)
- `esphome/fang_gen2.yaml`: `ota: encryption:` (reuses the api key) instead of
  `password: ${ota_password}`; removes ESPHome's warning "'ota' password
  wastes significant flash and RAM". `ota_password` substitution is no longer
  used. First install over the old password firmware may need one USB flash.

## 2026-12-05 (manual tune/phrase test in the robot package)
- `esphome/neato_audio.yaml`: number `tune_number_<name>` / `phrase_number_<name>`,
  buttons `play_tune`, `next_tune`, `play_phrase` (plays a chosen file from
  /01 or /02, stops the whistle loop first). The bench build had this; the
  production package only had random tune + random phrase, so single tunes
  could not be tested on the robot.

## 2026-12-05 (HA device page: sub-devices)
- Our entities are grouped into ESPHome sub-devices (`devices:` with
  `relation: via`, `device_id` on each entity): `<name> talk` (whistle, talk,
  volume, say something, shut up, busy, theme), `<name> drive` (drive mode,
  pad buttons, throttle, steer), `<name> lidar and sensors` (LiDAR, map stream,
  sensor poll, raw sensors, guard). fang's own entities stay on the main
  device. Reason: one long "Controls" list was hard to use.
  `esphome config` passes; compile and HA behaviour untested.
- Expect new entity IDs for the moved entities (entity keys / device change):
  rename them in the HA entity registry and update dashboards, see
  troubleshooting.

## 2026-12-05 (fix compile error in set_theme)
- `esphome/neato_audio.yaml`: `std::min<int>` / `std::max<int>` in the
  `set_theme` action (int32_t vs int did not compile). See troubleshooting.

## 2026-12-05 (vacuum1 board swap, SD card build)
- vacuum1's ESP32-C3 replaced by a board with a working 5V pin: now power
  variant B (buck 5 V -> ESP 5V pin + DFPlayer, header 3V3 unused). Same
  pins (GPIO4/5/3 for the DFPlayer, GPIO7/6 robot UART).
- New `tools/copy_sd_card.sh` (macOS: FAT32 check, sorted copy, removes
  `._*` files, count check, eject) and `docs/sd-card-build.md`.
- vacuum1 card assembled: /01 4 test tones, /02 16 phrases, /11 8 Christmas
  phrases (leveled with level_phrases.py --theme 11), /ADVERT 24.
- Device YAML now uses the top audio branch (themes + conversations);
  `esphome config` passes with ESPHome 2026.11.2.
- Troubleshooting: new board = new MAC = new HA entity IDs (see there).

## 2026-12-05 (robot conversations)
- New `docs/conversations.md`, `phrases/conversations.txt`: 6 everyday and
  4 themed dialogues between the robots (62 lines). Plan stage: no audio,
  nothing flashed, nothing created in HA.
- `esphome/neato_audio.yaml`: action `say_line` (n = dialogue*10 + line),
  `/ADVERT/0DDL.mp3` over a tune, `/MP3/0DDL.mp3` otherwise. `esphome config`
  passes; not compiled or flashed.
- New `homeassistant/conversations.yaml` (helper, script with the dialogue
  table, automation) and `tools/line_lengths.py` (real line lengths).
- `homeassistant/audio_automations.yaml`: random phrases skip while the
  robots talk.

## 2026-12-05 (vacuum1 voice v2)
- `docs/voice-phrases.md`: new vacuum1 recipe (native Spanish speaker
  description, language auto, speech rate 0.85), picked by ear after the
  old recipe sounded American on a new line.

## 2026-12-05 (vacuum1 themed lines more Spanish)
- `phrases/themes_vacuum1.txt` rewritten: Spanish opener + short broken
  English + Spanish closer in every line, after a test take with plain
  English lost the accent (see voice-phrases.md, tried and dropped).

## 2026-12-05 (themes: holidays, seasons, birthdays)
- New `docs/themes.md`: theme folders 10-21 (birthday, Christmas, New Year,
  Valentine's, Fiesta Mexicana, Fourth of July, Halloween/Día de Muertos,
  Thanksgiving, hurricane season, snowbird season), SD layout
  (`/NN/001..` tunes, `/NN/1PP` + `/ADVERT/NNPP` phrases), public-domain
  tune list, HA logic. Plan stage: no audio made, nothing flashed.
- `esphome/neato_audio.yaml`: action `set_theme` (folder, tunes, phrases,
  mix), kept across reboots; themed tune loop and themed/default phrase mix;
  diagnostic sensor `audio_theme_<name>`. `esphome config` passes.
- `homeassistant/audio_themes.yaml`: birthday toggle + calendar check
  automation, theme template sensor, theme-table script, send-theme
  automation. `audio_automations.yaml`: whistle start sends the theme first.
- `phrases/themes_vacuum1.txt`, `phrases/themes_vacuum2.txt`: 76 themed
  phrases per robot (draft for approval).
- `tools/level_phrases.py --theme NN`; new `tools/level_tunes.py` (levels
  music to -12.5 LUFS, repeats short pieces).

## 2026-11-30 (voices and phrases)
- New `docs/voice-phrases.md`: one character per robot (vacuum1 grumpy and
  deadpan, vacuum2 cheerful with feisty jabs), the exact TTS voice recipes
  (Higgsfield `qwen_audio_tts`, preset voice + description + seed), both
  16-phrase lists and what was tried and dropped.
- New `tools/level_phrases.py`: levels raw TTS MP3s to the tune loudness
  (-12.5 LUFS target) and writes the `/02` + `/ADVERT` SD layout.
- `phrase_count` 20 -> 16 in `esphome/neato_audio.yaml`, both bench YAMLs and
  `docs/audio.md`. Tested on the bench with the vacuum1 set; vacuum2 set
  accepted by ear (some phrases with lighter accent).
- `.gitignore`: audio files (mp3/wav/ogg/m4a/flac) are never committed. The
  repo holds only code, docs and phrase texts; the SD card test tones are
  generated by `tests/sd_test_tones.py`, voiced phrases and tunes stay off
  GitHub.

## 2026-11-30 (bench USB flash)
- `esphome/bench/audio_bench_usb.yaml`: bench YAML without Wi-Fi secrets for
  flashing from a computer over USB; Wi-Fi set afterwards with Improv.

## 2026-11-30 (power from the mainboard)
- Wiring diagram and `docs/audio.md`: the DFPlayer takes 5 V from the robot
  mainboard's 5 V pin (same feed as the C3); MP1584/fuse moved to a fallback.

## 2026-11-30 (wiring diagram)
- `docs/images/dfplayer-wiring.svg`: ESP32-C3 + DFPlayer + speaker + 1 kOhm +
  470 uF + MP1584 wiring diagram, shown in `docs/audio.md`.

## 2026-11-30 (SD test tones)
- `tests/sd_test_tones.py`: builds the SD folders (/01, /02, /ADVERT) with
  numbered beep test files, so the bench and robots can be checked by ear.

## 2026-11-30 (MP3 player bench test)
- New `esphome/bench/audio_bench.yaml`: spare ESP32-C3 (or classic ESP32)
  with the same `neato_audio.yaml`, pins and SD layout as the robots, plus
  bench-only tests: SD file counts read back from the player (total, /01,
  /02), player status/errors, play tune/phrase by number, next tune, advert
  test, walk through every file. Docs: `docs/audio-bench.md`.

## 2026-11-30 (MP3 player: whistled tunes and phrases)
- New `esphome/neato_audio.yaml`: DFPlayer Mini on its own UART (TX GPIO4 via
  1 kOhm, RX GPIO5, BUSY GPIO3). Whistle switch loops random tunes from /01,
  phrases play as "adverts" over a running tune (/ADVERT) or from /02.
  Volume, Talk switch, Say Something / Shut Up buttons, HA actions
  `whistle_start`, `whistle_stop`, `say_phrase`.
- `fang_gen2.yaml`: `uart:` is now a list and all 54 `uart.write` name
  `id: uart_bus`. New `esphome/fang_ha.yaml` (copy of fang's `ha.yaml`, same
  change). `neato_map/sensors/guard.yaml` use `id: !extend uart_bus`.
  Devices with the MP3 player must load `fang_ha.yaml` instead of fang's
  `config/comp/ha.yaml`; devices without it can keep fang's file.
- New `homeassistant/audio_automations.yaml`: whistle on cleaning / off on dock
  power, random phrase every 2-6 min while cleaning.
- Docs: `docs/audio.md` (wiring, SD card layout, entities, test steps).

## 2026-11-29 (guard: turn after backing up)
- After a cliff or bump the guard now backs up 100 mm and then turns ~45 deg
  left in place (`guard_turn_mm` 94, `guard_turn_speed` 60), so she faces
  away and the next stick push doesn't go straight back at the edge.

## 2026-11-29 (safety guard v3.1)
- v3 table test passed: the robot stopped at the edge (cliff 140 mm) and backed
  up; no fall. But driving stuttered (move, stop, wait). Cause: every short
  stop switched LiDAR scans back on; a scan blocks the serial line, the cliff
  readings pause, the freshness gate stops her, which counts as stopped again.
- `neato_guard.yaml`: scans only after `guard_scan_idle_ms` (1500 ms) without
  any stick input, not on every stop.

## 2026-11-29 (safety guard v3)
- Floor-edge test with v2: the robot still drove over a table edge. No ESP
  stall any more, but the serial line went ~1.8 s without a cliff reading while
  each joystick move asked for 300 mm, so she drove on blind.
- `neato_drive.yaml`: moves are now short (`joy_lead_ms` 400: distance = speed
  x 0.4 s, e.g. 40 mm at 100 mm/s, replaces `joy_refresh_mm`). With the guard,
  no new move is sent unless a cliff reading showing floor is < 300 ms old
  (`joy_sensor_max_age_ms`); otherwise the wheels stop.
- `neato_guard.yaml`: resend timeout 800 ms (was 300) so requests don't pile
  up; feeds the freshness gate.

## 2026-11-29 (safety guard v2)
- Root cause of the delay: fang's per-line `log_string()` (10 ms pause per
  line) on every sensor reply blocked the ESP loop ~1 s (`uart took a long
  time ... 1143 ms`). `fang_gen2.yaml` now skips per-line logging for sensor
  replies and SetMotor echoes.
- First test: ~2 s reaction delay (robot caught at the table edge). Guard v2:
  request/answer pacing instead of fixed 120 ms polling, LiDAR paused while
  moving, joystick enable only on start. Testing on blocks only until fixed.

## 2026-11-29 (safety guard, stage 1)
- New optional package `esphome/neato_guard.yaml` + `docs/safety-guard.md`:
  in drive mode the ESP polls cliff/wheel-drop/bumpers every 120 ms and stops
  the wheels itself (cliff >= 40 mm or bumper: stop + back up 100 mm; wheel
  drop: stop). 3 trips in 10 s turn drive mode off. Not yet tested on a robot.
- `neato_drive.yaml`: new global `drive_hold`; the joystick ignores input
  while it is set and clears it once the stick is centred. No change without
  the guard.

## 2026-11-29 (live safety sensors)
- H1 result with the live card: drop sensors 0 mm on the surface, ~140 mm
  over a table edge, ~182 mm lifted (wheel drop on). Bumpers on when pressed.
  Cliff threshold set to ≥ 40 mm in the design. Carpet and the darkest floor
  read 0 mm, so no false cliffs. Test H1 passed.
- New optional package `esphome/neato_sensors.yaml` + `docs/live-sensors.md`:
  drop (cliff), wheel-drop, bumper, wall, accel Z and magnetic sensors as
  read-only HA entities, polled while `sensor_poll_<robot>` is on. Built
  because reading these through raw commands and copied logs was too slow for
  test H1. Config validated with ESPHome 2026.11.1 (stand-in for fang).
- Finding: bumper bits read fine over serial (LFRONTBIT = 1 when pressed).
  Lifting the robot during a clean gives robot error 239, shown on the robot
  as "Please put me down on the floor" (fang's Robot Error entity shows
  `239 -`). `DropSensorLeft/Right` read 0 mm in all 4 samples so far.

## 2026-11-29 (exploration mode design)
- First H1 attempt: robot driven over a table edge in drive mode, caught by hand (no cliff
  stop in TestMode, as expected). Drop sensors read 0 mm in TestMode. See
  troubleshooting. H1 must be done by hand with drive mode off.
- New `docs/exploration-design.md`: design only, nothing built or flashed.
  Goal: do from outside what the stock software does, kept lean. Planner in
  the add-on, reflexes on the ESP (cliff, wheel drop, bumper, LiDAR stop,
  deadman). Mapping: anchor wall, wall-follow outline, then fill the gaps
  from the nearest viewpoints, then return. Lawnmower rows only as an
  optional coverage mode. Hand tests at a table edge before floor tests.
- First draft had a heavier safety framework (latching, map layers, many
  parameters); trimmed on request to the stock-robot level. Magnetic strips
  and accelerometer are optional extras.

## 2026-11-29 (README illustration)
- Added `docs/images/neato-map-overview.svg`, a hand-drawn SVG overview shown
  at the top of the README: robot LiDAR, ESP32-C3 on UART, UDP to the add-on,
  live map with the cleaned path and the drive joystick. Plain SVG, no AI
  image service; edit it in any text or vector editor. It has its own dark
  background, so it reads on GitHub light and dark themes. The map is made up
  (not a real floor plan).
- Removed a robot name that had slipped into `docs/firmware-research.md`.

## 2026-11-29 (firmware research)
- Added dashboard/neato-joystick-card.js: a self-contained Lovelace analog
  thumb-stick that drives the joystick numbers with a release-to-stop deadman,
  plus a "Neato Drive" HA dashboard (one stick per robot + STOP).
- Added analog hold-to-move joystick to esphome/neato_drive.yaml: two numbers
  (drive_throttle/drive_steer) mixed to differential wheel moves with a
  deadman watchdog. Docs: docs/manual-drive.md. Needs an ESP reflash to use.
- Captured live GetDigitalSensors/GetMotors/GetAnalogSensors field lists ->
  docs/sensor-fields-gen2.md. Bumpers are digital bits; wheel encoders
  (PositionInMM) give odometry; MagSensor* reads magnetic boundary strips;
  DropSensor* + accelerometer give cliff/pickup detection.
- Captured the full gen2 serial command set (40 commands) via `Help` at DEBUG;
  saved as `docs/serial-command-set-gen2.md`. Confirmed no `GetRobotPos` on
  gen2; `GetMotors`, `PlaySound`, `Upload` present.
- New `docs/firmware-research.md`: what is known about the gen2 serial shell, safe/unsafe command list, discovery plan. Read-only discovery only.

## 2026-11-28
- LiDAR test: `GetLDSScan` answers during normal cleaning (360°, ~5 Hz spin).
- LiDAR sector sensors on the ESP; fixed `!extend` error (dict-form uart).
- Firmware rollback traced to a 4 s blocking scan vs. the 5 s watchdog;
  watchdog raised, LiDAR off at boot.
- Root cause of the 4 s block found (per-line logging with `delay(10)` in
  fang); patched copy `esphome/fang_gen2.yaml`.
- Add-on v0.1.0: UDP receiver, scan-matching occupancy map, PNG output.
  Simulator test: < 1 cm mean pose error at 300–450 mm per scan.
- Repo switched to public; setup no longer needs a GitHub token.
- First live run: scans reached the add-on every ~1.7 s (freeze fix works), but
  only 4 of 14 scans matched (scores 0.25-0.31). Cause found: the first 4 scans
  were all placed at the dock unmatched. Add-on 0.1.1 fixes it and records raw
  scans for offline tuning.
- With 0.1.1 the first live map built cleanly (20 of 27 scans matched,
  scores 0.74-0.91, scans every ~2 s). Shown with a Local File camera +
  picture-entity card.
- Open: test `GetMotors` while driving; test hidden `GetRobotPos Raw|Smooth`
  (documented for gen3) on gen2.
- Map origin was off: the map had been reset ~2 min into a run, so the
  origin was the robot's position at that moment, not the dock. Fix: clear
  the map while the robot is docked (`reset_maps: true`, restart the add-on,
  set it back to `false`). The next run from the dock then sets the origin.
  Note: `reset_maps: false` only takes effect at the next add-on restart; the
  first scan of the next run overwrites the saved map file.
- Second robot added with the same device YAML (only `name` differs). Its map
  file was created by its first scan while cleaning; docked, it did not answer
  scans (cause not yet found), so the Local File camera could only be created
  after that first run started. Map card added next to its tiles.
- Add-on 0.1.2: map filters against echo/ghost points outside real walls
  (live map showed stray dots and a faint double line beyond walls). Beam
  despiking (250 mm), max range 4.5 m, wall drawn only after 3 hits plus a
  wall neighbour. Simulator unchanged (mean error 7 mm at 300 mm steps).
- README: added a work-in-progress / no-expectations notice at the top.
- Add-on 0.1.3: render-only wall cleanup (needs floor within 2 cells, blobs
  under 6 cells dropped) after feedback that stray black dots outside the walls
  were disturbing. Path (blue line) kept. Straight-line fitting of walls not
  done yet (idea: Hough/segment fit at render time).
- Add-on 0.1.4: render-time wall thinning (`THIN_REL` 0.5). Cause of thick,
  stepped walls: small heading/position drift between scans smears a wall over
  2-4 cells. A proper fix would be better scan matching (odometry) or
  line fitting; thinning is the cheap first step. Not yet verified on real data.
- Add-on 0.1.5: wall straightening at render time (Hough + least-squares
  segments). Tested in the simulator only; walls are drawn straight but not
  forced to right angles, since the map is rotated by the dock heading.
- Add-on 0.1.6: option `wall_style` (`detailed` default / `clean`). Feedback:
  thinning and straight lines removed useful detail (furniture shapes), so the
  detailed cell view is the default again; `clean` stays available.
- Add-on 0.1.7: `wall_style` `balanced` (default): detail kept, only stretches
  over 1.5 m straightened. Feedback: `detailed` still looked rough, `clean` lost
  detail. Root cause of the roughness is pose drift between scans (see
  troubleshooting); better pose estimates are the real fix.
- Add-on 0.1.8: pose/path/last-scan time persisted with the map. Bug found on
  the live map: every add-on restart (several updates in a row) treated the
  next scan as "new run, pose = dock", so the dock marker ended up where the
  robot stood, not at the dock. Lesson: do not restart/update the add-on while
  a robot is driving (before 0.1.8); maps made across restarts need a clear.
- Add-on 0.1.9: dropped deprecated `build.yaml` (Supervisor warning "build.yaml
  is deprecated, move build parameters into the Dockerfile"); base image now
  `FROM ghcr.io/home-assistant/base:3.21` in the Dockerfile.
- Second robot's new entities renamed in the HA registry to short IDs and Title Case names (e.g. `sensor.<robot>_lidar_front` "LiDAR Front", `switch.<robot>_map_stream` "Map Stream"); the ESPHome names stay unchanged so unique IDs do not change.
- Add-on 0.1.10: map picture written every 1 s (was 5), state every 10 s, plus
  `viewer.html` that reloads the picture every second for an iframe card.
  Observed delay before: ~5 s save interval + ~10 s camera polling in the
  dashboard. Scan interval on the ESP (1.5 s) not changed yet; lowering it is a
  separate hardware-risk test.
- ESPHome package `esphome/neato_drive.yaml` (optional): manual drive pad for
  mapping without vacuuming. Config validated with `esphome config`; NOT yet
  tested on a robot. First test must be short steps with a person standing next
  to the robot.
