# Autonomous exploration mode — design (v0, not built)

Status: **design for review**. Nothing here runs on a robot yet; no firmware
was changed for this document.

**Goal:** do from the outside what the stock Neato software does when it
explores a room (drive, react to cliffs and bumps, back up and turn, follow
walls), but with vacuum and brushes **off**, so one unknown room gets mapped
quickly. Keep it lean: no more machinery than the stock robot has.

**Mapping strategy:** outline first, then fill the gaps. Follow the walls once
around the room, then drive only to spots that can still see unknown area.
Lawnmower rows are only an optional coverage mode for later.

Built on what already works: `GetLDSScan` (360°, ~5 Hz spin), the add-on's
scan matcher and occupancy grid (50 mm cells), and TestMode `SetMotor` driving
from `esphome/neato_drive.yaml`.

---

## 1. Who does what

```
 HA host: add-on (planner + map)          ESP32-C3 on the robot
   decides the next short move  ──UDP──►   runs the move in small chunks
   builds the map               ◄──UDP──   reacts to cliff / bump / LiDAR
                                           stops on its own if Wi-Fi drops
                                                  │ UART
                                           robot mainboard (stock firmware)
```

- **Add-on (Python):** map, where to go next, one short move at a time
  (≤ 300 mm or one turn).
- **ESP:** executes the move and does the reflexes (section 4). It never
  needs Wi-Fi to stop.
- **Stock firmware:** motors, LiDAR, sensors. In TestMode it does **not**
  stop for cliffs or bumps by itself, which is why the ESP must.

---

## 2. Sensors used

| What | From | Used for |
|---|---|---|
| Cliff | `GetAnalogSensors` `DropSensorLeft/Right` | stop at stairs and edges |
| Wheel drop | `GetDigitalSensors` `SNSR_*_WHEEL_EXTENDED` | wheel over an edge, picked up |
| Bumpers | `GetDigitalSensors` `*FRONTBIT`, `*SIDEBIT` | contact |
| LiDAR | `GetLDSScan` | stop distance, walls, map |
| Wheel encoders | `GetMotors` `*_PositionInMM` | move progress, pose guess |
| Battery | fang entity | end the run |

Cliff, wheel drop and bumpers are polled every cycle (target ≤ 150 ms).
A LiDAR scan takes ~0.5 s on the serial line, so it runs every ~1.5 s in
between. That is why the speed stays low (section 4).

---

## 3. Behaviour (add-on state machine)

```
START ─► ANCHOR ─► OUTLINE ─► FILL_GAPS ─► RETURN ─► DONE
            any state: reflex fired ─► RECOVER ─► back to that state
            3 failed recoveries, STOP button, battery < 30 %,
            or 15 min ─► STOP (wheels off, TestMode off, notify HA)
```

1. **ANCHOR:** spin once in place and scan. Pick the longest straight wall.
   Drive to it and turn so it is on the right. Its direction is the room axis.
2. **OUTLINE:** wall-follow with the wall on the right at ~250 mm (LiDAR side
   distance, small heading corrections).
   - Wall ahead (< 400 mm): turn left, carry on.
   - Wall falls away (outside corner): go a little further, turn right.
   - Gap wider than ~650 mm (doorway): treat it as wall, stay in the room.
   - Done when back at the anchor point. The small position error there is
     spread back over the loop (corrects odometry drift).
3. **FILL_GAPS:** find the remaining unknown areas inside the outline that
   border known free floor. Drive to the nearest spot that can see one, stop,
   scan twice, repeat. Skip a gap after 2 failed tries. Done when no gaps
   remain (or ≥ 95 % of the room is known).
4. **RETURN:** drive back to the start point and stop. Docking is later
   (untested).

**RECOVER** (same idea as the stock robot):
- **Cliff:** back up straight ~100 mm **first**, then turn away ~90°. Mark the
  edge in the map as no-go. (Turning before backing up swings the front
  corners further over the edge.)
- **Bump:** back up ~100 mm, turn 30–45° away from the bumped side, mark it.
- **LiDAR too close:** stop, let the planner pick another way.
- **Picked up / both wheels down:** stop and wait for the STOP/clear button.

**Optional later: COVERAGE rows.** Lawnmower rows ~330 mm apart on a finished
map, for a patrol that must pass everywhere (dinner bell). Not used for
mapping.

---

## 4. Reflexes on the ESP (the important part)

Checked every cycle, in this order; the stop goes out before anything else:

1. **Cliff** (drop sensor over threshold) → stop.
2. **Wheel drop** → stop.
3. **Bumper** → stop.
4. **LiDAR** obstacle in front closer than ~350 mm → stop going forward
   (turning in place still allowed).
