# Project log

## 2026-11-28
- LiDAR test: `GetLDSScan` answers during normal cleaning (360°, ~5 Hz spin).
- LiDAR sector sensors on the ESP; fixed `!extend` error (dict-form uart).
- Firmware rollback traced to a 4 s blocking scan vs. the 5 s watchdog;
  watchdog raised, LiDAR off at boot.
- Root cause of the 4 s block found (per-line logging with `delay(10)` in
  fang); patched copy `esphome/fang_gen2.yaml`.
- Add-on v0.1.0: UDP receiver, scan-matching occupancy map, PNG output.
  Simulator test: < 1 cm mean pose error at 300–450 mm per scan.
- Repo switched to public; setup no longer needs a GitHub token.
- Open: test `GetMotors` while driving; test hidden `GetRobotPos Raw|Smooth`
  (documented for gen3) on gen2.
