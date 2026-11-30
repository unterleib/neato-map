# neato-map

> **Work in progress.** This is a small side project that has only just
> started. Don't expect much: things are rough, may break or change without
> notice, and there is no support or roadmap promise. Use it at your own risk,
> and feel free to look around or borrow ideas.

![neato-map overview: the robot's LiDAR scans go from an ESP32-C3 over Wi-Fi to a Home Assistant add-on that draws the floor map; a joystick drives the robot](docs/images/neato-map-overview.svg)

Home Assistant add-on plus ESPHome package that turns the built-in LiDAR of a
Neato Botvac Connected (gen2) running the fang / neato-brainslug ESPHome
firmware into a floor map.

- `neato_map/` – the add-on (Python, numpy, Pillow). See `neato_map/DOCS.md`.
- `esphome/neato_map.yaml` – ESPHome package: LiDAR sector sensors and raw
  scans over UDP to the add-on.
- `esphome/neato_drive.yaml` – optional ESPHome package: a manual drive pad
  (drive mode switch plus short-step buttons) for mapping without vacuuming.
- `esphome/fang_gen2.yaml` – copy of fang's `config/comp/gen2.yaml`: no per-line
  logging of LiDAR scans (that froze the ESP ~4 s per scan), and `uart:` as a
  list with ids so a second UART can be added. `esphome/fang_ha.yaml` – fang's
  `ha.yaml` with the same uart ids.
- `esphome/neato_audio.yaml` – optional: DFPlayer Mini MP3 player (whistled
  tunes while cleaning, random phrases). See `docs/audio.md`; HA automations
  in `homeassistant/audio_automations.yaml`. Bench test without a robot:
  `esphome/bench/audio_bench.yaml`, `docs/audio-bench.md`. Voices and
  phrase lists: `docs/voice-phrases.md`, leveling tool `tools/level_phrases.py`.
- `docs/` – setup from scratch, how it works, decisions, troubleshooting, log.
  Planned autonomous exploration mode: `docs/exploration-design.md`.
  Live safety sensors (optional): `docs/live-sensors.md`.
  Safety guard for drive mode (optional): `docs/safety-guard.md`.
- `tests/` – simulator (`python3 tests/sim.py 300`) and an end-to-end UDP test.

Nothing in this repository is specific to one home: robot names, addresses
and passwords live in the device YAML and the add-on options.

License: MIT (see `LICENSE`).