5. **Deadman:** no command or no fresh sensor data for ~800 ms → stop.

Plus:
- **Low speed:** max 100 mm/s, halved near obstacles, so a bump is gentle.
  The ESP clamps the speed whatever the add-on sends.
- **Short moves only** (≤ 300 mm per command, sent in ~50 mm chunks), so a
  stale command can't run far.
- If a sensor can't be read, that counts as a trip.

Optional, not required: magnetic boundary strip at stair tops as a second
layer (the robot can read it, `MagSensorLeft/Right`); accelerometer pickup
check.

"Stop" = `SetMotor LWheelDisable RWheelDisable`.

Interface: the add-on sends `NMC1` UDP packets (sequence, `DRIVE mm` /
`TURN deg` / `STOP` / heartbeat) at ≥ 4 Hz; the ESP reports trip code and
move progress in its existing scan packet (`NMP1`, bumped to `NMP2` if the
layout changes).

---

## 5. Start values

| Name | Value |
|---|---|
| speed | 100 mm/s (first tests 50) |
| turn wheel speed | 60 mm/s |
| move length | ≤ 300 mm |
| LiDAR stop | 350 mm |
| wall distance | 250 mm |
| doorway width | 650 mm |
| robot radius | 170 mm |
| wheel base | ~240 mm (calibrate) |
| deadman | 800 ms |
| cliff threshold | drop sensor ≥ 40 mm (H1 passed: floor/carpet/dark floor 0, edge 140, lifted ~182) |
| max run | 15 min |

---

## 6. Tests

Every robot test: someone next to it, door closed, no stairs in the room
until H1–H3 and F4 pass, STOP button open on the phone.

**Hand tests at a table edge first:**
| ID | Test | Pass |
|---|---|---|
| H1 | Drive mode OFF (no cliff stop yet!). Move the robot slowly by hand over a table edge (front, each corner, sideways as in wall following) and over every floor type, incl. dark tiles and rugs | edge reading clearly different from every floor → set cliff threshold |
| H2 | Robot on blocks (wheels free), drive command running, hold a drop sensor over the edge | wheels stop within one cycle |
| H3 | Press a bumper while a move runs on blocks | wheels stop |

**Floor tests:**
| ID | Test | Pass |
|---|---|---|
| F1 | Drive 2 m straight and turn 360° | encoders within 3 %, turn within 5° |
| F2 | Drive slowly into a cushion | stops on contact, backs up |
| F3 | Drive toward a wall | stops at ~350 mm |
| F4 | Low step or door threshold drop edge, front wheel first | stops before the drive wheel goes over |
| F5 | Stop the add-on mid-move | stops within ~1 s |

**Behaviour tests (one at a time):** B1 ANCHOR ends parallel to a wall;
B2 OUTLINE closes the loop in an empty room; B3 OUTLINE in a furnished room
stays inside; B4 FILL_GAPS maps ≥ 90 % of the room; B5 RETURN stops within
300 mm of the start; B6 same on the second robot.

Offline first: a virtual robot in `tests/sim.py` (walls, furniture, a cliff
zone, a doorway) runs the same planner before anything moves for real.

---

## 7. Stages

| Stage | Content |
|---|---|
| 0 | Manual pad + joystick tested; `GetMotors` encoders confirmed while driving; serial timing measured |
| 1 | ESP reflexes + `NMC1` moves, still triggered by hand from HA; pass H1–H3, F1–F5 |
| 2 | Planner in the simulator |
| 3 | ANCHOR + OUTLINE on the robot (B1–B3) |
| 4 | FILL_GAPS + RETURN (B4–B6) → mapping mode done |
| 5 | Bonus: dinner patrol on a saved map (optional rows), SD track, HA button |

Each stage is its own change with docs and changelog, flashed only after
review.

---

## 8. Open questions

- Q1 Drop sensor values on dark floors and rugs (false cliffs?).
- Q2 Serial timing of Digital + Analog + Motors while `SetMotor` runs.
- Q3 Does a new `SetMotor` replace one in progress, and does `LWheelDisable`
  stop at once?
- Q4 Encoder accuracy over several metres.
- Q5 How far the drop sensors sit ahead of the drive wheels.
- Q6 Can the robot dock after our drive (TestMode off + stock "go home")?
- Q7 LiDAR is one height (~10 cm): low sofas, bed frames and cables are only
  found by the bumper. They get marked so the next run avoids them.
- Q8 Non-rectangular and multi-room runs: later, split at doorways.

Left out on purpose: any change to the robot's mainboard firmware, vacuum
during exploration, software no-go zones for the stock cleaning run.
