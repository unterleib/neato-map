# Changelog

## 0.1.0
- First version: receives LiDAR scans over UDP, builds an occupancy map per
  robot with scan matching (no odometry needed), writes `<robot>_map.png` to
  `/config/www/neato-map/`, keeps the map between runs (the dock is the origin).
