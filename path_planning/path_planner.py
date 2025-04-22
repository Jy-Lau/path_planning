#!/usr/bin/env python3

# Standard Python imports
import math

# ROS2 Python library
import rclpy
from rclpy.node import Node

# Custom and standard message types
from custom_msg.msg import TrajectoryPoint
from geometry_msgs.msg import PoseStamped, TwistStamped, Point
from nav_msgs.msg import Odometry
from visualization_msgs.msg import Marker
from std_srvs.srv import SetBool  # Service type for boolean requests

# Utility for quaternion math
from tf_transformations import quaternion_from_euler


class PathPlanner(Node):
    """
    A ROS2 node that plans straight-line trajectories towards a goal,
    with optional emergency reroute to a fixed hospital location.
    """

    def __init__(self):
        super().__init__('path_planner')

        # Publisher: send trajectory points to the controller
        self.pub_traj = self.create_publisher(
            TrajectoryPoint, '/trajectory_point', 10)

        # Publisher: visualize current goal or path in RViz
        self.pub_marker = self.create_publisher(
            Marker, '/trajectory_marker', 10)

        # Subscriber: current robot odometry
        self.create_subscription(
            Odometry, '/odom', self.odom_cb, 10)

        # Subscriber: incoming goal pose from higher-level planner
        self.create_subscription(
            PoseStamped, '/goal_pose', self.goal_cb, 10)

        # Timer-driven loop at 30 Hz
        self.timer = self.create_timer(1.0 / 30.0, self.loop)

        # Initialize state variables
        self.cur_pos = None          # Latest robot position
        self.cur_orientation = None  # Latest robot orientation
        self.start_pos = None        # Position at first localization callback
        self.goal_pose = None        # Desired goal pose
        self.goal_active = False     # Flag: goal is active

        # Trajectory parameters
        self.arrival_tol = 0.3  # Distance threshold to consider "arrived"
        self.speed = 0.4        # Base speed for trajectory

        # Emergency reroute flag and service
        self.emergency_reroute = False               # Toggle for hospital reroute
        self.srv = self.create_service(
            SetBool, '/reroute_request', self.reroute_cb)

        # Confirmation of startup
        self.get_logger().info(
            "PathPlanner ready (multi-waypoint straight mode)."
        )

    def odom_cb(self, msg: Odometry):
        """
        Odometry callback: store current position & orientation.
        Logs the first valid pose as "Localization acquired".
        """
        self.cur_pos = msg.pose.pose.position        # Update current position
        self.cur_orientation = msg.pose.pose.orientation  # Update orientation

        # Log localization acquisition only once
        if self.start_pos is None:
            self.start_pos = self.cur_pos
            self.get_logger().info(
                f"Localization acquired at x={self.cur_pos.x:.2f}, "
                f"y={self.cur_pos.y:.2f}"
            )

        # Log raw odometry initialization once
        if not hasattr(self, 'odom_logged'):
            self.get_logger().info(
                f"Odometry initialized at x={self.cur_pos.x:.2f}, "
                f"y={self.cur_pos.y:.2f}"
            )
            self.odom_logged = True

    def goal_cb(self, msg: PoseStamped):
        """
        Goal callback: store incoming goal and activate planning.
        """
        self.goal_pose = msg       # Save desired goal pose
        self.goal_active = True    # Enable planning loop
        self.get_logger().info(
            f"Goal received: x={msg.pose.position.x:.2f}, "
            f"y={msg.pose.position.y:.2f}"
        )

    def loop(self):
        """
        Main planning loop:
        - If emergency reroute is enabled, override goal to hospital.
        - Generate a 3-point straight-line trajectory to the goal.
        - Smooth the path, assign velocities, and publish.
        - Visualize the goal or emergency path with markers.
        """
        # Ensure we have valid odometry and an active goal
        if self.cur_pos is None or self.goal_pose is None or not self.goal_active:
            return

        cx, cy = self.cur_pos.x, self.cur_pos.y
        gx = self.goal_pose.pose.position.x
        gy = self.goal_pose.pose.position.y

        # Override goal to fixed hospital location (3,7) if emergency
        if self.emergency_reroute:
            gx, gy = 3.0, 7.0

        # Compute straight-line distance
        dist = math.hypot(cx - gx, cy - gy)

        # Initialize TrajectoryPoint message
        traj = TrajectoryPoint()
        traj.header.stamp = self.get_clock().now().to_msg()  # Timestamp
        traj.header.frame_id = "map"                    # Coordinate frame

        num_points = 3
        raw_poses = []

        # Generate raw waypoints between current and goal
        for i in range(1, num_points + 1):
            ratio = i / num_points
            x = cx + ratio * (gx - cx)
            y = cy + ratio * (gy - cy)
            yaw = math.atan2(gy - cy, gx - cx)
            q = quaternion_from_euler(0.0, 0.0, yaw)

            pose = PoseStamped()
            pose.header = traj.header                   # Inherit header
            pose.pose.position.x = x                   # Waypoint position
            pose.pose.position.y = y
            pose.pose.orientation.x = q[0]             # Waypoint orientation
            pose.pose.orientation.y = q[1]
            pose.pose.orientation.z = q[2]
            pose.pose.orientation.w = q[3]
            raw_poses.append(pose)

        # Smooth path with moving average filter
        smoothed = self._smooth_path(raw_poses, window_size=2)

        # Populate trajectory poses & velocities
        traj.poses = []
        traj.velocities = []
        for idx, pose in enumerate(smoothed):
            # Determine speed based on remaining distance and index
            speed = 0.0 if dist < self.arrival_tol else (self.speed - 0.1 * idx)
            traj.poses.append(pose)
            traj.velocities.append(self._make_twist(speed))

            # Log each waypoint for debugging
            self.get_logger().info(
                f"Waypoint {idx+1}/{num_points}: "
                f"x={pose.pose.position.x:.2f}, "
                f"y={pose.pose.position.y:.2f}, "
                f"speed={speed:.2f}"
            )

        # Once arrived, deactivate goal
        if dist < self.arrival_tol:
            self.goal_active = False
            self.get_logger().info(
                "Final destination reached. Stop trajectory sent."
            )

        # Publish trajectory and visualization marker
        self.pub_traj.publish(traj)
        self._publish_marker(gx, gy)

    def _make_twist(self, lin_x):
        """
        Helper: create a TwistStamped message for a given linear x velocity.
        """
        t = TwistStamped()
        # Stamp the message with current time
        t.header.stamp = self.get_clock().now().to_msg()
        # Set the frame to the robot's base
        t.header.frame_id = "base_link"
        # Assign linear x velocity
        t.twist.linear.x = lin_x
        return t
    
    # To visualise the markere in the Rviz   
    def _publish_marker(self, x, y):
        """
        Helper: publish a Sphere marker at (x,y) in the map frame.
        """
        marker = Marker()
        # Header fields
        marker.header.frame_id = "map"
        marker.header.stamp = self.get_clock().now().to_msg()
        # Namespace and ID for RViz
        marker.ns = "goal"
        marker.id = 0
        # Visual properties
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD
        marker.pose.position.x = x  # Marker position X
        marker.pose.position.y = y  # Marker position Y
        marker.pose.position.z = 0.0
        marker.scale.x = marker.scale.y = marker.scale.z = 0.3  # Sphere scale
        # Color: red sphere
        marker.color.r = 1.0
        marker.color.g = 0.0
        marker.color.b = 0.0
        marker.color.a = 1.0
        self.pub_marker.publish(marker)

    #Path Smoothing via Moving Average Filter - Referred from the mentioned below
    #Path Smoothing Techniques in Robot Navigation: State-of-the-Art, Current, and Future Challenges. Sensors 2018, 18(9), 3170. https://doi.org/10.3390/s18093170
    #Tutorials and practical implementations in ROS-based autonomous systems (e.g., Pure Pursuit controllers, ROS Navigation Stack).
    
    def _smooth_path(self, poses, window_size=2):
        """
        Helper: smooth a list of PoseStamped via moving average filter.
        """
        smoothed = []
        for i in range(len(poses)):
            # Determine window of neighbors
            start = max(0, i - window_size)
            end = min(len(poses), i + window_size + 1)
            # Compute average position
            avg_x = sum(p.pose.position.x for p in poses[start:end]) / (end - start)
            avg_y = sum(p.pose.position.y for p in poses[start:end]) / (end - start)
            new_pose = PoseStamped()
            new_pose.header = poses[i].header
            new_pose.pose.position.x = avg_x  # Smoothed X
            new_pose.pose.position.y = avg_y  # Smoothed Y
            new_pose.pose.orientation = poses[i].pose.orientation  # Preserve orientation
            smoothed.append(new_pose)
        return smoothed

    def reroute_cb(self, request, response):
        """
        Service callback: toggle emergency reroute on/off.
        Logs change and returns a confirmation message.
        """
        # If client toggles value, update flag and message
        if request.data != self.emergency_reroute:
            response.message = (
                f"Emergency reroute: {self.emergency_reroute} -> {request.data}"
            )
            self.emergency_reroute = request.data  # Apply new state
        else:
            response.message = (
                f"No change, emergency reroute remains "
                f"{self.emergency_reroute}"
            )
        response.success = True
        self.get_logger().info(response.message)  # Log confirmation
        return response


def main(args=None):
    """
    Entry point: initialize ROS node and spin.
    """
    rclpy.init(args=args)      # Initialize ROS client library
    node = PathPlanner()       # Instantiate planner node
    try:
        rclpy.spin(node)       # Keep node alive
    finally:
        node.destroy_node()    # Cleanup
        rclpy.shutdown()       # Shutdown ROS


if __name__ == '__main__':
    main()
