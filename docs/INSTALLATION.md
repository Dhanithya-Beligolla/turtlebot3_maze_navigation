# Installation Guide - TurtleBot3 Maze Navigation

## Prerequisites
- Ubuntu 22.04 or 24.04
- At least 8GB RAM
- 20GB free disk space

## Step 1: Install ROS 2 Jazzy

```bash
# Set locale
locale  # check for UTF-8

sudo apt update && sudo apt install locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8

# Setup sources
sudo apt install software-properties-common
sudo add-apt-repository universe

sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg

echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

# Install ROS 2 Jazzy Desktop
sudo apt update
sudo apt upgrade
sudo apt install ros-jazzy-desktop

# Install development tools
sudo apt install ros-dev-tools
```

## Step 2: Setup ROS 2 Environment

```bash
# Add to .bashrc
echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
source ~/.bashrc

# Verify installation
ros2 --version
```

## Step 3: Install TurtleBot3 Packages

```bash
# Install TurtleBot3 packages
sudo apt install ros-jazzy-turtlebot3*

# Set TurtleBot3 model
echo "export TURTLEBOT3_MODEL=burger" >> ~/.bashrc
source ~/.bashrc
```

## Step 4: Install Navigation Stack

```bash
# Install Nav2
sudo apt install ros-jazzy-navigation2 ros-jazzy-nav2-bringup

# Install SLAM Toolbox
sudo apt install ros-jazzy-slam-toolbox

# Install additional tools
sudo apt install ros-jazzy-robot-localization
sudo apt install ros-jazzy-cartographer
```

## Step 5: Install Gazebo

```bash
# Install Gazebo packages for ROS 2
sudo apt install ros-jazzy-gazebo-ros-pkgs

# Install Gazebo Classic (if needed)
sudo apt install gazebo
```

## Step 6: Clone and Build Project

```bash
# Create workspace
mkdir -p ~/turtlebot3_ws/src
cd ~/turtlebot3_ws/src

# Clone the project 
git clone https://github.com/Dhanithya-Beligolla/turtlebot3_maze_navigation.git

# Install dependencies
cd ~/turtlebot3_ws
rosdep install -i --from-path src --rosdistro jazzy -y

# Build workspace
cd ~/turtlebot3_ws
colcon build --symlink-install

# Source workspace
echo "source ~/turtlebot3_ws/install/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

## Step 7: Install Python Dependencies (for DQN)

```bash
# Install PyTorch
pip3 install torch torchvision torchaudio

# Install additional Python packages
pip3 install numpy matplotlib pandas
```

## Step 8: Verify Installation

```bash
# Check if package is found
ros2 pkg list | grep turtlebot3_maze_navigation

# Test Gazebo launch
ros2 launch turtlebot3_maze_navigation gazebo_world.launch.py
```

## Troubleshooting

### Issue: TURTLEBOT3_MODEL not set
```bash
export TURTLEBOT3_MODEL=burger
```

### Issue: Package not found
```bash
source ~/turtlebot3_ws/install/setup.bash
```

### Issue: Gazebo crashes
```bash
# Try reducing physics update rate
# Edit world file and adjust <max_step_size>
```

### Issue: Nav2 not working
```bash
# Make sure map is saved correctly
ls ~/turtlebot3_ws/src/turtlebot3_maze_navigation/maps/
# Should see maze_map.yaml and maze_map.pgm
```

## Additional Resources

- ROS 2 Documentation: https://docs.ros.org/en/jazzy/
- TurtleBot3 Manual: https://emanual.robotis.com/
- Nav2 Guide: https://navigation.ros.org/
- SLAM Toolbox: https://github.com/SteveMacenski/slam_toolbox
