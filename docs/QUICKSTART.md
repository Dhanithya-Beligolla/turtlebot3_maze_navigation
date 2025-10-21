# Quick Start Guide - TurtleBot3 Maze Navigation

## Overview
This guide will help you quickly get the TurtleBot3 maze navigation system up and running.

## Prerequisites
- ROS 2 Jazzy installed
- TurtleBot3 packages installed
- Workspace built successfully

## Quick Launch Sequence

### Option 1: Full System (Automated)
```bash
# Launch everything at once
ros2 launch turtlebot3_maze_navigation full_system.launch.py
```

### Option 2: Step-by-Step Launch

#### Step 1: Launch Gazebo World
```bash
# Terminal 1: Start Gazebo with maze
cd ~/turtlebot3_ws
source install/setup.bash
ros2 launch turtlebot3_maze_navigation gazebo_world.launch.py
```

#### Step 2: Start SLAM (For Mapping)
```bash
# Terminal 2: Start SLAM mapping
source install/setup.bash
ros2 launch turtlebot3_maze_navigation slam_mapping.launch.py
```

#### Step 3: Teleoperate to Build Map
```bash
# Terminal 3: Control robot to explore maze
source install/setup.bash
ros2 run turtlebot3_teleop teleop_keyboard

# Controls:
# w - forward
# x - backward
# a - rotate left
# d - rotate right
# s - stop
```

#### Step 4: Save Map
```bash
# Terminal 4: Save the generated map
source install/setup.bash
ros2 run nav2_map_server map_saver_cli -f ~/turtlebot3_ws/src/turtlebot3_maze_navigation/maps/maze_map
```

#### Step 5: Launch Navigation
```bash
# Terminal 2 (close SLAM first with Ctrl+C)
source install/setup.bash
ros2 launch turtlebot3_maze_navigation navigation.launch.py
```

#### Step 6: Set Goals in RViz
In the RViz window:
1. Click "2D Goal Pose" button in toolbar
2. Click on desired destination in the map
3. Drag to set orientation
4. Release to send goal
5. Watch robot navigate autonomously!

## Testing Different Navigation Methods

### Test Nav2 with Dijkstra (Default)
Already configured in `nav2_params.yaml`:
```yaml
use_astar: false  # Uses Dijkstra
```

### Test Nav2 with A*
Edit `config/nav2_params.yaml`:
```yaml
use_astar: true  # Uses A*
```

Then restart navigation:
```bash
ros2 launch turtlebot3_maze_navigation navigation.launch.py
```

### Test Deep Q-Learning
```bash
# Terminal 5: Start DQN agent
source install/setup.bash
ros2 run turtlebot3_maze_navigation dqn_agent.py
```

## Performance Analysis

### Start Performance Analyzer
```bash
# Terminal 6: Monitor performance
source install/setup.bash
ros2 run turtlebot3_maze_navigation performance_analyzer.py
```

This will:
- Log travel times
- Calculate path efficiency
- Track distance traveled
- Save results to CSV

## Test Goals for VIVA Demo

### Recommended Test Goals
Execute these three goals during demonstration:

**Goal 1: Near Corner**
- Position: (1.5, 1.0)
- Click near bottom-left quadrant

**Goal 2: Center-Right**
- Position: (3.0, 2.5)
- Click in upper-right area

**Goal 3: Opposite Corner**
- Position: (0.5, 3.0)
- Click in top-left corner

## Common Commands

### Check Active Topics
```bash
ros2 topic list
```

### Monitor Robot Velocity
```bash
ros2 topic echo /cmd_vel
```

### View Robot Position
```bash
ros2 topic echo /odom
```

### Check Scan Data
```bash
ros2 topic echo /scan
```

### View TF Tree
```bash
ros2 run tf2_tools view_frames
```

## Troubleshooting Quick Fixes

### Robot Not Moving
```bash
# Check if cmd_vel is being published
ros2 topic hz /cmd_vel

# Check if navigation is active
ros2 node list | grep nav
```

### Map Not Loading
```bash
# Verify map files exist
ls ~/turtlebot3_ws/src/turtlebot3_maze_navigation/maps/

# Check map_server
ros2 run nav2_map_server map_server --ros-args -p yaml_filename:=maps/maze_map.yaml
```

### Gazebo Not Starting
```bash
# Kill existing processes
killall gzserver gzclient

# Try again
ros2 launch turtlebot3_maze_navigation gazebo_world.launch.py
```

### Navigation Seems Stuck
```bash
# Clear costmaps
ros2 service call /global_costmap/clear_entirely_global_costmap nav2_msgs/srv/ClearEntireCostmap
ros2 service call /local_costmap/clear_entirely_local_costmap nav2_msgs/srv/ClearEntireCostmap
```

## Recording Results

### Record Video
```bash
# Install if needed
sudo apt install kazam

# Or use ROS bag
ros2 bag record -a -o maze_navigation_demo
```

### Take Screenshots
- Use Kazam or GNOME Screenshot
- Capture: Gazebo view, RViz view, terminal outputs

### Export Performance Data
Performance logs are automatically saved to:
```
performance_log_YYYYMMDD_HHMMSS.csv
```

## Shutting Down

1. Stop all navigation (Ctrl+C in terminals)
2. Close Gazebo
3. Kill all ROS nodes:
```bash
killall -9 gzserver gzclient
```

## Next Steps

- Review performance data
- Complete final report
- Prepare for VIVA demonstration
- Upload to GitHub
- Submit on CourseWeb

## Tips for VIVA Demo

1. **Before Demo:**
   - Build map beforehand
   - Test all three goals
   - Have performance data ready
   - Take screenshots

2. **During Demo:**
   - Explain system architecture
   - Show map building (optional)
   - Demonstrate goal selection
   - Explain navigation methods
   - Present performance comparison

3. **Be Prepared to Discuss:**
   - SLAM algorithm choice
   - Path planning differences
   - Challenges faced
   - Possible improvements
   - Real-world applications

Good luck with your project! 🤖
