"""
Unit Tests for PathPlanner Node

This test file verifies functionality based on:
📌 User Story 2.2: Path planning generates a smooth, straight-line trajectory
🔗 Linked to Component Requirements: REQ_PP_01 to REQ_PP_05
✅ Validates behavior via Test Cases: TC_PP_01 to TC_PP_06
"""

import rclpy
from rclpy.node import Node
import pytest
from std_msgs.msg import Header
from geometry_msgs.msg import PoseStamped, Quaternion
from nav_msgs.msg import Odometry
from custom_msg.msg import TrajectoryPoint
from visualization_msgs.msg import Marker
import time

# Utility to create a test PoseStamped
def create_pose(x, y):
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.pose.position.x = x
    pose.pose.position.y = y
    pose.pose.orientation = Quaternion(w=1.0)
    return pose

# Utility to create a test Odometry message
def create_odom(x, y):
    odom = Odometry()
    odom.header.frame_id = 'map'
    odom.pose.pose.position.x = x
    odom.pose.pose.position.y = y
    odom.pose.pose.orientation.w = 1.0
    return odom

# Helper function to spin node and allow timers/callbacks to run
def spin_and_wait(node, timeout_sec=1.0):
    end_time = node.get_clock().now().nanoseconds + int(timeout_sec * 1e9)
    while node.get_clock().now().nanoseconds < end_time:
        rclpy.spin_once(node, timeout_sec=0.1)

# --------------------------------------------------------------------------------
# ✅ TC_PP_01 - REQ_PP_01
# Validate that the planner generates a 3-point straight-line trajectory
# --------------------------------------------------------------------------------
@pytest.mark.rostest
def test_TC_PP_01_generate_trajectory(test_node):
    traj_msgs = []
    test_node.create_subscription(TrajectoryPoint, '/trajectory_point', traj_msgs.append, 10)

    pub_odom = test_node.create_publisher(Odometry, '/odom', 10)
    pub_goal = test_node.create_publisher(PoseStamped, '/goal_pose', 10)

    pub_odom.publish(create_odom(0.0, 0.0))
    spin_and_wait(test_node, 0.2)
    pub_goal.publish(create_pose(3.0, 3.0))

    spin_and_wait(test_node, 1.0)

    assert traj_msgs, "TC_PP_01: No trajectory received"
    traj = traj_msgs[-1]
    assert len(traj.poses) == 3, "TC_PP_01: Expected 3 points in trajectory"

# --------------------------------------------------------------------------------
# ✅ TC_PP_02 - REQ_PP_02
# Validate that each trajectory point includes a valid linear velocity
# --------------------------------------------------------------------------------
@pytest.mark.rostest
def test_TC_PP_02_velocity_in_trajectory(test_node):
    traj_msgs = []
    test_node.create_subscription(TrajectoryPoint, '/trajectory_point', traj_msgs.append, 10)

    pub_odom = test_node.create_publisher(Odometry, '/odom', 10)
    pub_goal = test_node.create_publisher(PoseStamped, '/goal_pose', 10)

    pub_odom.publish(create_odom(0.0, 0.0))
    spin_and_wait(test_node, 0.2)
    pub_goal.publish(create_pose(2.0, 2.0))

    spin_and_wait(test_node, 1.0)

    assert traj_msgs, "TC_PP_02: No trajectory message received"
    traj = traj_msgs[-1]
    assert len(traj.velocities) == 3, "TC_PP_02: Velocity list does not match pose count"
    assert all(vel.twist.linear.x >= 0.0 for vel in traj.velocities), "TC_PP_02: Invalid velocity values"

# --------------------------------------------------------------------------------
# ✅ TC_PP_03 - REQ_PP_03
# Validate that a red marker is published to RViz at the goal position
# --------------------------------------------------------------------------------
@pytest.mark.rostest
def test_TC_PP_03_marker_published(test_node):
    marker_msgs = []
    test_node.create_subscription(Marker, '/trajectory_marker', marker_msgs.append, 10)

    pub_odom = test_node.create_publisher(Odometry, '/odom', 10)
    pub_goal = test_node.create_publisher(PoseStamped, '/goal_pose', 10)

    pub_odom.publish(create_odom(1.0, 1.0))
    spin_and_wait(test_node, 0.2)
    pub_goal.publish(create_pose(4.0, 4.0))

    spin_and_wait(test_node, 1.0)

    assert marker_msgs, "TC_PP_03: No marker published"
    marker = marker_msgs[-1]
    assert abs(marker.pose.position.x - 4.0) < 0.2, "TC_PP_03: Marker X mismatch"
    assert abs(marker.pose.position.y - 4.0) < 0.2, "TC_PP_03: Marker Y mismatch"

