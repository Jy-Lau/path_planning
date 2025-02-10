import rclpy
from rclpy.node import Node
from std_msgs.msg import Int8, Header
from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped, TwistStamped
from custom_msg.msg import LaneInfo, TrajectoryPoint # Updated LaneInfo message type  # Import custom message

# Constants to represent behavior decisions
STOP = 0
GO = 1
OVERTAKE = 2
SLOW = 3
RE_PLAN = 4

class LocalPlanner(Node):
    def __init__(self):
        super().__init__('local_planner')

        # Subscriptions
        self.subscription_behavior = self.create_subscription(
            Int8, '/behavior_decision', self.behavior_callback, 10)  # Updated to Int8
        self.subscription_lane_info = self.create_subscription(
            LaneInfo, '/lane_info', self.lane_info_callback, 10)  # Updated to LaneInfo
        self.subscription_global_path = self.create_subscription(
            Path, '/global_path', self.global_path_callback, 10)

        # Publisher
        self.publisher_trajectory = self.create_publisher(TrajectoryPoint, '/trajectory_point', 10)
        self.get_logger().info("Local Planner Node Started")

        # Internal state variables
        self.behavior_decision = GO
        self.lane_info = None
        self.global_path = None

    def behavior_callback(self, msg):
        self.behavior_decision = msg.data
        self.plan_trajectory()

    def lane_info_callback(self, msg):
        self.lane_info = msg  # Updated to use LaneInfo message type
        self.plan_trajectory()

    def global_path_callback(self, msg):
        self.global_path = msg
        self.plan_trajectory()

    def plan_trajectory(self):
        if self.lane_info is None or self.global_path is None:
            return  # Ensure we have both lane info and global path

        trajectory = TrajectoryPoint()
        trajectory.header = Header()
        trajectory.header.stamp = self.get_clock().now().to_msg()
        trajectory.header.frame_id = "map"
        
        if self.behavior_decision == STOP:
            self.get_logger().info("Local Planner: Stopping Trajectory Generation")
            self.publish_empty_trajectory()
        elif self.behavior_decision == OVERTAKE:
            self.get_logger().info("Local Planner: Overtaking Maneuver")
            self.create_overtake_trajectory(trajectory)
        else:
            self.get_logger().info("Local Planner: Generating Trajectory with Lane Info and Global Path")
            self.create_local_trajectory(trajectory)

        self.publisher_trajectory.publish(trajectory)

    def create_local_trajectory(self, trajectory):
        for i, global_pose in enumerate(self.global_path.poses):
            pose_stamped = PoseStamped()
            pose_stamped.header = trajectory.header
            pose_stamped.pose = global_pose.pose

            twist_stamped = TwistStamped()
            twist_stamped.header = trajectory.header
            twist_stamped.twist.linear.x = 2.0  # Example velocity, adjust accordingly

            if not self.lane_info:  # If not aligned with the road
                self.get_logger().info("Local Planner: Misaligned with road. Adjusting trajectory...")
                pose_stamped.pose.position.x += 0.5
                pose_stamped.pose.position.y += 0.5

            trajectory.poses.append(pose_stamped)
            trajectory.velocities.append(twist_stamped)

    def create_overtake_trajectory(self, trajectory):
        self.get_logger().info("Local Planner: Generating Overtake Trajectory")
        for i, global_pose in enumerate(self.global_path.poses):
            pose_stamped = PoseStamped()
            pose_stamped.header = trajectory.header
            pose_stamped.pose = global_pose.pose
            pose_stamped.pose.position.x += 1.0  # Simulating lane change

            twist_stamped = TwistStamped()
            twist_stamped.header = trajectory.header
            twist_stamped.twist.linear.x = 3.0  # Higher speed for overtaking

            trajectory.poses.append(pose_stamped)
            trajectory.velocities.append(twist_stamped)

    def publish_empty_trajectory(self):
        empty_trajectory = TrajectoryPoint()
        empty_trajectory.header.stamp = self.get_clock().now().to_msg()
        empty_trajectory.header.frame_id = "map"
        self.publisher_trajectory.publish(empty_trajectory)


def main(args=None):
    rclpy.init(args=args)
    node = LocalPlanner()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
