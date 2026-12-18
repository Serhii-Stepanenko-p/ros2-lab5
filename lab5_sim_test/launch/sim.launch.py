import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument,
                            IncludeLaunchDescription)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    pkg = get_package_share_directory('lab5_sim_test')
    tb3 = get_package_share_directory('turtlebot3_gazebo')
    ros_gz_sim = get_package_share_directory('ros_gz_sim')

    world = os.path.join(pkg, 'worlds', 'lab5_empty.sdf')
    bridge_config = os.path.join(pkg, 'config', 'bridge.yaml')
    robot_sdf = os.path.join(tb3, 'models', 'turtlebot3_burger', 'model.sdf')
    with open(os.path.join(tb3, 'urdf', 'turtlebot3_burger.urdf')) as f:
        robot_urdf = f.read()

    gui = LaunchConfiguration('gui')

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='false',
                              description='true - відкрити вікно Gazebo, false - headless'),

        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.join(tb3, 'models')),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(ros_gz_sim, 'launch', 'gz_sim.launch.py')),
            launch_arguments={'gz_args': f'-r -s -v2 {world}',
                              'on_exit_shutdown': 'true'}.items(),
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(ros_gz_sim, 'launch', 'gz_sim.launch.py')),
            launch_arguments={'gz_args': '-g -v2'}.items(),
            condition=IfCondition(gui),
        ),

        Node(
            package='ros_gz_sim', executable='create', output='screen',
            arguments=['-name', 'burger', '-file', robot_sdf, '-x', '0.0', '-y', '0.0', '-z', '0.01'],
        ),

        Node(
            package='ros_gz_bridge', executable='parameter_bridge', output='screen',
            parameters=[{'config_file': bridge_config}],
        ),

        Node(
            package='robot_state_publisher', executable='robot_state_publisher',
            parameters=[{'use_sim_time': True, 'robot_description': robot_urdf}],
        ),
    ])
