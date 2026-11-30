# MP3 player bench test (spare ESP32, no robot)

Test the whole audio chain on the table before touching a robot. The bench
uses the same package (`esphome/neato_audio.yaml`), the same pins and the same
SD card layout as the robots, so a pass carries over 1:1.

YAML: `esphome/bench/audio_bench.yaml`.

## Board
- **ESP32-C3 devkit / SuperMini (recommended):** same chip as the robots,
  YAML works unchanged.
- **Classic ESP32 devkit:** in the YAML set `audio_tx "17"`, `audio_rx "16"`,
  `audio_busy "4"` and replace `variant: ESP32C3` with `board: esp32dev`
  (GPIO3/5 are boot/serial pins there).

## Wiring (breadboard)
Same as `docs/audio.md`, only the power source differs:

| From | To |
|---|---|
| 5 V (see below) | DFPlayer VCC, 470 uF capacitor + |
| GND | DFPlayer GND, ESP GND, capacitor - |
| ESP GPIO4 | 1 kOhm -> DFPlayer RX |
| ESP GPIO5 | DFPlayer TX |
| ESP GPIO3 | DFPlayer BUSY |
| Speaker | DFPlayer SPK_1 / SPK_2 |

5 V, pick one:
- **A, quick:** the devkit's `5V` (VBUS) pin while it runs from USB. Fine up to
  medium volume; at full volume the USB port may brown out.
- **B, more current:** a separate 5 V supply (1 A or more) -> DFPlayer VCC,
  common GND with the ESP.

## Steps
Test card with beep tones (tune N = N beeps, phrase N = N quick beeps):
`python3 tests/sd_test_tones.py <out_dir> [tunes] [phrases]` (numpy + ffmpeg),
then copy the folders inside `<out_dir>` to the card.

1. **SD card (on your computer):** FAT32, folders `/01/001.mp3 ...`,
   `/02/001.mp3 ...`, `/ADVERT/0001.mp3 ...` (see `docs/audio.md`). Any MP3s
   work for the test; on a Mac run `dot_clean -m /Volumes/<CARD>`.
2. **New device (HA):** Settings > Apps > ESPHome > + New device > Continue >
   name `audiobench` > Skip > ESP32-C3. Then Edit, select all, paste
   `audio_bench.yaml` (set `<USER>`, `tune_count`, `phrase_count`), Save.
3. **First flash (USB):** Install > Manual download > Factory format. Open
   https://web.esphome.io in Chrome or Edge, plug the board in by USB,
   Connect, Install, choose the downloaded file. Later installs go over Wi-Fi.
   Or from a Mac/PC shell: `esphome/bench/audio_bench_usb.yaml` (set `<USER>`)
   with `pip install esphome` then `esphome run audio_bench_usb.yaml`; it has
   no Wi-Fi inside, set it afterwards at https://web.esphome.io > Connect >
   Configure Wi-Fi (Improv).
4. **Adopt (HA):** Settings > Devices & services: the new ESPHome device shows
   up as discovered; click Configure / Submit.
5. **Test (HA device page "Audio Bench"):**

| Press / set | Expected |
|---|---|
| (boot) | Player Status shows `card OK` |
| SD Check | SD Files Total / Folder 01 / Folder 02 match the card. Total counts /ADVERT too |
| Test Track Number = 1, Play Tune Number | first tune plays, Busy on, Now Playing `/01/001.mp3` |
| Next Tune | next tune in /01, wraps after `tune_count` |
| Volume slider | louder / softer (0-30) |
| Advert Phrase Number while a tune plays | tune pauses, phrase, tune continues |
| Play Phrase Number | phrase from /02 |
| Say Something | random phrase (advert if a tune plays, else /02) |
| Whistle switch on | random tunes in a loop; off = silence |
| Walk All Tunes / Walk All Phrases | 4 s of every file in order; a gap or Player Status `track not found` = a missing or misnamed file |
| Shut Up / Stop | silence |

Also test the HA actions the automations use (sidebar Tools > Actions; called
Developer tools before HA 2026.8): `esphome.audiobench_whistle_start`, `esphome.audiobench_whistle_stop`,
`esphome.audiobench_say_phrase` with `n: 0`.

## If something is wrong
- Player Status stays empty: RX/TX swapped, or no 5 V / no common GND.
- `card OK` but no sound: speaker on SPK_1/SPK_2? Volume > 0?
- Folder count lower than expected: hidden `._` files, or names not `001.mp3`.
- Clicks, resets at high volume: add/check the 470 uF capacitor, use option B.
- The log (ESPHome > audiobench > Logs) shows every player reply
  (`Received message cmd ...`).

When everything passes, move the DFPlayer, speaker and converter to the robot
and flash the robot YAML; nothing in the audio package changes.
