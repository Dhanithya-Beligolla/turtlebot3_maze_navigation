#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    # Get package directories
    pkg_maze_nav = get_package_share_directory('turtlebot3_maze_navigation')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    pkg_turtlebot3_description = get_package_share_directory('turtlebot3_description')
    
    # Set Gazebo resource path to find TurtleBot3 meshes
    os.environ['GZ_SIM_RESOURCE_PATH'] = pkg_turtlebot3_description
    
    # Paths - use empty.sdf for now (simpler world file)
    world_file = os.path.join(pkg_maze_nav, 'worlds', 'empty.sdf')
    
    # TurtleBot3 model path
    turtlebot3_model = os.environ.get('TURTLEBOT3_MODEL', 'burger')
    urdf_path = os.path.join(
        get_package_share_directory('turtlebot3_description'),
        'urdf',
        f'turtlebot3_{turtlebot3_model}.urdf'
    )
    
    # Launch configuration variables
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    x_pose = LaunchConfiguration('x_pose', default='0.5')
    y_pose = LaunchConfiguration('y_pose', default='0.5')
    z_pose = LaunchConfiguration('z_pose', default='0.01')
    
    # Declare launch arguments
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )
    
    declare_x_position = DeclareLaunchArgument(
        'x_pose', default_value='0.5',
        description='Initial x position of TurtleBot3'
    )
    
    declare_y_position = DeclareLaunchArgument(
        'y_pose', default_value='0.5',
        description='Initial y position of TurtleBot3'
    )
    
    declare_z_position = DeclareLaunchArgument(
        'z_pose', default_value='0.01',
        description='Initial z position of TurtleBot3'
    )
    
    # Start Gazebo Sim directly with ExecuteProcess
    gazebo = ExecuteProcess(
        cmd=['gz', 'sim', '-r', world_file],
        output='screen'
    )
    
    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'robot_description': ParameterValue(
                Command(['xacro ', urdf_path]),
                value_type=str
            )
        }]
    )
    
    # Spawn TurtleBot3 using ros_gz_sim - but delay it to let Gazebo start
    spawn_turtlebot3 = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'turtlebot3_burger',
            '-topic', '/robot_description',
            '-x', x_pose,
            '-y', y_pose,
            '-z', z_pose
        ],
        output='screen'
    )
    
    # Bridge between ROS and Gazebo topics
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/imu@sensor_msgs/msg/Imu[gz.msgs.IMU',
        ],
        output='screen',
        remappings=[
            ('/scan', '/scan'),
            ('/odom', '/odom'),
            ('/cmd_vel', '/cmd_vel'),
        ]
    )
    
    # Create launch description
    ld = LaunchDescription()
    
    # Add launch arguments
    ld.add_action(declare_use_sim_time)
    ld.add_action(declare_x_position)
    ld.add_action(declare_y_position)
    ld.add_action(declare_z_position)
    
    # Add nodes and processes
    ld.add_action(gazebo)
    ld.add_action(robot_state_publisher)
    ld.add_action(spawn_turtlebot3)
    ld.add_action(bridge)
    
    return ld
