
## Analog thumb-stick card (Home Assistant)

`dashboard/neato-joystick-card.js` is a self-contained Lovelace custom card: a
two-axis thumb stick. While held it writes `number.<throttle>` and
`number.<steer>` (−100..100) ~7×/s and, on release, 0/0. That pairs with the
ESP deadman so the robot moves only while the stick is active.

Install (storage-mode HA, no HACS needed):
1. Register the file as a dashboard resource (type `module`). It can be hosted
   from `/config/www/` as `/local/neato-joystick-card.js`, or registered inline
   via the HA resource API. Bump a `?v=` query string when you change it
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
