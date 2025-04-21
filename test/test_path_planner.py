import os
import math
import time

import pytest
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from custom_msg.msg import TrajectoryPoint
from geometry_msgs.msg import Pose, Twist

@pytest.fixture(scope="module")
def ros_setup():
    rclpy.init()
    node = rclpy.create_node('test_path_planner_node')
    yield node
    node.destroy_node()
    rclpy.shutdown()

def publish_fake_odom(node, x=0.0, y=0.0, interval=0.1, count=1):
    pub = node.create_publisher(Odometry, '/odom', 10)
    for _ in range(count):
        odom = Odometry()
        odom.pose.pose.position.x = x
        odom.pose.pose.position.y = y
        odom.pose.pose.orientation.w = 1.0  # No rotation
        odom.header.frame_id = "map"
        odom.header.stamp = node.get_clock().now().to_msg()
        pub.publish(odom)
        rclpy.spin_once(node, timeout_sec=interval)
    node.destroy_publisher(pub)

def test_trajectory_reaches_goal(ros_setup):
    node = ros_setup
    received_msgs = []

    def traj_callback(msg):
        received_msgs.append(msg)

    sub = node.create_subscription(
        TrajectoryPoint,
        '/trajectory_point',
        traj_callback,
        10
    )

    # Step 1: Publish odometry near the goal
    goal_x = 7.0687
    goal_y = 0.6728
    publish_fake_odom(node, x=goal_x - 1.0, y=goal_y, interval=0.1, count=5)

    # Step 2: Wait for trajectory
    timeout = time.time() + 5  # wait up to 5 seconds
    while len(received_msgs) == 0 and time.time() < timeout:
        rclpy.spin_once(node, timeout_sec=0.1)

    assert len(received_msgs) > 0, "No trajectory received."

    traj_msg = received_msgs[0]
    pose = traj_msg.poses[0].pose.position
    dist = math.hypot(pose.x - goal_x, pose.y - goal_y)

    assert dist < 2.0, f"Trajectory target too far from goal. Distance: {dist:.2f}"

    # Step 3: Publish odometry at the goal to simulate arrival
    publish_fake_odom(node, x=goal_x, y=goal_y, interval=0.1, count=5)

    # Step 4: Wait for zero-velocity trajectory after goal reached
    zero_vel_msg = None
    timeout = time.time() + 5
    while time.time() < timeout:
        rclpy.spin_once(node, timeout_sec=0.1)
        if len(received_msgs) > 1:
            for msg in received_msgs:
                if len(msg.velocities) > 0 and msg.velocities[0].twist.linear.x == 0.0:
                    zero_vel_msg = msg
                    break
        if zero_vel_msg:
            break

    assert zero_vel_msg is not None, "No zero-velocity trajectory received after reaching goal."

    node.destroy_subscription(sub)
