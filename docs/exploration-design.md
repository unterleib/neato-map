# Autonomous exploration mode — design (v0, not built)

Status: **design for review**. Nothing here runs on a robot yet. No firmware
was changed for this document.

Goal: the robot drives itself with vacuum, brush and side brush **off**,
explores one unknown room in a systematic pattern (no random bouncing), and
leaves a finished map in the add-on. Strategy for mapping: **outline first,
then fill the gaps** (wall-follow once around the room, then drive only to the
viewpoints that still have unknown area). No lawnmower rows for mapping; rows
are an optional coverage mode (section 3.7). Later bonus on top: a "dinner is ready"
patrol that plays an SD-card track while it drives.

Built on what already works: `GetLDSScan` (360°, ~5 Hz spin), the add-on's
scan matcher and occupancy grid (50 mm cells), and the TestMode `SetMotor`
drive path from `esphome/neato_drive.yaml`.

---

## 1. How the logic is split

```
 Home Assistant host                         ESP32-C3 on the robot
 ┌───────────────────────────────┐  UDP     ┌───────────────────────────────┐
 │ add-on: planner + mapper      │ ───────► │ executor: runs ONE short move │
 │  - occupancy grid, pose       │  NMC1    │  (drive mm / turn deg / stop) │
 │  - state machine (section 3)  │          │                               │
 │  - picks the next move        │ ◄─────── │ guard: safety checks, every   │
 │                               │  NMP1    │  cycle, can always stop wheels│
 └───────────────────────────────┘ scans +  └──────────────┬────────────────┘
                                   status                  │ UART 115200
                                                   robot mainboard (stock fw)
```

- **Planner (add-on, Python)** — slow and smart. Builds the map, decides
  where to go, sends one short move at a time. May be late or crash; nothing
  unsafe may follow from that.
- **Executor + guard (ESP, ESPHome lambdas)** — fast and dumb. Executes the
  current move in small chunks and owns **all** safety. It never needs Wi-Fi
  to stop.
- **Stock firmware** — only motors, LiDAR, sensors. In TestMode it does
  **not** stop for cliffs or bumps by itself. That is why the guard exists.

Rule: the planner can only ask for motion; the guard can always refuse it.

---

## 2. Sensor inputs

| Input | Command / field | Poll | Used by | For |
|---|---|---|---|---|
| Cliff | `GetAnalogSensors` `DropSensorLeft/Right` (mm) | every guard cycle | guard | stop at drop-offs |
| Wheel drop | `GetDigitalSensors` `SNSR_*_WHEEL_EXTENDED` | every guard cycle | guard | lifted / wheel over edge |
| Bumpers | `GetDigitalSensors` `LFRONTBIT RFRONTBIT LSIDEBIT RSIDEBIT LLDSBIT RLDSBIT` | every guard cycle | guard, planner | contact |
| Tilt / pickup | `GetAnalogSensors` `AccelerometerX/Y/Z` (mG) | every guard cycle | guard | picked up, climbing |
| Magnetic strip | `GetAnalogSensors` `MagSensorLeft/Right` | every guard cycle | guard | hard no-go line |
| LiDAR | `GetLDSScan` | every `scan_interval` | guard (front cone), planner | stop distance, map, walls |
| Odometry | `GetMotors` `Left/RightWheel_PositionInMM` | every guard cycle while moving | executor, planner | move progress, pose prediction |
| Wheel load | `GetMotors` `*_Load%` | every guard cycle while moving | guard | stuck / wedged |
| Wall sensor | `GetAnalogSensors` `WallSensor` (mm) | every guard cycle | executor | right-side wall distance (optional) |
| Battery | fang entity | 10 s | planner | abort and return |

**Serial budget (to be measured, open question Q2).** At 115200 baud a full
LDS reply (~360 lines, ~5–6 kB) takes ~0.5 s on the wire. The short sensor
replies are ~0.3–0.6 kB each (~30–50 ms). So the guard cycle cannot include a
LiDAR scan. Plan: guard cycle = Digital + Analog (+ Motors while moving),
target ≤ 150 ms; LiDAR scan interleaved every `scan_interval`.

