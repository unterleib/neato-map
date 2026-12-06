# Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-11-28 | Use the robot's own LiDAR, no extra sensors for the map | `GetLDSScan` works while cleaning |
| 2026-11-28 | HA add-on, not a custom integration | Runs isolated in its own container; a bug can't break HA; updates via the add-on store |
| 2026-11-28 | Own scan matcher in numpy instead of BreezySLAM | BreezySLAM isn't on PyPI and needs compiling; numpy + Pillow come from Alpine packages; simple to maintain |
| 2026-11-28 | Map origin = dock | Every run starts at the dock, so runs line up without global relocalisation |
| 2026-11-28 | UDP broadcast by default | No IP needed in the device YAML; add-on uses host network |
| 2026-11-28 | Ship a patched copy of fang `gen2.yaml` | fang logs each reply line with a 10 ms pause; a scan froze the ESP ~4 s. Drop the copy once fixed upstream |
| 2026-11-28 | No software no-go zones | gen2 firmware can't replan around zones; only stop/home is possible over serial. Magnetic boundary strips are the reliable option |
| 2026-11-28 | Repo made public | Private add-on repos need a token in the add-on store URL and in ESPHome; fine-grained tokens kept failing (403). The repo holds no private data |
| 2026-11-29 | README illustration is a hand-written SVG in `docs/images/` | Free, tiny, diffable, editable by hand; own background so it works in GitHub light and dark mode; the map in it is invented, no real floor plan |
| 2026-11-29 | Firmware research is read-only over the serial shell; no dumping, flashing or calibration commands | A bricked robot can't be replaced (Neato is gone); proprietary images can't go in a public repo |
| 2026-11-29 | Exploration: reflexes on the ESP, planner in the add-on; keep it at stock-robot level, no heavy framework | Wi-Fi lag or an add-on crash must never be able to cause a fall or a hard hit |
| 2026-11-29 | Mapping = outline + fill gaps, no lawnmower rows | LiDAR sees ~4.5 m, so rows waste time; rows stay as an optional coverage mode |
| 2026-11-29 | After a cliff trip: stop, back up straight, then turn | Turning in place swings the front corners further over the edge |
| 2026-12-05 | Themes as SD folders 10-29, theme chosen in HA, robot only stores folder + counts | Calendar and date logic are easy in HA and need no reflash; DFPlayer has one ADVERT folder, so themed adverts are numbered `NNPP` (< 3000) |
| 2026-12-05 | Birthday from the HA calendar by keyword (birthday/cumple/geburtstag) | Birthdays already live in the owner's calendars as normal (often timed) events; no second list to keep |
| 2026-12-05 | Themed phrases mixed with default phrases (70 % holidays, 30 % seasons, 80 % birthday) | Characters stay recognisable, small theme sets repeat less |
| 2026-12-05 | First themed music = existing public-domain recordings, whistled later | Faster to get running; composition AND recording must be free (no modern covers) |

## Live map update speed (2026-11-29)
Delay between robot movement and picture was 5-15 s: 5 s write interval plus
Home Assistant's ~10 s still-image polling of camera entities. Chosen: write
every 1 s (cheap: ~40 ms render) and show it through a self-reloading page in
an iframe card. Not chosen yet: scan interval below 1.5 s on the ESP (more UART
and Wi-Fi load; to be tested separately).

