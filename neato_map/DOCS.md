# Neato Map

Builds a floor map from the LiDAR of a Neato Botvac (gen2) that runs the
fang / neato-brainslug ESPHome firmware.

## How it works
1. The ESP asks the robot for a LiDAR scan every 1.5 s while it cleans and
   sends the raw scan over UDP (port 7781) to this add-on.
2. The add-on matches each scan against the map built so far, works out where
   the robot is, and updates the map. Every run starts at the dock, so the dock
   is the map origin and maps from different runs line up.
3. Every few seconds it writes `/config/www/neato-map/<robot>_map.png`
   (walls dark, floor white, path blue, robot red, dock green).

## Options
| Option | Default | Meaning |
|---|---|---|
| `udp_port` | 7781 | Port the ESP sends scans to |
| `resolution_mm` | 50 | Size of one map cell |
| `map_size_m` | 40 | Width and height of the map area |
| `lidar_angle_offset_deg` | 0 | Rotate scans if the map comes out turned |
| `search_mm` / `search_deg` | 400 / 20 | How far the robot may move between scans |
| `new_run_gap_s` | 300 | Silence after which the next scan counts as a new run from the dock |
| `save_interval_s` | 1 | How often the PNG is written (the saved map state is written every 10 s) |
| `reset_maps` | false | Start with empty maps (turn it off again afterwards) |
| `wall_style` | balanced | `detailed`: every wall cell is drawn (stray dots removed). `balanced`: like detailed, but stretches of wall longer than 1.5 m are drawn as straight lines; furniture and small shapes stay as they are. `clean`: walls thinned and long stretches drawn as straight lines, less detail |
| `record_scans` | true | Save raw scans to `/share/neato-map/` for replay (`tests/replay.py`) |

## Showing the map
Add a **Local File** camera (Settings → Devices & services → Add integration →
Local File) with the path `/config/www/neato-map/<robot>_map.png`, then use a
Picture Entity card with that camera.

## Live view (updates every second)
A picture card on a Local File camera refreshes only every ~10 s. For a live
picture, the add-on also writes `/config/www/neato-map/viewer.html`, a tiny page
that reloads `<robot>_map.png` every second. Show it with an iframe card:

```yaml
type: iframe
url: /local/neato-map/viewer.html?robot=vacuum1
aspect_ratio: 120%
```
