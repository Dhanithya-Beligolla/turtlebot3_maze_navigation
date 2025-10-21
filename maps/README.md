# Maps Directory

This directory stores generated maps from SLAM.

## Generated Files

After running SLAM and saving the map, you'll find:
- `maze_map.yaml` - Map metadata
- `maze_map.pgm` - Occupancy grid image

## Usage

Maps are generated using:
```bash
ros2 run nav2_map_server map_saver_cli -f maps/maze_map
```

## Notes

- Maps are generated at runtime
- Do not commit generated map files to Git (included in .gitignore)
- Keep this directory for map storage
