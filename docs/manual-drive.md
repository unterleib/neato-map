# Manual drive — step pad and analog joystick

Optional package `esphome/neato_drive.yaml`. Lets you drive a docked-firmware
robot around by hand (vacuum + brush off) while the map add-on records LiDAR,
e.g. to build a clean map. Include it in the device YAML **after**
`neato_map.yaml` (it reuses `uart_bus`, `lidar_enabled`, `lidar_force`).

## What it adds

- `switch.drive_mode_<robot>` — turns on TestMode + LDS rotation + wheel
  enable. Required before anything moves. Auto-off after `drive_idle_timeout`.
- Step buttons: `drive_forward/back/turn_left/turn_right/stop_<robot>` — each
  press moves one fixed step. Good for precise nudging.
- **Analog joystick** (hold-to-move): two numbers
  `number.drive_throttle_<robot>` (fwd +/back −) and
  `number.drive_steer_<robot>` (right +/left −), each −100..100, mixed every
  `joy_tick` into differential wheel moves:
  `left = throttle + steer·gain`, `right = throttle − steer·gain`.
  Partial throttle + partial steer = smooth arc; full steer alone = spin in
  place.

## Safety

- In drive mode the robot's cleaning logic is off; **bump and cliff sensors
  are not replaced** by anything here, unless the optional guard
  (`docs/safety-guard.md`) is installed. Stay next to her, keep away from stairs.
- **Deadman:** a move only happens if `drive_mode` is on AND the stick was
  updated within `joy_deadman_ms` (600 ms). Lift your finger → the card stops
  updating → she stops within one tick + the deadman window. A slider left
  off-centre also stops her once it stops sending new values.
- `joy_max_speed` caps speed (200 mm/s default). Raise carefully.

## Tuning (substitutions)

| Sub | Default | Effect |
|---|---|---|
| `joy_max_speed` | 200 | mm/s at full throttle |
| `joy_turn_gain` | 0.7 | steer strength (0..1) |
| `joy_lead_ms` | 400 | each move only reaches speed × this far ahead, so she stops by herself soon after commands stop |
| `joy_sensor_max_age_ms` | 300 | with the guard: no new move unless a cliff reading showing floor is this fresh |
| `joy_tick` | 150ms | update rate (~7 Hz) |
| `joy_deadman_ms` | 600 | stop if no fresh input |
| `joy_deadzone` | 0.08 | ignore centre wobble |

## Flashing

This is ESP firmware, not the robot. In the ESPHome add-on, open the device,
add the package include if missing, **Install → Wirelessly (OTA)**. The robot's
own firmware is untouched.

## Dashboard

### Simplest (works with core HA, no extra cards)

Two sliders that return the mixing to you:

```yaml
type: vertical-stack
cards:
  - type: entities
    title: Drive <Robot>
    entities:
      - entity: switch.drive_mode_<robot>
      - entity: number.drive_throttle_<robot>   # forward / back
      - entity: number.drive_steer_<robot>       # right / left
      - entity: button.drive_stop_<robot>
```

Turn on Drive Mode, then push the throttle/steer sliders. Return both to 0 (or
just stop touching) to halt — the deadman stops her within ~0.75 s.

### Real joystick pad (HACS "Joystick Card")

Install a joystick/virtual-stick card from HACS (one whose touch position maps
to two service calls). Point its X axis at `number.set_value` for
`number.drive_steer_<robot>` and its Y axis at `number.drive_throttle_<robot>`
(invert Y so up = forward). On release it recentres → deadman stops her. Exact
card config depends on which card you pick; ask and I'll write it for the one
you install.

> Note: a classic 4-way D-pad card can't do the forward-and-slightly-right
> blend — that needs a real 2-axis stick (or the two sliders above), because
> the blend is two values at once, not one direction.

## Analog thumb-stick card (Home Assistant)

`dashboard/neato-joystick-card.js` is a self-contained Lovelace custom card: a
two-axis thumb stick. While held it writes `number.<throttle>` and
`number.<steer>` (−100..100) ~7×/s and, on release, 0/0. That pairs with the
ESP deadman so the robot moves only while the stick is active.

Install (storage-mode HA, no HACS needed):
1. Register the file as a dashboard resource (type `module`). Host it from
   `/config/www/` as `/local/neato-joystick-card.js`, or register it inline via
   the HA resource API. Bump a `?v=` query string when you change it
   (`/local/` is cached 31 days).
2. Add a card to a dashboard:
   ```yaml
   type: custom:neato-joystick-card
   title: <Robot> joystick
   throttle_entity: number.<robot>_drive_throttle
   steer_entity: number.<robot>_drive_steer
   ```
3. Pair it with the `drive_mode` switch and the `drive_stop` button on the same
   view. Turn on drive mode, then hold-drag the stick.

The reference "Neato Drive" dashboard has one stick per robot, a drive-mode
toggle, a STOP button, and a short how-to. Exact entity IDs depend on each
robot's device/area in HA; read them with the HA search before wiring the card.