Consequence for speed: between two scans the robot is "LiDAR-blind" and only
bumpers protect it. Speed limit:

```
v_max ≤ (lidar_stop_mm − lidar_margin_mm) / scan_interval_s
e.g. (350 − 150) mm / 1.5 s ≈ 130 mm/s   →   default 100 mm/s
```

---

## 3. State machine (planner)

```
           start (HA button, robot off dock, preflight ok)
                │
   ┌────────────▼────────────┐
   │ PREFLIGHT               │ drive_mode on, sensors fresh, battery ≥ 50 %,
   └────────────┬────────────┘ cliff baseline sane, LiDAR spinning
                │
   ┌────────────▼────────────┐
   │ SURVEY                  │ slow 360° spin in place, 4–6 scans → first map
   └────────────┬────────────┘
   ┌────────────▼────────────┐
   │ ANCHOR                  │ pick the longest straight wall; drive toward it
   └────────────┬────────────┘ to wall_follow_mm; turn parallel (wall on the right)
   ┌────────────▼────────────┐
   │ OUTLINE                 │ wall-follow once around the room
   └────────────┬────────────┘ until loop closed (back at anchor point)
   ┌────────────▼────────────┐
   │ FILL_GAPS               │ drive to viewpoints that see unknown area,
   └────────────┬────────────┘ nearest first, until no gaps remain
                │   (optional COVERAGE: lawnmower rows, section 3.7)
   ┌────────────▼────────────┐
   │ RETURN                  │ drive back to the start pose, stop, save map
   └────────────┬────────────┘ (docking: later, untested)
                ▼
              DONE

 From ANY state:
   guard trip          → RECOVER (see 3.6) → resume the state it came from
   3 failed recoveries → SAFE_STOP (wheels off, TestMode off, notify HA)
   user STOP / HA off  → SAFE_STOP
   battery < 30 %, time > max_run, no progress 60 s → RETURN, else SAFE_STOP
```

### 3.1 SURVEY
Spin 360° at `turn_speed`, scan at each ~60°. Gives a first local map and
the room's main directions.

### 3.2 ANCHOR — find the room axis
1. Extract straight segments from the latest scans (split-and-merge or
   RANSAC on the LiDAR points, minimum length 800 mm).
2. Pick the longest one. Its direction becomes the **room axis** (heading 0°
   for all rows later). This makes rows parallel to real walls.
3. Drive perpendicular toward it until the LiDAR side/front distance is
   `wall_follow_mm`, then turn so the wall is on the **right** (the side the
   robot's own `WallSensor` faces).

### 3.3 OUTLINE — wall following
Loop of short moves (`seg_mm` each):
- Keep the right-hand wall at `wall_follow_mm`: small heading correction per
  segment from the LiDAR distance at 270°±15° and the wall's angle (two
  rays, e.g. 240° and 300°). Proportional control, correction capped at ±10°.
- **Inside corner** (front < `corner_front_mm`): turn left 90° (or until the
  new wall is parallel), continue.
- **Outside corner** (right distance jumps > `gap_jump_mm`): drive
  `robot_radius` further, turn right 90°, continue.
- **Doorway** (gap in the right wall wider than `door_min_mm`, beyond it
  long-range or unknown): mark a virtual wall across it, do **not** enter
  (one room per run), continue as if the wall were there.