# --------------------------------------------------------------------------------
# ✅ TC_PP_04 - REQ_PP_04
# Validate that goal is deactivated once within arrival tolerance (0.3m)
# --------------------------------------------------------------------------------
@pytest.mark.rostest
def test_TC_PP_04_goal_reached_stops_planning(test_node):
    traj_msgs = []
    test_node.create_subscription(TrajectoryPoint, '/trajectory_point', traj_msgs.append, 10)

    pub_odom = test_node.create_publisher(Odometry, '/odom', 10)
    pub_goal = test_node.create_publisher(PoseStamped, '/goal_pose', 10)

    pub_odom.publish(create_odom(0.0, 0.0))
    spin_and_wait(test_node, 0.2)
    pub_goal.publish(create_pose(0.1, 0.1))  # Within arrival tolerance

    spin_and_wait(test_node, 1.0)

    assert traj_msgs, "TC_PP_04: No trajectory message received"
    traj = traj_msgs[-1]
    assert all(vel.twist.linear.x == 0.0 for vel in traj.velocities), "TC_PP_04: Expected 0 velocity near goal"

# --------------------------------------------------------------------------------
# ✅ TC_PP_05 - REQ_PP_05
# Validate that goal is rerouted to hospital location (3.0, 7.0) when emergency is active
# --------------------------------------------------------------------------------
@pytest.mark.rostest
def test_TC_PP_05_emergency_reroute(test_node):
    marker_msgs = []
    test_node.create_subscription(Marker, '/trajectory_marker', marker_msgs.append, 10)

    pub_odom = test_node.create_publisher(Odometry, '/odom', 10)
    pub_goal = test_node.create_publisher(PoseStamped, '/goal_pose', 10)

    test_node.emergency_reroute = True  # Simulate emergency

    pub_odom.publish(create_odom(0.0, 0.0))
    spin_and_wait(test_node, 0.2)
    pub_goal.publish(create_pose(1.0, 1.0))  # Will be overridden

    spin_and_wait(test_node, 1.0)

    assert marker_msgs, "TC_PP_05: No marker published"
    marker = marker_msgs[-1]
    assert abs(marker.pose.position.x - 3.0) < 0.2, "TC_PP_05: Marker X mismatch (should be hospital)"
    assert abs(marker.pose.position.y - 7.0) < 0.2, "TC_PP_05: Marker Y mismatch (should be hospital)"

# --------------------------------------------------------------------------------
# ✅ TC_PP_06 - REQ_PP_01, REQ_PP_02
# Edge Case: Start == Goal; system should still publish trajectory with zero velocity
# --------------------------------------------------------------------------------
@pytest.mark.rostest
def test_TC_PP_06_zero_distance_goal(test_node):
    # Ensure clean state
    test_node.goal_active = False
    test_node.goal_pose = None

    traj_msgs = []
    test_node.create_subscription(TrajectoryPoint, '/trajectory_point', traj_msgs.append, 10)

    pub_odom = test_node.create_publisher(Odometry, '/odom', 10)
    pub_goal = test_node.create_publisher(PoseStamped, '/goal_pose', 10)

    # Publish starting odometry
    pub_odom.publish(create_odom(0.0, 0.0))
    spin_and_wait(test_node, 0.2)

    # Now publish goal = start
    pub_goal.publish(create_pose(0.0, 0.0))
    spin_and_wait(test_node, 1.5)

    assert traj_msgs, "TC_PP_06: No trajectory published"
    traj = traj_msgs[-1]
    assert all(vel.twist.linear.x == 0.0 for vel in traj.velocities), "TC_PP_06: Velocity should be 0 for zero-distance"

# --------------------------------------------------------------------------------
# ✅ TC_PP_07 - REQ_PP_06
# Validate that the emergency reroute flag toggles correctly via the service
# --------------------------------------------------------------------------------
@pytest.mark.rostest
def test_TC_PP_07_emergency_reroute_service(test_node):
    from std_srvs.srv import SetBool

    # Helper function to simulate service call
    def call_service(toggle_value):
        from unittest.mock import MagicMock
        request = SetBool.Request()
        request.data = toggle_value
        response = SetBool.Response()
        response.success = False
        response.message = ""
        # Call the actual callback
        return test_node.reroute_cb(request, response)

    # Case 1: Initial toggle from False -> True
    test_node.emergency_reroute = False
    response = call_service(True)
    assert response.success, "TC_PP_07: Expected success response on toggle"
    assert test_node.emergency_reroute is True, "TC_PP_07: reroute flag should be True"
    assert "False -> True" in response.message, "TC_PP_07: Incorrect response message"

    # Case 2: Same value again (True -> True)
    response = call_service(True)
    assert response.success, "TC_PP_07: Expected success even when no toggle"
    assert "remains True" in response.message, "TC_PP_07: Should report no change"

    # Case 3: Toggle back (True -> False)
    response = call_service(False)
    assert test_node.emergency_reroute is False, "TC_PP_07: reroute flag should be False again"
    assert "True -> False" in response.message, "TC_PP_07: Incorrect toggle message"
