import rclpy
from rclpy.node import Node
from std_msgs.msg import Int8  # Use Int8 for behavior decisions
from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped
from custom_msgs.msg import LaneInfo  # Updated LaneInfo message type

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
        self.publisher_path = self.create_publisher(Path, '/path', 10)
        self.get_logger().info("Local Planner Node Started")

        # Internal state variables
        self.behavior_decision = GO
        self.lane_info = None
        self.global_path = None

    def behavior_callback(self, msg):
        self.behavior_decision = msg.data
        self.plan_path()

    def lane_info_callback(self, msg):
        self.lane_info = msg  # Updated to use LaneInfo message type
        self.plan_path()

    def global_path_callback(self, msg):
        self.global_path = msg
        self.plan_path()

    def plan_path(self):
        if self.lane_info is None or self.global_path is None:
            return  # Ensure we have both lane info and global path

        path = Path()
        path.header.stamp = self.get_clock().now().to_msg()
        path.header.frame_id = "map"

        if self.behavior_decision == STOP:
            self.get_logger().info("Local Planner: Stopping Path Generation")
            self.publish_empty_path()  # Stop path generation
        elif self.behavior_decision == OVERTAKE:
            self.get_logger().info("Local Planner: Overtaking Maneuver")
            self.create_overtake_path(path)  # New path generation for overtaking
        else:
            self.get_logger().info("Local Planner: Generating Path with Lane Info and Global Path")
            self.create_local_path(path)

        self.publisher_path.publish(path)

    def create_local_path(self, path):
        for i, global_pose in enumerate(self.global_path.poses):
            waypoint = PoseStamped()
            waypoint.header = path.header
            waypoint.pose = global_pose.pose

            if not self.lane_info:  # If not aligned with the road
                self.get_logger().info("Local Planner: Misaligned with road. Adjusting path...")
                waypoint.pose.position.x += 0.5
                waypoint.pose.position.y += 0.5

            path.poses.append(waypoint)

    def create_overtake_path(self, path):
        # New logic for overtaking maneuver (e.g., move to adjacent lane if possible)
        self.get_logger().info("Local Planner: Generating Overtake Path")
        for i, global_pose in enumerate(self.global_path.poses):
            waypoint = PoseStamped()
            waypoint.header = path.header
            waypoint.pose = global_pose.pose

            # Placeholder: Shift path to the side to simulate overtaking
            waypoint.pose.position.x += 1.0  # Example: move to the right (adjust based on your requirements)
            waypoint.pose.position.y += 0.0  # Keep the same y-coordinate for simplicity

            path.poses.append(waypoint)

    def publish_empty_path(self):
        empty_path = Path()
        empty_path.header.stamp = self.get_clock().now().to_msg()
        empty_path.header.frame_id = "map"
        self.publisher_path.publish(empty_path)

def main(args=None):
    rclpy.init(args=args)
    node = LocalPlanner()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
