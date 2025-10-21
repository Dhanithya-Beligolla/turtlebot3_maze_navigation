#!/bin/bash

# TurtleBot3 Maze Navigation - Setup Script
# This script helps set up the project for first-time use

echo "========================================"
echo "TurtleBot3 Maze Navigation Setup"
echo "========================================"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if ROS 2 is installed
echo -e "${YELLOW}Checking ROS 2 installation...${NC}"
if [ -f "/opt/ros/jazzy/setup.bash" ]; then
    echo -e "${GREEN}✓ ROS 2 Jazzy found${NC}"
    source /opt/ros/jazzy/setup.bash
else
    echo -e "${RED}✗ ROS 2 Jazzy not found. Please install ROS 2 Jazzy first.${NC}"
    echo "Visit: https://docs.ros.org/en/jazzy/Installation.html"
    exit 1
fi

# Check if TurtleBot3 packages are installed
echo -e "${YELLOW}Checking TurtleBot3 packages...${NC}"
if ros2 pkg list | grep -q "turtlebot3"; then
    echo -e "${GREEN}✓ TurtleBot3 packages found${NC}"
else
    echo -e "${RED}✗ TurtleBot3 packages not found${NC}"
    echo "Installing TurtleBot3 packages..."
    sudo apt update
    sudo apt install -y ros-jazzy-turtlebot3*
fi

# Check if Nav2 is installed
echo -e "${YELLOW}Checking Nav2 installation...${NC}"
if ros2 pkg list | grep -q "nav2"; then
    echo -e "${GREEN}✓ Nav2 found${NC}"
else
    echo -e "${RED}✗ Nav2 not found${NC}"
    echo "Installing Nav2..."
    sudo apt install -y ros-jazzy-navigation2 ros-jazzy-nav2-bringup
fi

# Check if SLAM Toolbox is installed
echo -e "${YELLOW}Checking SLAM Toolbox...${NC}"
if ros2 pkg list | grep -q "slam_toolbox"; then
    echo -e "${GREEN}✓ SLAM Toolbox found${NC}"
else
    echo -e "${RED}✗ SLAM Toolbox not found${NC}"
    echo "Installing SLAM Toolbox..."
    sudo apt install -y ros-jazzy-slam-toolbox
fi

# Check if Gazebo is installed
echo -e "${YELLOW}Checking Gazebo...${NC}"
if command -v gazebo &> /dev/null; then
    echo -e "${GREEN}✓ Gazebo found${NC}"
else
    echo -e "${RED}✗ Gazebo not found${NC}"
    echo "Installing Gazebo..."
    sudo apt install -y gazebo ros-jazzy-gazebo-ros-pkgs
fi

# Set TURTLEBOT3_MODEL environment variable
echo -e "${YELLOW}Setting TURTLEBOT3_MODEL environment variable...${NC}"
if grep -q "TURTLEBOT3_MODEL" ~/.bashrc; then
    echo -e "${GREEN}✓ TURTLEBOT3_MODEL already set${NC}"
else
    echo 'export TURTLEBOT3_MODEL=burger' >> ~/.bashrc
    export TURTLEBOT3_MODEL=burger
    echo -e "${GREEN}✓ TURTLEBOT3_MODEL set to 'burger'${NC}"
fi

# Create directories if they don't exist
echo -e "${YELLOW}Creating project directories...${NC}"
mkdir -p maps
mkdir -p models
mkdir -p logs
echo -e "${GREEN}✓ Directories created${NC}"

# Check Python dependencies for DQN
echo -e "${YELLOW}Checking Python dependencies for DQN...${NC}"
if python3 -c "import torch" &> /dev/null; then
    echo -e "${GREEN}✓ PyTorch found${NC}"
else
    echo -e "${YELLOW}PyTorch not found. Install with:${NC}"
    echo "  pip3 install torch torchvision torchaudio"
fi

if python3 -c "import numpy" &> /dev/null; then
    echo -e "${GREEN}✓ NumPy found${NC}"
else
    echo -e "${YELLOW}NumPy not found. Install with:${NC}"
    echo "  pip3 install numpy"
fi

# Build the workspace
echo ""
echo -e "${YELLOW}Ready to build workspace?${NC}"
read -p "Build now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Building workspace...${NC}"
    cd ../..
    colcon build --symlink-install
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Build successful!${NC}"
        
        # Add workspace to .bashrc
        WORKSPACE_PATH="$(pwd)"
        if grep -q "${WORKSPACE_PATH}/install/setup.bash" ~/.bashrc; then
            echo -e "${GREEN}✓ Workspace already sourced in .bashrc${NC}"
        else
            echo "source ${WORKSPACE_PATH}/install/setup.bash" >> ~/.bashrc
            echo -e "${GREEN}✓ Workspace added to .bashrc${NC}"
        fi
    else
        echo -e "${RED}✗ Build failed. Please check the error messages above.${NC}"
        exit 1
    fi
fi

# Summary
echo ""
echo "========================================"
echo -e "${GREEN}Setup Complete!${NC}"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Source your workspace:"
echo "   source ~/.bashrc"
echo ""
echo "2. Launch the system:"
echo "   ros2 launch turtlebot3_maze_navigation gazebo_world.launch.py"
echo ""
echo "3. Follow the Quick Start Guide:"
echo "   cat docs/QUICKSTART.md"
echo ""
echo "For detailed instructions, see:"
echo "  - docs/INSTALLATION.md"
echo "  - docs/QUICKSTART.md"
echo "  - docs/RESOURCES.md"
echo ""
echo "Happy navigating! 🤖"
