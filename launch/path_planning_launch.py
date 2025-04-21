# path_planner.py
#!/usr/bin/env python3

import math
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from custom_msg.msg import TrajectoryPoint
from geometry_msgs.msg import PoseStamped, TwistStamped
from std_msgs.msg import Header
from tf_transformations import quaternion_from_euler
from nav_msgs.msg import Odometry, Path

class PathPlanner(Node):
    def __init__(self):
        super().__init__('path_planner')

        # Publishers & Subscribers
        self.pub = self.create_publisher(TrajectoryPoint, '/trajectory_point', 10)
        self.create_subscription(Odometry,   '/odom',           self.odom_cb,       10)
        self.create_subscription(String,     '/reroute_request', self.reroute_cb,   10)
        self.create_subscription(PoseStamped,'/goal_pose',      self.goal_cb,      10)
        self.create_subscription(Path,       '/path',           self.path_cb,      10)

        # Run at 30 Hz
        self.timer = self.create_timer(1.0/30.0, self.loop)

        # State variables
        self.start_pos       = None
        self.cur_pos         = None
        self.cur_orientation = None
        self.emergency_reroute = False
        self.goal_pose       = None
        self.waypoints       = []
        self.wp_index        = 0

        # Parameters
        self.arrival_tol   = 0.5    # m
        self.speed         = 0.6    # m/s
        self.hospital_x    = 10.0   # hospital coordinates
        self.hospital_y    = -5.0

        self.get_logger().info("=== PathPlanner ready ===")

    def odom_cb(self, msg: Odometry):
        self.cur_pos = msg.pose.pose.position
        self.cur_orientation = msg.pose.pose.orientation
        if self.start_pos is None:
            self.start_pos = msg.pose.pose.position
            self.get_logger().info(
                f"Captured start: x={self.start_pos.x:.2f}, y={self.start_pos.y:.2f}"
            )

    def reroute_cb(self, msg: String):
        if msg.data == 'emergency_reroute':
            self.emergency_reroute = True
            self.get_logger().warn("⚠️ Emergency reroute → heading to hospital")

    def goal_cb(self, msg: PoseStamped):
        self.goal_pose = msg
        self.waypoints = []
        self.wp_index = 0
        self.get_logger().info(
            f"Received RViz2 Goal: x={msg.pose.position.x:.2f}, y={msg.pose.position.y:.2f}"
        )

    def path_cb(self, msg: Path):
        self.waypoints = msg.poses
        self.wp_index = 0
        self.goal_pose = None
        self.get_logger().info(
            f"Received Path with {len(self.waypoints)} waypoints"
        )

    def loop(self):
        # Require current pose
        if self.cur_pos is None:
            return
        cx, cy = self.cur_pos.x, self.cur_pos.y

        # Emergency reroute
        if self.emergency_reroute:
            traj = self._make_trajectory(cx, cy, self.hospital_x, self.hospital_y)
            self.pub.publish(traj)
            if math.hypot(cx - self.hospital_x, cy - self.hospital_y) < self.arrival_tol:
                self.get_logger().info("Arrived at hospital. Mission complete.")
                self.timer.cancel()
            return

        # Use Path waypoints if available
        if self.waypoints:
            if self.wp_index >= len(self.waypoints):
                self.get_logger().info("Completed all waypoints.")
                self.timer.cancel()
                return

            target = self.waypoints[self.wp_index].pose.position
            traj = self._make_trajectory(cx, cy, target.x, target.y)
            self.pub.publish(traj)
            if math.hypot(cx - target.x, cy - target.y) < self.arrival_tol:
                self.get_logger().info(
                    f"Reached waypoint {self.wp_index+1}/{len(self.waypoints)}"
                )
                self.wp_index += 1
            return

        # Use single goal_pose if set
        if self.goal_pose:
            tx = self.goal_pose.pose.position.x
            ty = self.goal_pose.pose.position.y
            traj = self._make_trajectory(cx, cy, tx, ty)
            self.pub.publish(traj)
            if math.hypot(cx - tx, cy - ty) < self.arrival_tol:
                self.get_logger().info("Reached RViz2 Goal. Mission complete.")
                self.timer.cancel()
            return

    def _make_trajectory(self, sx, sy, tx, ty):
        traj = TrajectoryPoint()
        now = self.get_clock().now()
        traj.header.stamp = now.to_msg()
        traj.header.frame_id = "map"
        traj.poses = [
            self._make_pose(sx, sy),
            self._make_pose(tx, ty),
        ]
        traj.velocities = [
            self._make_twist(self.speed),
            self._make_twist(0.0),
        ]
        return traj

    def _make_pose(self, x, y, yaw=0.0):
        p = PoseStamped()
        h = Header()
        h.stamp = self.get_clock().now().to_msg()
        h.frame_id = "map"
        p.header = h
        p.pose.position.x = x
        p.pose.position.y = y
        q = quaternion_from_euler(0.0, 0.0, yaw)
        p.pose.orientation.x = q[0]
        p.pose.orientation.y = q[1]
        p.pose.orientation.z = q[2]
        p.pose.orientation.w = q[3]
        return p

    def _make_twist(self, lin_x):
        t = TwistStamped()
        h = Header()
        h.stamp = self.get_clock().now().to_msg()
        h.frame_id = "base_link"
        t.header = h
        t.twist.linear.x = lin_x
        return t


def main(args=None):
    rclpy.init(args=args)
    node = PathPlanner()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()