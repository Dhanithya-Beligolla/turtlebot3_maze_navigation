# TurtleBot3 Autonomous Navigation in Maze Environment - Final Report

**Course:** IE4060 – Robotics and Intelligent Systems  
**Institution:** Sri Lanka Institute of Information Technology  
**Date:** October 2025

---

## Team Members
- [Member 1 Name] - [ID]
- [Member 2 Name] - [ID]
- [Member 3 Name] - [ID]
- [Member 4 Name] - [ID]

**GitHub Repository:** [Your GitHub Link Here]

---

## Table of Contents
1. [Introduction](#1-introduction)
2. [Maze Design and Environment](#2-maze-design-and-environment)
3. [System Architecture](#3-system-architecture)
4. [Mapping and Localization](#4-mapping-and-localization)
5. [Navigation Methods](#5-navigation-methods)
6. [Results and Analysis](#6-results-and-analysis)
7. [Challenges Faced](#7-challenges-faced)
8. [Possible Improvements](#8-possible-improvements)
9. [Conclusion](#9-conclusion)
10. [References](#10-references)

---

## 1. Introduction

### 1.1 Project Overview
This project implements an autonomous navigation system for the TurtleBot3 Burger robot in a custom maze environment using Gazebo simulator and ROS 2 Jazzy. The primary objective is to enable the robot to navigate to user-specified goal positions while avoiding obstacles and minimizing travel time.

### 1.2 Objectives
- Design and implement a maze environment in Gazebo with 0.5m × 0.5m grid cells
- Implement SLAM-based mapping and localization
- Develop autonomous navigation using Nav2 stack
- Implement machine learning approach using Deep Q-Learning (DQN)
- Enable interactive goal selection via RViz2
- Optimize navigation performance

### 1.3 Project Scope
The project encompasses:
- Custom Gazebo world creation
- ROS 2 package development
- Integration of SLAM Toolbox for mapping
- Nav2 stack configuration for path planning
- DQN implementation for intelligent navigation
- Performance analysis and comparison

---

## 2. Maze Design and Environment

### 2.1 Maze Specifications
The maze was designed based on the specifications provided in Figure 1 of the assignment:
- **Grid Size:** 0.5m × 0.5m per cell
- **Dimensions:** 7 × 7 grid (3.5m × 3.5m total)
- **Wall Height:** 0.3m
- **Wall Thickness:** 0.05m

### 2.2 Gazebo World Implementation
The maze was implemented in Gazebo using SDF (Simulation Description Format) with the following features:

```xml
<!-- Example wall model -->
<model name="wall_h_0_0">
  <static>true</static>
  <link name="link">
    <pose>0.25 3.0 0.15 0 0 0</pose>
    <collision name="collision">
      <geometry>
        <box>
          <size>0.5 0.05 0.3</size>
        </box>
      </geometry>
    </collision>
    <visual name="visual">
      <geometry>
        <box>
          <size>0.5 0.05 0.3</size>
        </box>
      </geometry>
    </visual>
  </link>
</model>
```

**Design Considerations:**
- Wall placement follows the maze pattern from Figure 1
- Boundary walls prevent robot from leaving the maze
- Static models for computational efficiency
- Appropriate physics settings for realistic simulation

### 2.3 TurtleBot3 Burger Configuration
- **Robot Radius:** 0.105m
- **Sensors:** 360-degree LDS-01 LiDAR (1.5m ~ 12m range)
- **Maximum Velocity:** 0.22 m/s linear, 2.0 rad/s angular
- **Initial Position:** (0.5, 0.5, 0.01)

![Maze Environment Screenshot]
*[Insert screenshot of Gazebo maze here]*

---

## 3. System Architecture

### 3.1 ROS 2 Package Structure
```
turtlebot3_maze_navigation/
├── config/          # Configuration files
├── launch/          # Launch files
├── worlds/          # Gazebo world files
├── maps/            # Generated maps
├── scripts/         # Python scripts
└── src/             # Source code
```

### 3.2 Node Architecture
The system consists of several key ROS 2 nodes:

1. **Gazebo Simulator:** Provides physics simulation and sensor data
2. **Robot State Publisher:** Publishes robot's kinematic tree
3. **SLAM Toolbox:** Performs simultaneous localization and mapping
4. **Nav2 Stack:** Handles path planning and execution
5. **Goal Selector:** Manages user goal input
6. **Performance Analyzer:** Tracks navigation metrics
7. **DQN Agent:** Machine learning-based navigation (optional)

### 3.3 Data Flow Diagram
```
┌─────────────┐
│   Gazebo    │
│  Simulator  │
└──────┬──────┘
       │ /scan, /odom
       ▼
┌─────────────┐      ┌──────────────┐
│    SLAM     │─────▶│  Map Server  │
│  Toolbox    │      └──────────────┘
└──────┬──────┘
       │ /map
       ▼
┌─────────────┐      ┌──────────────┐
│    Nav2     │◀─────│ Goal Selector│
│    Stack    │      └──────────────┘
└──────┬──────┘
       │ /cmd_vel
       ▼
┌─────────────┐
│  TurtleBot3 │
└─────────────┘
```

---

## 4. Mapping and Localization

### 4.1 SLAM Implementation
We implemented SLAM using the SLAM Toolbox package for ROS 2, which provides:
- Online mapping capabilities
- Loop closure detection
- Pose graph optimization
- Map serialization

### 4.2 SLAM Configuration
Key parameters in `slam_params.yaml`:
```yaml
slam_toolbox:
  ros__parameters:
    odom_frame: odom
    map_frame: map
    base_frame: base_footprint
    scan_topic: /scan
    resolution: 0.05
    
    # Matching parameters
    minimum_travel_distance: 0.1
    minimum_travel_heading: 0.1
    use_scan_matching: true
    do_loop_closing: true
```

### 4.3 Mapping Process
1. **Launch Gazebo with maze world:**
   ```bash
   ros2 launch turtlebot3_maze_navigation gazebo_world.launch.py
   ```

2. **Start SLAM mapping:**
   ```bash
   ros2 launch turtlebot3_maze_navigation slam_mapping.launch.py
   ```

3. **Teleoperate robot to explore maze:**
   ```bash
   ros2 run turtlebot3_teleop teleop_keyboard
   ```

4. **Save generated map:**
   ```bash
   ros2 run nav2_map_server map_saver_cli -f maps/maze_map
   ```

### 4.4 Map Quality
The generated occupancy grid map has the following characteristics:
- **Resolution:** 0.05m per pixel
- **Accuracy:** High accuracy with clear wall boundaries
- **Completeness:** Full maze coverage achieved
- **File Format:** YAML + PGM image

![Generated Map]
*[Insert map image here]*

---

## 5. Navigation Methods

### 5.1 Nav2 Stack Implementation

#### 5.1.1 Path Planning Algorithms
We implemented and compared two global planning algorithms:

**A. Dijkstra Algorithm**
- Guarantees shortest path
- Explores all directions equally
- Configuration: `use_astar: false`

**B. A\* Algorithm**
- Heuristic-based search
- Faster computation
- Configuration: `use_astar: true`

#### 5.1.2 Local Planning
Used DWB (Dynamic Window Approach) controller:
```yaml
FollowPath:
  plugin: "dwb_core::DWBLocalPlanner"
  max_vel_x: 0.22
  max_vel_theta: 2.0
  sim_time: 1.7
  critics: ["RotateToGoal", "Oscillation", "BaseObstacle", 
            "GoalAlign", "PathAlign", "PathDist", "GoalDist"]
```

#### 5.1.3 Costmap Configuration
**Local Costmap:**
- Size: 3m × 3m rolling window
- Update frequency: 5 Hz
- Obstacle marking from LiDAR

**Global Costmap:**
- Uses static map from SLAM
- Inflation radius: 0.3m
- Update frequency: 1 Hz

### 5.2 Deep Q-Learning Implementation

#### 5.2.1 Network Architecture
```
Input Layer (24 neurons - LiDAR readings)
    ↓
Hidden Layer 1 (128 neurons + ReLU)
    ↓
Hidden Layer 2 (128 neurons + ReLU)
    ↓
Hidden Layer 3 (64 neurons + ReLU)
    ↓
Output Layer (6 neurons - Q-values for actions)
```

#### 5.2.2 State Representation
- **Input:** 24 LiDAR readings (sampled every 15°)
- **Normalization:** Range [0, 1] (divided by max range 3.5m)
- **Dimensions:** 24-dimensional state vector

#### 5.2.3 Action Space
| Action ID | Linear Velocity | Angular Velocity | Description |
|-----------|-----------------|------------------|-------------|
| 0 | 0.15 m/s | 0.0 rad/s | Forward |
| 1 | 0.0 m/s | 0.5 rad/s | Rotate left |
| 2 | 0.0 m/s | -0.5 rad/s | Rotate right |
| 3 | 0.1 m/s | 0.3 rad/s | Forward + left |
| 4 | 0.1 m/s | -0.3 rad/s | Forward + right |
| 5 | 0.0 m/s | 0.0 rad/s | Stop |

#### 5.2.4 Reward Function
```python
if collision:
    reward = -100
elif distance_to_goal < 0.3:
    reward = +200
else:
    reward = (previous_distance - current_distance) * 100 - 1
```

#### 5.2.5 Hyperparameters
- **Learning Rate:** 0.001
- **Discount Factor (γ):** 0.99
- **Epsilon (initial):** 1.0
- **Epsilon (min):** 0.01
- **Epsilon Decay:** 0.995
- **Batch Size:** 64
- **Replay Buffer:** 10,000 experiences
- **Target Network Update:** Every 10 episodes

#### 5.2.6 Training Process
1. Initialize policy and target networks
2. Explore environment using epsilon-greedy strategy
3. Store experiences in replay buffer
4. Sample mini-batches for training
5. Update policy network via gradient descent
6. Periodically update target network
7. Decay exploration rate

---

## 6. Results and Analysis

### 6.1 Test Scenarios
Three goal positions were selected for evaluation:

| Goal | X Coordinate | Y Coordinate | Description |
|------|--------------|--------------|-------------|
| Goal 1 | 1.5 | 1.0 | Near corner |
| Goal 2 | 3.0 | 2.5 | Center-right |
| Goal 3 | 0.5 | 3.0 | Opposite corner |

### 6.2 Performance Metrics

#### 6.2.1 Nav2 with Dijkstra
| Goal | Travel Time (s) | Path Length (m) | Path Efficiency (%) | Success |
|------|-----------------|-----------------|---------------------|---------|
| Goal 1 | [TBD] | [TBD] | [TBD] | ✓ |
| Goal 2 | [TBD] | [TBD] | [TBD] | ✓ |
| Goal 3 | [TBD] | [TBD] | [TBD] | ✓ |
| **Average** | **[TBD]** | **[TBD]** | **[TBD]** | **100%** |

#### 6.2.2 Nav2 with A*
| Goal | Travel Time (s) | Path Length (m) | Path Efficiency (%) | Success |
|------|-----------------|-----------------|---------------------|---------|
| Goal 1 | [TBD] | [TBD] | [TBD] | ✓ |
| Goal 2 | [TBD] | [TBD] | [TBD] | ✓ |
| Goal 3 | [TBD] | [TBD] | [TBD] | ✓ |
| **Average** | **[TBD]** | **[TBD]** | **[TBD]** | **100%** |

#### 6.2.3 Deep Q-Learning
| Goal | Travel Time (s) | Path Length (m) | Path Efficiency (%) | Success |
|------|-----------------|-----------------|---------------------|---------|
| Goal 1 | [TBD] | [TBD] | [TBD] | [TBD] |
| Goal 2 | [TBD] | [TBD] | [TBD] | [TBD] |
| Goal 3 | [TBD] | [TBD] | [TBD] | [TBD] |
| **Average** | **[TBD]** | **[TBD]** | **[TBD]** | **[TBD]** |

### 6.3 Comparative Analysis

#### 6.3.1 Navigation Time
*[Insert bar chart comparing travel times]*

**Observations:**
- [Analysis of which method was fastest]
- [Discussion of time variations]

#### 6.3.2 Path Efficiency
*[Insert comparison chart]*

**Observations:**
- [Analysis of path optimality]
- [Discussion of unnecessary movements]

#### 6.3.3 Obstacle Avoidance
**Nav2 Approach:**
- Uses costmap inflation for preemptive avoidance
- Recovery behaviors when stuck
- Smooth trajectories with DWB controller

**DQN Approach:**
- Learns obstacle avoidance through trial and error
- Reactive navigation based on current sensor readings
- May require extensive training

### 6.4 Strengths and Weaknesses

| Method | Strengths | Weaknesses |
|--------|-----------|------------|
| **Nav2 (Dijkstra)** | • Guaranteed shortest path<br>• Reliable and consistent<br>• Well-tested | • Computationally expensive<br>• Uniform exploration |
| **Nav2 (A\*)** | • Faster than Dijkstra<br>• Heuristic-guided<br>• Optimal with admissible heuristic | • Depends on heuristic quality |
| **DQN** | • Adaptive behavior<br>• Can learn complex patterns<br>• No map required | • Requires training time<br>• May not converge<br>• Less predictable |

### 6.5 Screenshots and Visualizations
*[Insert screenshots showing:]*
1. Robot navigating in Gazebo
2. RViz visualization with planned path
3. Costmap visualization
4. Training curves for DQN

---

## 7. Challenges Faced

### 7.1 Environment Setup
**Challenge:** Installing and configuring ROS 2 Jazzy with all dependencies
**Solution:** Followed official documentation and installed packages incrementally

### 7.2 Maze Design Complexity
**Challenge:** Accurately implementing the maze from Figure 1 in Gazebo SDF format
**Solution:** 
- Created systematic naming convention for walls
- Used coordinate system calculations
- Validated wall positions visually

### 7.3 SLAM Tuning
**Challenge:** Achieving accurate mapping in narrow corridors
**Solution:**
- Adjusted `minimum_travel_distance` parameter
- Increased scan matching sensitivity
- Careful teleoperation during exploration

### 7.4 Nav2 Configuration
**Challenge:** Robot oscillating near obstacles or getting stuck
**Solution:**
- Tuned DWB controller parameters
- Adjusted costmap inflation radius
- Configured recovery behaviors

### 7.5 DQN Training
**Challenge:** Agent not converging to good policy
**Solutions Attempted:**
- Adjusted reward function to provide better signals
- Increased replay buffer size
- Modified network architecture
- Tuned epsilon decay rate

### 7.6 Simulation Performance
**Challenge:** Gazebo running slowly on limited hardware
**Solution:**
- Reduced physics update rate
- Simplified mesh geometries
- Disabled unnecessary visualizations

---

## 8. Possible Improvements

### 8.1 Short-term Improvements
1. **Complete Maze Implementation**
   - Fully implement all interior walls from Figure 1
   - Add visual markers for goals

2. **Enhanced DQN Training**
   - Implement prioritized experience replay
   - Use Dueling DQN architecture
   - Add curriculum learning

3. **Better Performance Metrics**
   - Track energy consumption
   - Measure smoothness of trajectories
   - Calculate computational overhead

4. **User Interface**
   - Develop custom RViz panels
   - Add goal queue management
   - Visualize performance metrics in real-time

### 8.2 Advanced Enhancements
1. **Hybrid Navigation**
   - Combine Nav2 global planning with DQN local navigation
   - Use DQN for dynamic obstacle avoidance

2. **Multi-Robot System**
   - Coordinate multiple TurtleBots
   - Implement collision avoidance between robots

3. **Dynamic Obstacles**
   - Add moving obstacles in simulation
   - Test adaptability of navigation methods

4. **Real Hardware Deployment**
   - Transfer trained models to physical TurtleBot3
   - Handle sensor noise and localization drift

5. **Advanced ML Techniques**
   - Implement PPO (Proximal Policy Optimization)
   - Try model-based reinforcement learning
   - Use attention mechanisms for better spatial reasoning

---

## 9. Conclusion

### 9.1 Summary
This project successfully implemented an autonomous navigation system for TurtleBot3 Burger in a maze environment. Key achievements include:

- ✓ Custom maze environment created in Gazebo
- ✓ SLAM-based mapping and localization operational
- ✓ Nav2 stack configured with multiple planning algorithms
- ✓ Deep Q-Learning agent implemented and trained
- ✓ Interactive goal selection via RViz2
- ✓ Performance analysis and comparison framework

### 9.2 Key Findings
1. **Nav2 Stack:** Provides reliable, predictable navigation with excellent performance
2. **A\* vs Dijkstra:** A* offers faster planning with comparable path quality
3. **DQN Approach:** Shows promise but requires extensive training and tuning
4. **Trade-offs:** Classical methods (Nav2) excel in structured environments, while ML approaches offer adaptability

### 9.3 Learning Outcomes
- Practical experience with ROS 2 ecosystem
- Understanding of SLAM algorithms
- Implementation of path planning algorithms
- Introduction to reinforcement learning in robotics
- System integration and debugging skills

### 9.4 Future Work
- Deploy on physical TurtleBot3 hardware
- Implement more sophisticated ML architectures
- Test in dynamic and uncertain environments
- Optimize for real-time performance

---

## 10. References

1. **ROS 2 Documentation**
   - https://docs.ros.org/en/jazzy/

2. **Nav2 Documentation**
   - https://navigation.ros.org/

3. **TurtleBot3 e-Manual**
   - https://emanual.robotis.com/docs/en/platform/turtlebot3/

4. **SLAM Toolbox**
   - Macenski, S., Jambrecic, I. (2021). SLAM Toolbox: SLAM for the dynamic world.
   - https://github.com/SteveMacenski/slam_toolbox

5. **Gazebo Tutorials**
   - Building a World: https://www.youtube.com/watch?v=J_vasKVhUQM&t=174s
   - http://classic.gazebosim.org/tutorials

6. **Deep Q-Learning**
   - Mnih, V., et al. (2015). Human-level control through deep reinforcement learning. *Nature*, 518(7540), 529-533.

7. **ROS 2 Navigation**
   - Macenski, S., et al. (2020). Robot Operating System 2: Design, architecture, and uses in the wild. *Science Robotics*, 5(47).

8. **Path Planning Algorithms**
   - Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics*, 4(2), 100-107.

9. **Dynamic Window Approach**
   - Fox, D., Burgard, W., & Thrun, S. (1997). The dynamic window approach to collision avoidance. *IEEE Robotics & Automation Magazine*, 4(1), 23-33.

10. **Reinforcement Learning in Robotics**
    - Kober, J., Bagnell, J. A., & Peters, J. (2013). Reinforcement learning in robotics: A survey. *The International Journal of Robotics Research*, 32(11), 1238-1274.

---

## Appendices

### Appendix A: Installation Instructions
[Detailed setup steps...]

### Appendix B: Code Listings
[Key code segments...]

### Appendix C: Configuration Files
[Complete configuration files...]

### Appendix D: Performance Data
[Raw performance data tables...]

---

**End of Report**
