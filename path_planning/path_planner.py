#!/usr/bin/env python3

import math
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from custom_msg.msg import TrajectoryPoint
from geometry_msgs.msg import PoseStamped, TwistStamped, Point
from std_msgs.msg import Header
from tf_transformations import quaternion_from_euler
from nav_msgs.msg import Odometry, Path
from visualization_msgs.msg import Marker

class PathPlanner(Node):
    def __init__(self):
        super().__init__('path_planner')

        # Publishers
        self.pub_traj = self.create_publisher(TrajectoryPoint, '/trajectory_point', 10)
        self.pub_path = self.create_publisher(Path, '/planned_path', 10)
        self.pub_traj_marker = self.create_publisher(Marker, '/trajectory_marker', 10)

        # Subscribers
        self.create_subscription(Odometry, '/odom', self.odom_cb, 10)
        self.create_subscription(String, '/reroute_request', self.reroute_cb, 10)
        # self.create_subscription(PoseStamped, '/goal_pose', self.goal_cb, 10)

        # Timer loop
        self.timer = self.create_timer(1.0 / 30.0, self.loop)

        # State
        self.cur_pos = None
        self.cur_orientation = None
        
        goal = PoseStamped()
        goal.header = Header()
        goal.header.stamp = rclpy.time.Time().to_msg()
        goal.header.frame_id = "map"

        goal.pose.position.x = 7.068747198471686
        goal.pose.position.y = 0.6728632596524502
        goal.pose.position.z = 0.0

        # Convert yaw to quaternion
        goal.pose.orientation.x = -0.04359836131334305
        goal.pose.orientation.y = 0.01556308101862669
        goal.pose.orientation.z = 0.04062362015247345
        goal.pose.orientation.w = 0.998101532459259
        self.goal_pose = goal
        self.start_pos = None
        self.waypoints = []
        self.wp_index = 0
        self.emergency_reroute = False

        # Params
        self.arrival_tol = 0.1
        self.speed = 0.6
        self.hospital_x = 10.0
        self.hospital_y = -5.0

        self.get_logger().info("✅ PathPlanner ready.")

    def odom_cb(self, msg: Odometry):
        self.cur_pos = msg.pose.pose.position
        self.cur_orientation = msg.pose.pose.orientation
        if self.start_pos is None:
            self.start_pos = self.cur_pos
            self.get_logger().info(f"📍 Localization acquired at x={self.cur_pos.x:.2f}, y={self.cur_pos.y:.2f}")

    def reroute_cb(self, msg: String):
        if msg.data == 'emergency_reroute':
            self.emergency_reroute = True
            self.get_logger().warn("⚠️ Emergency reroute to hospital initiated.")

    def goal_cb(self, msg: PoseStamped):
        self.goal_pose = msg
        self.waypoints = []
        self.wp_index = 0
        self.get_logger().info(f"🎯 New goal received: x={msg.pose.position.x:.2f}, y={msg.pose.position.y:.2f}")

    def loop(self):
        if self.cur_pos is None:
            return

        cx, cy = self.cur_pos.x, self.cur_pos.y

        if self.emergency_reroute:
            traj = self._make_trajectory(cx, cy, self.hospital_x, self.hospital_y)
            self.pub_traj.publish(traj)
            self._publish_path_marker(traj)
            return

        if self.goal_pose:
            tx = self.goal_pose.pose.position.x
            ty = self.goal_pose.pose.position.y

            # Check if already at goal
            if math.hypot(cx - tx, cy - ty) < self.arrival_tol:
                self.get_logger().info("✅ Reached RViz2 Goal. Stopping trajectory.")
                
                # Send a zero-velocity trajectory (1 pose, 0 speed)
                traj = TrajectoryPoint()
                traj.header.stamp = self.get_clock().now().to_msg()
                traj.header.frame_id = "map"
                pose = self._make_pose(cx, cy)
                traj.poses = [pose]
                traj.velocities = [self._make_twist(0.0)]
                self.pub_traj.publish(traj)
                self.goal_pose = None
                return

            # Otherwise publish active path
            traj = self._make_trajectory(cx, cy, tx, ty)
            self.pub_traj.publish(traj)
            self._publish_path_marker(traj)
            return

    def _make_trajectory(self, sx, sy, tx, ty, num_points=1):
        traj = TrajectoryPoint()
        path_msg = Path()

        now = self.get_clock().now().to_msg()
        traj.header.stamp = now
        traj.header.frame_id = "map"

        path_msg.header.stamp = now
        path_msg.header.frame_id = "map"

        traj.poses = []
        traj.velocities = []
        path_msg.poses = []

        p = PoseStamped()
        h = Header()
        h.stamp = self.get_clock().now().to_msg()
        h.frame_id = "map"
        p.header = h
        p.pose.position.x = tx
        p.pose.position.y = ty
        traj.poses.append(p)
        path_msg.poses.append(p)
        traj.velocities.append(self._make_twist(self.speed))
        self.pub_path.publish(path_msg)
        return traj

    def _make_pose(self, x, y, sx=None, sy=None):
        p = PoseStamped()
        h = Header()
        h.stamp = self.get_clock().now().to_msg()
        h.frame_id = "map"
        p.header = h
        p.pose.position.x = x
        p.pose.position.y = y

        if sx is not None and sy is not None:
            dx = x - sx
            dy = y - sy
            yaw = math.atan2(dy, dx)
        else:
            yaw = 0.0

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

    def _publish_path_marker(self, traj):
        marker = Marker()
        marker.header.frame_id = "map"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "trajectory"
        marker.id = 0
        marker.type = Marker.LINE_STRIP
        marker.action = Marker.ADD
        marker.scale.x = 0.05
        marker.color.r = 0.0
        marker.color.g = 0.5
        marker.color.b = 1.0
        marker.color.a = 1.0

        for pose in traj.poses:
            pt = Point()
            pt.x = pose.pose.position.x
            pt.y = pose.pose.position.y
            pt.z = 0.0
            marker.points.append(pt)

        self.pub_traj_marker.publish(marker)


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