#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    """
    Full system launch file
    Launches Gazebo, mapping, and navigation all together
    """
    
    pkg_maze_nav = get_package_share_directory('turtlebot3_maze_navigation')
    
    # Launch Gazebo world
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_maze_nav, 'launch', 'gazebo_world.launch.py')
        )
    )
    
    # Launch navigation (requires pre-built map)
    navigation_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_maze_nav, 'launch', 'navigation.launch.py')
        )
    )
    
    ld = LaunchDescription()
    
    # Add all launches
    ld.add_action(gazebo_launch)
    ld.add_action(navigation_launch)
    
    return ld
