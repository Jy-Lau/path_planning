#!/usr/bin/env python3
"""
Launch file to bring up all nodes required for Criteria 2:
1) Localization (Opti-Track → /odom)
2) Path Planner (drive straight to first stop or follow waypoints)
3) Control (consume /trajectory_point)
4) RViz2 (visualize /odom, /trajectory_point, etc.)

Adjust package names and RViz config path as needed.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    # path to your control params
    control_params = os.path.join(
        get_package_share_directory('control'),
        'config',
        'controller_params.yaml'
    )

    # path to an RViz config file (make one that shows /odom, /trajectory_point, Marker, etc.)
    rviz_config = os.path.join(
        get_package_share_directory('path_planning'),  # or your path planner pkg name
        'rviz',
        'criteria2.rviz'
    )

    return LaunchDescription([
        # Localization node
        Node(
            package='localization_pkg',            # <--- replace with your localization pkg
            executable='localization_node',     # <--- exe name
            name='localization_node',
            output='screen'
        ),

        # Path Planner node
        Node(
            package='path_planning',           # <--- replace with your planner pkg
            executable='path_planner',  # <--- exe name
            name='path_planner',
            output='screen'
        ),

        # Control node
        Node(
            package='control',
            executable='control',
            name='control_node',
            output='screen',
            parameters=[control_params]
        ),

        # RViz2
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config]
        ),
    ])
