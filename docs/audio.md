# MP3 player: whistled tunes and phrases (DFPlayer Mini)

While the robot cleans it loops whistled tunes from an SD card and now and then
says a short phrase. On the dock it goes quiet. Everything hangs off the
existing ESP32-C3; no second microcontroller.

Files: `esphome/neato_audio.yaml` (ESPHome package),
`homeassistant/audio_automations.yaml` (HA automations).

Test it on the table first with a spare ESP32: `docs/audio-bench.md`.

## Parts (per robot)
- DFPlayer Mini (YX5200 or compatible) + microSD card (1-32 GB)
- Speaker 4-8 Ohm, max 3 W (mount: speaker cradle, see the project notes)
- 1 kOhm resistor, 470 uF / 16 V electrolytic capacitor
- 5 V comes from the robot mainboard's 5 V pin (the same feed as the C3)

## Wiring

![DFPlayer wiring](images/dfplayer-wiring.svg)

| From | To | Note |
|---|---|---|
| Robot mainboard 5 V | DFPlayer VCC | same 5 V feed the ESP32-C3 already uses |
| Robot mainboard GND | DFPlayer GND **and** ESP32-C3 GND | common ground is required |
| ESP32-C3 GPIO4 (TX) | 1 kOhm -> DFPlayer RX | resistor cuts noise/hum and limits current |
| ESP32-C3 GPIO5 (RX) | DFPlayer TX | DFPlayer logic is 3.3 V, safe for the C3 |
| ESP32-C3 GPIO3 | DFPlayer BUSY | low while playing |
| Speaker + / - | DFPlayer SPK_1 / SPK_2 | never connect a speaker pin to GND |
| 470 uF capacitor | across DFPlayer VCC / GND, at the module | stops pops and resets on loud notes |

Pins already in use (do not reuse): GPIO6/7 fang's robot UART. GPIO8/9 are
kept for I2C (planned VL53L0X); GPIO2/8/9 are strapping pins. Pins can be
changed with the `audio_tx`, `audio_rx`, `audio_busy` substitutions.

Power the DFPlayer from 5 V, not from the C3's 3.3 V pin: at full volume it
draws peaks of ~0.5 A. If the ESP resets on loud notes, lower the volume, check
the 470 uF capacitor, or give the player its own 5 V converter (e.g. MP1584 from
the battery, with a 1 A fuse).

## SD card
Format FAT32 (MBR), one partition. Copy the folders in this layout:

```
/01/001.mp3, 002.mp3 ...       whistled tunes (loop while cleaning)
/02/001.mp3, 002.mp3 ...       phrases, played when no tune is running
/ADVERT/0001.mp3, 0002.mp3 ... the SAME phrases, same order, 4 digits
```

- Names start with the number; plain numbers (`001.mp3`) are safest.
- `/ADVERT` is a DFPlayer feature: the tune pauses, the phrase plays, the tune
  continues where it was. It only works while something plays, so the same
  phrases also live in `/02`.
- Set `tune_count` and `phrase_count` in the device YAML to the number of
  files (tunes: 4 placeholders; phrases: 16, see [voice-phrases.md](voice-phrases.md)).
- Holiday/season/birthday themes add folders 10-29 and `/ADVERT/NNPP.mp3`,
  see [themes.md](themes.md).
- Robot conversations add `/ADVERT/0DDL.mp3` and `/MP3/0DDL.mp3`
  (0101-0999), see [conversations.md](conversations.md).
- MP3, 44.1 kHz, mono, 128 kbit/s is plenty.
- On a Mac, remove hidden `._*` files after copying, or the player counts them
  as tracks: `dot_clean -m /Volumes/<CARD>` (in Terminal).

## ESPHome
Add to the device YAML (replace `<USER>`), next to the packages from setup.md.
Note that fang's `ha.yaml` is replaced by this repo's `fang_ha.yaml`:

```yaml
substitutions:
  tune_count: "4"
  phrase_count: "16"

packages:
  fang_base:
    url: https://github.com/QuentinRillet/fang
    ref: fix/esphome-2026.9-set-timezone
    files:
      - config/boards/esp32c3.yaml
      - config/comp/webserver.yaml     # NOT config/comp/ha.yaml any more
    refresh: always
  neato_map:
    url: https://github.com/<USER>/neato-map
    ref: main
    files:
      - esphome/fang_gen2.yaml
      - esphome/fang_ha.yaml
      - esphome/neato_map.yaml
      - esphome/neato_audio.yaml
    refresh: always
```

Entities (YAML names, rename the display names in the HA entity registry):

| Entity | What it does |
|---|---|
| switch `whistle_<name>` | on = loop random tunes from /01, off = stop |
| switch `talk_<name>` | off = no phrases (tunes still play) |
| number `volume_<name>` | 0-30, remembered across reboots (default 20) |
| button `say_something_<name>` | random phrase now |
| button `shut_up_<name>` | stop everything |
| binary_sensor `mp3_busy_<name>` | on while the player plays (diagnostic) |

HA actions: `esphome.<name>_whistle_start`, `esphome.<name>_whistle_stop`,
`esphome.<name>_say_phrase` (`n`: phrase number, 0 = random),
`esphome.<name>_set_theme` (see [themes.md](themes.md)).

## Home Assistant automations
`homeassistant/audio_automations.yaml`:
1. **Whistle while cleaning**: vacuum state `cleaning` -> whistle start; dock
   power back (`binary_sensor.<name>_ext_power_present` on) or vacuum
   `docked/idle/paused/error` -> whistle stop.
2. **Grumpy phrases**: 30 s after cleaning starts, a random phrase every 2-6
   min until the robot stops cleaning.

## Test
1. SD card in, power on: nothing plays.
2. HA: turn on the Whistle switch -> a tune plays; Busy turns on.
3. Press Say Something while the tune plays -> tune pauses, phrase, tune resumes.
4. Turn Whistle off, press Say Something -> phrase from /02.
5. Start a clean -> whistling starts; send her home -> stops on the dock.
