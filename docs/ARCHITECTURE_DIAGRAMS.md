# System Architecture Diagrams

## 1. Overall System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                                                                 │
│  ┌────────────┐              ┌──────────────┐                 │
│  │   RViz2    │              │   Terminal   │                 │
│  │            │              │   Commands   │                 │
│  │ - Map View │              │              │                 │
│  │ - Goal Set │              │              │                 │
│  │ - Robot    │              │              │                 │
│  └─────┬──────┘              └──────────────┘                 │
└────────┼─────────────────────────────────────────────────────┘
         │
         │ /goal_pose
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      ROS 2 MIDDLEWARE                           │
│                                                                 │
│  ┌───────────┐    ┌───────────┐    ┌────────────┐            │
│  │   SLAM    │───▶│    Map    │───▶│    Nav2    │            │
│  │  Toolbox  │    │  Server   │    │   Stack    │            │
│  └─────┬─────┘    └───────────┘    └──────┬─────┘            │
│        │                                    │                  │
│        │ /map                               │ /cmd_vel         │
│        │                                    │                  │
│  ┌─────┴────────────────────────────────────┴─────┐           │
│  │           Robot State Publisher                │           │
│  │              TF Transforms                     │           │
│  └────────────────────────────────────────────────┘           │
└──────────────────┬──────────────────────┬─────────────────────┘
                   │                      │
                   │ /scan, /odom        │
                   ▼                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                       GAZEBO SIMULATOR                          │
│                                                                 │
│  ┌────────────┐           ┌──────────────┐                    │
│  │   Maze     │           │  TurtleBot3  │                    │
│  │   World    │           │    Burger    │                    │
│  │            │           │              │                    │
│  │ - Walls    │           │ - LiDAR      │                    │
│  │ - Physics  │           │ - Wheels     │                    │
│  └────────────┘           └──────────────┘                    │
└─────────────────────────────────────────────────────────────────┘
```

## 2. Navigation Pipeline

```
START: User clicks goal in RViz2
  │
  ▼
┌─────────────────────┐
│   Goal Selector     │  Receives goal pose
│   (Optional)        │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Nav2 BT Navigator  │  Behavior tree coordination
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Global Planner     │  Path planning (Dijkstra/A*)
│                     │
│  Input: Map, Goal   │
│  Output: Path       │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Path Smoother      │  Optimize path
│  (Optional)         │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Controller Server  │  Follow path
│  (DWB)              │
│                     │
│  Input: Path, Scan  │
│  Output: Velocities │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Robot Base         │  Execute motion
│  (TurtleBot3)       │
└──────────┬──────────┘
           │
           ▼
         GOAL REACHED?
           │
           ├─ YES ──▶ SUCCESS! 🎉
           │
           └─ NO ───▶ Recovery Behavior
                         │
                         ├─ Spin
                         ├─ Backup
                         ├─ Wait
                         │
                         └──▶ Retry Navigation
```

## 3. SLAM Process

```
START: Launch SLAM
  │
  ▼
┌─────────────────────┐
│  LiDAR Scanner      │  360° scan at 5Hz
└──────────┬──────────┘
           │ /scan
           ▼
┌─────────────────────┐
│  Scan Matcher       │  Compare scans
│                     │
│  - Match features   │
│  - Estimate motion  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Pose Graph         │  Build graph
│                     │
│  - Nodes: Poses     │
│  - Edges: Constraints│
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Loop Closure       │  Detect revisits
│  Detection          │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Graph Optimization │  Adjust poses
│  (Ceres Solver)     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Map Builder        │  Generate occupancy grid
│                     │
│  Output: map.pgm    │
│          map.yaml   │
└─────────────────────┘
```

## 4. DQN Training Loop

```
START: Initialize DQN
  │
  ▼