## Mapping without vacuuming (2026-11-29)
Options considered: (1) eco mode in a normal run (quieter, vacuum still on),
(2) normal clean with vacuum disabled (not possible: the clean routine controls
the motors and test mode ends a clean), (3) own drive commands in test mode.
Chosen: (3), manual first (button pad, short steps, idle timeout), because
automatic driving would need our own cliff/bumper handling. Automatic
exploration is a later, separately tested step.
| 2026-11-29 | Guard checks run inside the UART reply parser on the ESP | The stop goes out the moment a bad value arrives, with no HA or Wi-Fi in the loop |
| 2026-11-29 | Cliff threshold 40 mm | Floor/carpet/dark floor read 0, a table edge 140 mm: large margin both ways |
| 2026-11-29 | No per-line UART logging for sensor replies and SetMotor | `log_string()` waits 10 ms per line; at safety polling rates that blocked the ESP ~1 s |
| 2026-11-29 | Joystick moves only 0.4 s ahead and only with a fresh cliff reading (< 300 ms) | A stalled serial line must stop the robot, not let a long move run on blind |
| 2026-11-29 | In drive mode, LiDAR scans only after 1.5 s without stick input | A scan pauses the cliff readings; scanning at every short stop made driving stutter |
| 2026-11-29 | Guard recovery: back up 100 mm, then turn ~45 deg left | Owner's request; same order as the stock robot (back first, then turn). Always left for now; turning away from the tripped side can come later |
| 2026-11-30 | MP3 player: DFPlayer Mini on its own UART of the ESP32-C3, 5 V from the battery via a buck | No extra microcontroller; the C3's 3.3 V can't supply the player at full volume |
| 2026-11-30 | Make fang's `uart:` a list and give every `uart.write` an id (in our copies of gen2/ha.yaml) | ESPHome can't add a 2nd UART to a dict-form `uart:`; with 2 UARTs an id-less `uart.write` is ambiguous |
| 2026-11-30 | Phrases as DFPlayer "adverts" over the tune, same files in /02 for silence | The tune resumes by itself after a phrase; no state to track on the ESP |
| 2026-11-30 | Start/stop and phrase timing in HA automations, tune looping on the ESP | Timing is easy to change without reflashing; looping needs the player's end-of-track event |
| 2026-11-30 | Bench test on a spare ESP32 with the unchanged audio package | The robots' C3 boards are built in; same package and pins means a bench pass carries over |
| 2026-11-30 | DFPlayer 5 V from the robot mainboard's 5 V pin (owner's setup), not a separate buck | That 5 V already feeds the C3; a separate converter is the fallback if loud notes reset the ESP |
| 2026-11-30 | Phrases via cloud TTS (Higgsfield Qwen TTS) with a fixed recipe per robot, not a cloned voice | About 0.02 credits per phrase; the description controls accent and mood; the recipe (preset + text + seed) reproduces the same voice later |
| 2026-11-30 | Each robot gets its own character and phrase list | Two robots saying the same lines in different voices was not wanted |
| 2026-11-30 | Phrases leveled to the tunes' loudness (-12.5 LUFS) | Phrases interrupt the tunes, so a level jump is obvious; raw TTS was 17 dB quieter |

## Robot conversations: HA sequences, timed by line length (2026-12-05)
- Home Assistant plays the lines in turn on both robots; the robots do not
  talk to each other directly (no new firmware link, works across rooms).
- The next line waits for the previous line's real length (+0.7 s), not the
  DFPlayer BUSY pin: during an advert over a tune BUSY never goes high.
- Own number range `/ADVERT/0101`-`0999` (+ the same in `/MP3`), so it never
  clashes with default phrases (`0001`-`0099`) or themes (`1000`-`2999`).
- Only when both robots clean; dropped the moment one stops. Max 2 per run.

- 2026-12-05: a robot's device YAML points at the top of the stacked audio
  branches (MP3 + themes + conversations) instead of the first one, so the
  SD card can already carry theme folders. The extra actions do nothing
  until Home Assistant calls them.
- 2026-12-05: group our add-on entities as ESPHome sub-devices (talk, drive,
  lidar and sensors) instead of using entity_category: HA shows them as
  separate cards under the robot, not one long Controls list.
  entity_category only moves things to "Configuration"/"Diagnostic", which
  would hide the controls.

- 2026-12-06: keep both versions of a song when two recordings were found
  (e.g. La Paloma guitar + piano) instead of picking one: more variety in the
  tune loop, nothing to judge without listening. Short pieces are repeated to
  at least 120 s (not 180 s), so a 3-minute song is not played twice in a row.
- 2026-12-06: song files named `NNN_Title.mp3`. The DFPlayer reads only the
  leading digits, humans read the title. Fallback: strip the titles.
