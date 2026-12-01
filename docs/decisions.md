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
| 2026-12-01 | DFPlayer powered from a 5 V buck converter, not from the Wi-Fi header | The header only supplies 3.3 V; the DFPlayer amplifier wants 5 V |
| 2026-11-30 | DFPlayer on the side opposite the ESP, SD card reached through a 14 x 3 slot in the side wall | Card swaps without opening the robot, same idea as the ESP's USB-C slot; a slot is simpler than a microSD extension cable |
| 2026-11-30 | New 3D parts modelled in SolidCraft, STL + STEP + design file committed | STEP and the parametric design stay editable; STL prints directly |
| 2026-11-29 | Firmware research is read-only over the serial shell; no dumping, flashing or calibration commands | A bricked robot can't be replaced (Neato is gone); proprietary images can't go in a public repo |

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