- **Loop closed** when: travelled > 2 m and back within 300 mm and 20° of the
  anchor pose. The scan matcher then gets a strong correction ("loop
  closure"): the error between the predicted and the matched pose at the
  anchor is spread back over the outline (simple linear correction is enough
  for one room).
- Result: the room boundary polygon. Everything outside it is ignored by
  FILL_GAPS.

### 3.4 FILL_GAPS — viewpoints instead of rows
Why: the LiDAR sees ~4.5 m all around, so driving every row wastes time.
After the outline most of the room is already known; only areas hidden
behind furniture are missing.
- A **frontier cell** is a free cell next to an unknown cell, inside the
  outline, reachable in the inflated map (obstacles grown by
  `robot_radius + margin`).
- Group frontier cells into clusters; ignore clusters smaller than 300 mm.
- For each cluster pick a **viewpoint**: a reachable free cell 0.5–2 m away
  with a clear line of sight to the cluster. Score = expected unknown cells
  seen ÷ A* path length (simple "information gain per metre").
- Drive to the best viewpoint (usually the nearest), stop, take 2 scans,
  update the map, re-score. Short 300 mm moves along the A* path, LiDAR stop
  active.
- Cluster gone or viewpoint unreachable after 2 tries → blacklist it.
- Done when no cluster is left, or known area inside the outline ≥ 95 %.
- LiDAR is one height (~10 cm): low sofas, bed frames, chair legs may only be
  found by the bumper. They go into the hazard layer, so the next run knows
  them (Q9).

### 3.6 RECOVER (after a guard trip)
| Trip | Reaction |
|---|---|
| Cliff / wheel drop | stop (guard already did), back up 100 mm straight, mark a **hazard** strip 300 mm deep in the map (never enter again), turn away 90° from the side that tripped |
| Bumper | stop, back up 100 mm, mark obstacle at contact, turn 30–45° away from the bumper side or toward the more open LiDAR side |
| LiDAR stop | stop, no back-up needed, mark, let the planner choose |
| Stuck (load high, no wheel progress) | stop, back up 50 mm, try the other turn direction |
| Pickup / tilt | **SAFE_STOP**, no recovery, notify |
| Magnetic strip | stop, back up 100 mm, mark hazard line, turn away |
- Each recovery increments a counter; a successful 300 mm move resets it.
  3 in a row → turn 180° and try once more; then SAFE_STOP.

### 3.7 COVERAGE (optional mode, not used for mapping) — boustrophedon
For a later patrol that must pass everywhere (dinner bell, maybe a future
cleaning mode). Runs on a finished map.
- Rows run along the room axis, `row_spacing_mm` apart, starting
  `robot_radius + margin` from the anchor wall.
- Each row is a series of `seg_mm` moves. Straightness: hold heading against
  the room axis with the scan-matched pose; if a side wall is within 1 m, hold
  a constant LiDAR distance to it instead (more reliable than wheel counts).
- A row ends at: outline boundary, LiDAR front < `lidar_stop_mm`, bumper,
  cliff, or mapped obstacle ahead.
- Row change: turn 90° toward the next row, drive `row_spacing_mm`, turn 90°,
  drive back (alternate left/right turns).
- **Obstacle in a row:** mark it, end the row there, shift to the next row,
  continue. The part of the row behind the obstacle is visited at the end
  the same way as FILL_GAPS, but with "not visited" instead of "unknown".
- `row_spacing_mm` 330 (one robot width) for real coverage; wider for a
  patrol that only needs to pass through.

---

## 4. ESP guard and executor

### 4.1 Safety layer — top priority

The robot must never drive off an edge and never hit anything hard. This part
is specified, built and accepted **before** any planner code moves the robot,
and it lives entirely on the ESP so Wi-Fi, HA or the add-on can't break it.
Wall following is the riskiest phase: the robot runs along walls straight
into stair tops, landings and door steps, so the cliff check must work at
the speed and angle used there.

**Guard order (every cycle, first hit wins, the stop is sent first):**
1. **Cliff:** `DropSensorLeft` or `DropSensorRight` beyond `cliff_mm`
   (calibrated, Q1), or a sudden jump > `cliff_jump_mm` from the running
   floor average → stop, **then** back up straight 100 mm. Never turn first:
   turning in place swings the front corners further over the edge.
2. **Wheel drop:** any `SNSR_*_WHEEL_EXTENDED` → stop. Both wheels →
   latch (picked up).
3. **Pickup / tilt:** accelerometer outside the `tilt_limit_mg` window →
   stop, **latch** (manual reset in HA).
4. **Bumper:** any bumper bit → stop.
5. **Magnetic strip:** `MagSensorLeft/Right` over threshold → stop.
6. **LiDAR stop:** front cone (±30°, widened with speed) closer than
   `lidar_stop_mm` → stop forward motion (turning in place allowed).
7. **Stale data:** no fresh sensor reply for `sensor_stale_ms` → stop.
8. **Deadman:** no planner heartbeat/command for `deadman_ms` → stop.

"Stop" = `SetMotor LWheelDisable RWheelDisable`, before anything else; the trip
code goes into the next status packet. A latched trip blocks all moves until
cleared.

**Never hit hard:**
- Below `lidar_slow_mm` the speed is halved, so a bumper contact happens at
  ≤ 50 mm/s. LiDAR misses low and overhanging things, so slow contacts are
  expected; hard ones are not.
- Every bump/cliff spot goes into the hazard layer (inflated), so the planner
  doesn't hit the same place twice.

**Speed is bounded by the cliff check, not only by the LiDAR.** Distance
driven before a cliff stop = speed × (guard cycle + reaction). At 100 mm/s
and 150 + 100 ms that is 25 mm, well inside the space between the drop
sensors and the drive wheels (measure, Q5). The ESP clamps any commanded
speed to `speed_max_mm_s` (100) whatever the planner sends.

**Fail-safe defaults:** a sensor that can't be read counts as tripped; the
guard boots in "stopped"; TestMode is switched off when the drive mode ends,
the ESP reboots or the deadman latches twice.

**Second layers for stairs (no software alone):**
- Magnetic boundary strip across every stair top (the robot reads it, guard
  rule 5).
- Early stages run only in rooms **without stairs**, door closed.
- A room with stairs is only allowed after H1–H4 and R7 pass on that floor.

**Hand tests at a table edge first (robot held, wheels free to move):**
| ID | Test | Pass |
|---|---|---|
| H1 | Slide the robot slowly by hand over a table edge, front first, then each front corner, then sideways along the edge (wall-follow angle) | the cliff value jumps clearly every time; record values per sensor |
| H2 | Same on every floor type at home, incl. dark tiles and rugs (Q1) | no false cliff on any floor; margin between floor and edge recorded |
| H3 | Drive mode on, wheels lifted 1 cm (on blocks), push a "drive" command, hold one drop sensor over the edge | wheels stop within one guard cycle |
| H4 | Lift the robot while a move runs | stop + latch |
Only after H1–H4: floor tests R4–R9 (section 7.2).

### 4.2 Executor
- Accepts one move at a time: `DRIVE mm speed`, `TURN deg speed`, `STOP`.
  Max 500 mm / 180° per move, so a stale plan can't run far.
- Executes in chunks of `chunk_mm` (≈ speed × 0.5 s) with `SetMotor
  LWheelDist .. RWheelDist .. Speed ..`, refreshed each cycle like the
  joystick. If the ESP itself hangs, the robot stops after at most one chunk.
- Reports progress from the wheel encoders (`PositionInMM` deltas) and
  "done" when the target is reached within 10 mm / 2°.
- Turning: wheel travel per degree = π · `wheel_base_mm` / 360 (drive pad's
  63 mm ≈ 30° gives `wheel_base_mm` ≈ 240; calibrate, Q4).

### 4.3 Interface (new, both directions over UDP)
- **Planner → ESP, `NMC1`** (unicast to the ESP or broadcast, port
  `cmd_port`): robot name, sequence number, command (`HEARTBEAT`, `DRIVE`,
  `TURN`, `STOP`, `CLEAR_TRIP`), value, speed. Sent at ≥ 4 Hz (heartbeat when
  idle).
- **ESP → planner, `NMP1`** (existing): add a status block — guard state,
  trip code, last executed sequence number, move progress, raw cliff/bumper
  values. Bump to `NMP2` if the layout changes.
- Why UDP and not HA services: the add-on already speaks UDP to the ESP, and
  a round trip through HA adds latency and a second failure point. HA keeps
  the human controls (start, stop, mode, parameters) as entities.

---

## 5. Map layers (add-on)

| Layer | Meaning |
|---|---|
| occupancy (existing) | log-odds free / wall |
| outline | room polygon from OUTLINE, virtual walls at doorways |
| visited | cells the robot body passed over |
| hazard | cliffs, magnetic strips, bump-only obstacles (LiDAR can't see them), inflated; never planned through |
| inflated | occupancy + hazard grown by `robot_radius + margin`, for A* |

All saved with the map so a later run can skip SURVEY/OUTLINE and reuse it.

---

## 6. Parameters (start values, all metric)

| Name | Start | Notes |
|---|---|---|
| `speed_mm_s` | 100 | straight moves; first tests 50 |
| `turn_speed_mm_s` | 60 | wheel speed in turns |
| `scan_interval_s` | 1.5 | current value; faster = higher allowed speed |
| `seg_mm` | 300 | planner move length (≤ 500) |
| `chunk_mm` | 50 | executor refresh chunk |
| `lidar_stop_mm` | 350 | measured from LiDAR centre; covers front overhang + travel between scans |
| `lidar_slow_mm` | 600 | halve speed below this |
| `wall_follow_mm` | 250 | side distance, LiDAR centre to wall |
| `corner_front_mm` | 400 | inside-corner trigger |
| `gap_jump_mm` | 400 | outside-corner trigger |
| `door_min_mm` | 650 | narrower gaps are treated as wall |
| `row_spacing_mm` | 330 | COVERAGE mode only |
| `viewpoint_min_mm` / `viewpoint_max_mm` | 500 / 2000 | FILL_GAPS viewpoint distance to a gap |
| `frontier_min_mm` | 300 | smaller gaps are ignored |
| `done_known_pct` | 95 | stop when this much of the outline is known |
| `robot_radius_mm` | 170 | body ~335 mm wide |
| `margin_mm` | 50 | extra inflation |
| `wheel_base_mm` | 240 | calibrate |
| `cliff_mm` | TBD | from H1–H2 calibration |
| `cliff_jump_mm` | TBD | from H1–H2 |
| `speed_max_mm_s` | 100 | hard clamp on the ESP |
| `tilt_limit_mg` | TBD | from Q1 calibration |
| `deadman_ms` | 800 | Wi-Fi jitter; joystick uses 600 |
| `sensor_stale_ms` | 400 | |
| `max_run_min` | 15 | one room |
| `battery_min_pct` | 30 | then RETURN |

Each becomes an add-on option (planner) or an ESPHome substitution (guard).

---

## 7. Test plan

Every robot test: someone next to the robot, door closed, **no stairs in the
room**, a cushion as test obstacle, the STOP button open on the phone. Write
the result of each test into `docs/troubleshooting.md` / changelog.

### 7.1 Offline (no robot)
| ID | Test | Pass |
|---|---|---|
| O1 | Extend `tests/sim.py` into a virtual robot: walls, a table, a cliff zone, a doorway, scan + odometry noise, bumper/cliff simulation | runs |
| O2 | Planner against the sim, empty rectangular room | ≥ 95 % mapped after OUTLINE alone, 0 collisions |
| O3 | Sim room with furniture, L-shape, doorway | ≥ 90 % mapped, never leaves the room, never enters the cliff zone; report drive distance vs. a lawnmower run |
| O4 | Fault injection: dropped packets, 1 s Wi-Fi gap, planner crash | ESP-side stop each time |
| O5 | Replay recorded real scans (`tests/replay.py`) through ANCHOR's wall extraction | room axis within 3° of the real wall |

### 7.2 Robot — safety layer first (no planner yet)
| ID | Test | Pass |
|---|---|---|
| R1 | Confirm H1–H2 thresholds on the floor while driving at 50 and 100 mm/s; read accel while driving, bumping and lifting | no false trips → set `cliff_mm`, `cliff_jump_mm`, `tilt_limit_mg` |
| R2 | Measure guard cycle time with and without LiDAR scans | guard cycle ≤ 150 ms |
| R3 | `GetMotors` while driving: 2 m straight, 360° turn | encoder distance within 3 %, turn within 5° → calibrate `wheel_base_mm` |
| R4 | Drive at 50 mm/s into a cushion | stops on bumper, < 20 mm after contact |
| R5 | Drive toward a wall | stops at ≥ `lidar_stop_mm` − 50 |
| R6 | Lift the robot while moving | wheels stop, latched |
| R7 | Front wheel over a step edge (held by hand, low step) | stops before the drive wheel goes over |
| R8 | Stop the add-on / unplug the router mid-move | stops within `deadman_ms` + 1 chunk |
| R9 | Magnetic strip on the floor (if available) | stops before crossing |

H1–H4 (section 4.1) come before these. R1–R9 must all pass before any planner state drives the robot.

### 7.3 Robot — behaviours, one at a time
| ID | Test | Pass |
|---|---|---|
| B1 | SURVEY + ANCHOR only | ends parallel to the chosen wall, ±5° |
| B2 | OUTLINE, empty part of a room | closes the loop, end error < 300 mm before correction |
| B3 | OUTLINE, furnished room with a doorway | stays in the room, doorway marked |
| B4 | FILL_GAPS in a room with a sofa and a table | map ≥ 90 % of the room, no repeated bumps on the same spot |
| B5 | RETURN | stops within 300 mm of the start pose |
| B6 | Full run, both robots | same results on the second robot; faster than a stock cleaning run of the same room |
| B7 | (optional) COVERAGE rows on a saved map | rows parallel ±5°, spacing ±100 mm |

---

## 8. Stage order

| Stage | Content | Depends on |
|---|---|---|
| 0 | Prerequisites: manual pad + joystick tested on the robot, `GetMotors` odometry while driving confirmed, serial timing measured (R2, R3) | — |
| 1 | ESP guard + executor + `NMC1` interface, still driven by hand from HA (move buttons go through the guard) | 0, H1–H2 |
| 2 | Safety acceptance: hand tests H1–H4 at a table edge, then floor tests R1, R4–R9 | 1 |
| 3 | Virtual robot sim + planner skeleton (O1–O4) | can run in parallel to 1–2 |
| 4 | SURVEY + ANCHOR + OUTLINE on the robot (B1–B3) | 2, 3 |
| 5 | FILL_GAPS + RETURN (B4–B6) → mapping mode done | 4 |
| 6 | Optional COVERAGE rows (B7) | 5 |
| 7 | Bonus: dinner patrol = saved map + waypoints or wide rows through chosen rooms, SD track on loop, HA button | 5, DFPlayer |

Each stage is its own change with docs, changelog and tests, flashed only
after review.

---

## 9. Open questions

- **Q1** Cliff sensor and accelerometer values on the real floors (dark tiles,
  rugs). Do dark floors look like a cliff?
- **Q2** Real serial timing: how long Digital + Analog + Motors take, and
  whether they can interleave with a running `SetMotor`.
- **Q3** Does a new `SetMotor ..Dist..` replace a move in progress (the
  joystick assumes yes) and does `LWheelDisable` stop immediately?
- **Q4** Odometry accuracy over a long row; wheel base calibration.
- **Q5** Geometry: LiDAR centre vs. robot centre, and how far the drop
  sensors sit ahead of the drive wheels (sets the safe speed).
- **Q6** Can the robot find and enter the dock after an autonomous drive
  (e.g. by switching TestMode off and sending the stock "go home")? Untested.
- **Q7** Decided 2026-11-29: mapping = outline + fill gaps; rows only as
  an optional coverage mode.
- **Q8** Rooms that aren't rectangles and multi-room runs: later, split at
  doorways into sub-rooms and chain runs.
- **Q9** LiDAR is 2D at ~10 cm height: low obstacles (cables, shoe edges) and
  overhangs (sofa, open drawers) are only found by the bumper. Mark them in
  the hazard layer so the next run avoids them.

---

## 10. Things deliberately left out

- No changes to the robot's mainboard firmware; everything is serial
  commands the stock firmware already has.
- No software no-go zones for the stock cleaning run (see `decisions.md`);
  zones here only apply to our own exploration mode.
- No vacuum during exploration. Coverage mode with vacuum stays the stock
  cleaning run.
