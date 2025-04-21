import os
import pytest
import rclpy
import time
import math

from launch import LaunchDescription
from launch_ros.actions import Node as LaunchNode
from launch_testing.actions import ReadyToTest
from std_msgs.msg import String
from nav_msgs.msg import Odometry
from custom_msg.msg import TrajectoryPoint

from rclpy.node import Node


@pytest.mark.launch_test
def generate_test_description():
    return LaunchDescription([
        LaunchNode(
            package='path_planning',
            executable='path_planner',
            name='path_planner',
            output='screen',
        ),
        ReadyToTest()
    ])


@pytest.mark.launch_test
def test_path_planner_behavior(launch_context):
    rclpy.init()
    node = rclpy.create_node('test_node')

    # --- Test 1: Validate trajectory published ---
    received_traj = []

    def traj_cb(msg):
        received_traj.append(msg)

    sub_traj = node.create_subscription(
        TrajectoryPoint,
        '/trajectory_point',
        traj_cb,
        10
    )

    pub_odom = node.create_publisher(Odometry, '/odom', 10)

    # Publish odometry near the goal
    for _ in range(5):
        odom = Odometry()
        odom.pose.pose.position.x = 6.0
        odom.pose.pose.position.y = 0.67
        odom.pose.pose.orientation.w = 1.0
        odom.header.frame_id = "map"
        odom.header.stamp = node.get_clock().now().to_msg()
        pub_odom.publish(odom)
        rclpy.spin_once(node, timeout_sec=0.1)

    timeout = time.time() + 5
    while not received_traj and time.time() < timeout:
        rclpy.spin_once(node, timeout_sec=0.1)

    assert received_traj, "❌ Test 1 Failed: No trajectory received."

    # --- Test 2: Emergency reroute to hospital ---
    pub_reroute = node.create_publisher(String, '/reroute_request', 10)
    pub_reroute.publish(String(data='emergency_reroute'))
    rclpy.spin_once(node, timeout_sec=0.2)

    timeout = time.time() + 5
    rerouted = False
    while time.time() < timeout:
        rclpy.spin_once(node, timeout_sec=0.1)
        if received_traj:
            last = received_traj[-1]
            target_x = last.poses[-1].pose.position.x
            target_y = last.poses[-1].pose.position.y
            if math.isclose(target_x, 10.0, abs_tol=0.5) and math.isclose(target_y, -5.0, abs_tol=0.5):
                rerouted = True
                break

    assert rerouted, "❌ Test 2 Failed: Emergency reroute to hospital not triggered."

    # --- Test 3: Reaching goal and expect stop ---
    goal_x = 7.0687
    goal_y = 0.6728

    for _ in range(5):
        odom = Odometry()
        odom.pose.pose.position.x = goal_x
        odom.pose.pose.position.y = goal_y
        odom.pose.pose.orientation.w = 1.0
        odom.header.frame_id = "map"
        odom.header.stamp = node.get_clock().now().to_msg()
        pub_odom.publish(odom)
        rclpy.spin_once(node, timeout_sec=0.1)

    timeout = time.time() + 5
    stopped = False
    while time.time() < timeout:
        rclpy.spin_once(node, timeout_sec=0.1)
        if received_traj:
            last = received_traj[-1]
            if last.velocities and last.velocities[0].twist.linear.x == 0.0:
                stopped = True
                break

    assert stopped, "❌ Test 3 Failed: Robot did not stop at goal."

    # --- Cleanup ---
    node.get_logger().info("✅ All tests passed.")
    sub_traj.destroy()
    pub_odom.destroy()
    pub_reroute.destroy()
    node.destroy_node()
    rclpy.shutdown()