┌─────────────────────┐
│  State              │  Get LiDAR readings (24 values)
│  Observation        │  Normalize to [0, 1]
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Action Selection   │  Epsilon-greedy
│                     │
│  if random < ε:     │
│    random action    │
│  else:              │
│    argmax Q(s, a)   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Execute Action     │  Publish velocity command
│                     │
│  /cmd_vel          │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Get Reward         │  Calculate based on:
│                     │  - Distance to goal
│                     │  - Collision (-100)
│                     │  - Goal reached (+200)
│                     │  - Time penalty (-1)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Store Experience   │  (s, a, r, s', done)
│  in Replay Buffer   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Sample Batch       │  Random batch from buffer
│                     │
│  Batch size: 64     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Compute Loss       │  MSE between:
│                     │  - Q(s, a)
│                     │  - r + γ * max Q(s', a')
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Backpropagation    │  Update network weights
│                     │
│  Adam optimizer     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Update Target Net  │  Every 10 episodes
│                     │
│  θ_target ← θ_policy│
└──────────┬──────────┘
           │
           ▼
         Episode Done?
           │
           ├─ YES ──▶ Decay ε, Reset environment
           │            │
           │            └──▶ Loop back to START
           │
           └─ NO ───▶ Continue episode
                        │
                        └──▶ Loop to State Observation
```

## 5. Data Flow Diagram

```
                    ┌──────────────┐
                    │   Gazebo     │
                    │  Simulator   │
                    └───┬──────┬───┘
                        │      │
              /scan     │      │ /odom
                        │      │
        ┌───────────────┘      └──────────────┐
        │                                     │
        ▼                                     ▼
┌───────────────┐                    ┌────────────────┐
│  SLAM Toolbox │                    │   Nav2 Stack   │
│               │                    │                │
│  - Mapping    │                    │  - Localize    │
│  - Pose est.  │                    │  - Plan        │
└───────┬───────┘                    │  - Control     │
        │                            └────────┬───────┘
        │ /map                                │
        │                                     │ /cmd_vel
        ▼                                     ▼
┌───────────────┐                    ┌────────────────┐
│  Map Server   │────────────────────▶│  Controllers   │
│               │    /map             │                │
└───────────────┘                    └────────────────┘

                   ┌──────────────┐
                   │   RViz2      │
                   │              │
                   │  Subscribes: │
                   │  - /map      │
                   │  - /scan     │
                   │  - /odom     │
                   │  - /plan     │
                   │              │
                   │  Publishes:  │
                   │  - /goal_pose│
                   └──────────────┘
```

## 6. File Dependencies

```
┌─────────────────────────────────────────────────────────┐
│                     package.xml                         │
│  Defines: Dependencies, package metadata                │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                   CMakeLists.txt                        │
│  Defines: Build instructions, install rules             │
└────────────────────┬────────────────────────────────────┘
                     │
       ┌─────────────┼──────────────┐
       │             │              │
       ▼             ▼              ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│  Launch  │  │  Config  │  │ Scripts  │
│  Files   │  │  Files   │  │          │
│          │  │          │  │          │
│  .py     │  │  .yaml   │  │  .py     │
└──────────┘  └──────────┘  └──────────┘
       │             │              │
       └─────────────┼──────────────┘
                     │
                     ▼
            ┌────────────────┐
            │  Gazebo World  │
            │   .world       │
            └────────────────┘
```

## 7. Launch Sequence

```
Option A: Full System
═══════════════════════

full_system.launch.py
         │
         ├──▶ gazebo_world.launch.py
         │         │
         │         ├──▶ gzserver (Gazebo server)
         │         ├──▶ gzclient (Gazebo GUI)
         │         ├──▶ robot_state_publisher
         │         └──▶ spawn_turtlebot3
         │
         └──▶ navigation.launch.py
                   │
                   ├──▶ map_server
                   ├──▶ amcl (localization)
                   ├──▶ bt_navigator
                   ├──▶ controller_server
                   ├──▶ planner_server
                   ├──▶ behavior_server
                   └──▶ rviz2

Option B: Step by Step
═══════════════════════

Step 1: gazebo_world.launch.py
         │
         └──▶ [Gazebo components as above]

Step 2: slam_mapping.launch.py
         │
         ├──▶ slam_toolbox
         └──▶ rviz2

Step 3: (Teleoperate to build map)

Step 4: (Save map)

Step 5: navigation.launch.py
         │
         └──▶ [Navigation components as above]
```

## 8. Performance Monitoring

```
┌─────────────────────────────────────────────────────────┐
│               Performance Analyzer                      │
└─────────────┬───────────────────────────────────────────┘
              │
     ┌────────┼────────┐
     │        │        │
     ▼        ▼        ▼
  ┌─────┐ ┌─────┐  ┌──────┐
  │/plan│ │/odom│  │/goal │
  └──┬──┘ └──┬──┘  └───┬──┘
     │       │         │
     │       │         └──▶ Start timer
     │       │
     │       └──▶ Calculate actual distance
     │
     └──▶ Calculate planned distance
                │
                ▼
        ┌───────────────┐
        │  Compute:     │
        │  - Time       │
        │  - Efficiency │
        │  - Success    │
        └───────┬───────┘
                │
                ▼
        ┌───────────────┐
        │  Write to CSV │
        │  - Timestamp  │
        │  - Metrics    │
        │  - Goal ID    │
        └───────────────┘
```

## 9. Package Organization

```
turtlebot3_maze_navigation/
│
├── Core Package Files
│   ├── package.xml         ──▶ ROS 2 package manifest
│   ├── CMakeLists.txt      ──▶ Build configuration
│   └── .gitignore          ──▶ Git ignore rules
│
├── Runtime Generation
│   ├── worlds/             ──▶ Simulation environments
│   ├── models/             ──▶ Custom Gazebo models
│   └── maps/               ──▶ Generated maps (runtime)
│
├── Configuration
│   ├── config/
│   │   ├── slam_params.yaml    ──▶ SLAM settings
│   │   └── nav2_params.yaml    ──▶ Navigation settings
│   │
│   └── launch/
│       ├── gazebo_world.launch.py
│       ├── slam_mapping.launch.py
│       ├── navigation.launch.py
│       └── full_system.launch.py
│
├── Source Code
│   ├── scripts/
│   │   ├── goal_selector.py
│   │   └── performance_analyzer.py
│   │
│   └── src/
│       └── dqn_navigation/
│           └── dqn_agent.py
│
└── Documentation
    ├── docs/
    │   ├── FINAL_REPORT.md
    │   ├── INSTALLATION.md
    │   ├── QUICKSTART.md
    │   └── RESOURCES.md
    │
    ├── README.md
    ├── TODO.md
    ├── PROJECT_SUMMARY.md
    └── setup.sh
```

## 10. Coordinate System

```
Maze Coordinate System (Top View)
══════════════════════════════════

        ▲ Y (North)
        │
        │
  3.5 ──┼──────────────────────
        │                     │
  3.0 ──┤  ┌────┐  ┌────┬────┤
        │  │    │  │    │    │
  2.5 ──┤  │    │  │    │    │
        │  ├────┼──┼────┘    │
  2.0 ──┤  │    │  │         │
        │  │    │  └────┐    │
  1.5 ──┤  ├────┼───────┼────┤
        │  │    │       │    │
  1.0 ──┤  │    └───────┘    │
        │  │                 │
  0.5 ──┤  │  ●START         │
        │  │                 │
  0.0 ──┼──┴──────────────────
        │
        └────┼────┼────┼────┼───▶ X (East)
           0.0  0.5  1.0 ···  3.5

Grid cells: 0.5m × 0.5m
Total size: 3.5m × 3.5m (7×7 cells)
Origin: (0, 0)
Robot start: (0.5, 0.5)
```

---

These diagrams illustrate the complete system architecture, data flow, and process pipelines for the TurtleBot3 maze navigation project.
