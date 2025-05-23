#!/usr/bin/env python3

##############################################
# Version: 1.0
# Date: 20/05/2025
# Author: Tarek Abdelmeguid
#
# Description:
#   This ROS2 node performs path planning for an autonomous vehicle
#   navigating a simplified city modeled as a graph of nodes and edges.
#
#   The vehicle follows a sequence of goals: picking up passengers at
#   designated pickup points and then proceeding to the school.
#
#   The node subscribes to:
#     - /odom topic to get the vehicle's current position.
#     - /emergency_state topic to monitor emergency conditions.
#
#   Behavior:
#     - Under normal conditions, the vehicle sequentially visits 
#       pickup1, pickup2, and finally the school.
#     - When an emergency state is detected (True), the vehicle
#       immediately reroutes to the hospital location, overriding 
#       the normal path.
#     - When the emergency clears (False), the vehicle resumes the
#       original route from its current position and current goal.
#
#   Path planning is done using the A* algorithm to find the optimal
#   path on the city graph between the current location and the active goal.
#
#   The planned path is published on the '/trajectory_point' topic as a
#   nav_msgs/Path message. This message contains the sequence of waypoints
#   the vehicle should follow, represented as PoseStamped messages in the 'map' frame.
#
# Usage:
#   Run this node within a ROS2 workspace after sourcing the environment.
#
# Dependencies:
#   - rclpy
#   - geometry_msgs
#   - nav_msgs
#   - std_msgs
#
##############################################


import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Path, Odometry
from std_msgs.msg import Bool
import math
import heapq

# Nodes: (x [m], y [m], node_id)
NODES = [
    (0.5, 0.6, 1), (1.5, 0.45, 2), (2.5, 0.45, 3), (3.55, 0.45, 4),
    (3.55, 1.5, 5), (3.4, 2.25, 6), (3.3, 3.5, 7), (3.4, 4.75, 8),
    (3.55, 5.5, 9), (3.55, 6.5, 10), (3.25, 7.5, 11), (2.5, 7.75, 12),
    (1.5, 7.75, 13), (0.5, 7.5, 14), (0.5, 6.5, 15), (0.5, 5.5, 16),
    (0.5, 4.75, 17), (0.5, 3.5, 18), (0.5, 2.25, 19), (0.5, 1.5, 20),
    (4.5, 0.45, 21), (5.5, 0.45, 22), (6.5, 0.45, 23), (7.25, 0.45, 24),
    (7.5, 1.5, 25), (7.25, 2.15, 26), (6.5, 2.15, 27), (5.5, 2.15, 28),
    (4.5, 2.15, 29), (2.5, 2.15, 30), (1.5, 2.25, 31), (2.5, 4.75, 32),
    (1.5, 4.75, 33)
]


# Edges: (from_id, to_id, cost)
EDGES = [
    (2, 1, 100), (3, 2, 100), (4, 3, 100), (4, 5, 100),
    (5, 6, 100), (6, 7, 100), (7, 8, 100), (8, 9, 100),
    (9, 10, 100), (10, 11, 100), (11, 12, 100), (12, 11, 100),
    (13, 12, 100), (14, 13, 100), (15, 14, 100), (16, 15, 100),
    (17, 16, 100), (18, 17, 100), (19, 18, 100), (20, 19, 100),
    (1, 20, 100), (21, 4, 100), (22, 21, 100), (23, 22, 100),
    (24, 23, 100), (25, 24, 100), (26, 25, 100), (27, 26, 100),
    (28, 27, 100), (29, 28, 100), (6, 29, 100), (30, 6, 100),
    (31, 30, 100), (19, 31, 100), (8, 32, 100), (32, 33, 100),
    (33, 17, 100), (17, 33, 100) 
]

# Special node IDs
SPECIAL_NODES = {
    'start': 22,
    'pickup1': 2,
    'pickup2': 28,
    'school': 33,
    'hospital': 11,
}

def heuristic(node_a, node_b):
    x1, y1, _ = node_a
    x2, y2, _ = node_b
    return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

def a_star_search(start_id, goal_id):
    graph = {}
    for frm, to, cost in EDGES:
        graph.setdefault(frm, []).append((to, cost))

    start_node = next(n for n in NODES if n[2] == start_id)
    goal_node = next(n for n in NODES if n[2] == goal_id)

    open_set = []
    heapq.heappush(open_set, (0, start_id))
    came_from = {}
    g_score = {node[2]: float('inf') for node in NODES}
    g_score[start_id] = 0
    f_score = {node[2]: float('inf') for node in NODES}
    f_score[start_id] = heuristic(start_node, goal_node)

    while open_set:
        current_f, current = heapq.heappop(open_set)
        if current == goal_id:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start_id)
            path.reverse()
            return path

        for neighbor, cost in graph.get(current, []):
            tentative_g = g_score[current] + cost
            if tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + heuristic(
                    next(n for n in NODES if n[2] == neighbor), goal_node)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))
    return []

def node_to_pose(node_id):
    node = next(n for n in NODES if n[2] == node_id)
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = rclpy.clock.Clock().now().to_msg()
    pose.pose.position.x = float(node[0])
    pose.pose.position.y = float(node[1])
    pose.pose.position.z = 0.0
    pose.pose.orientation.x = 0.0
    pose.pose.orientation.y = 0.0
    pose.pose.orientation.z = 0.0
    pose.pose.orientation.w = 1.0
    return pose

class PathPlanningNode(Node):
    def __init__(self):
        super().__init__('path_planning_node')

        self.subscription_odom = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        self.subscription_emergency = self.create_subscription(
            Bool,
            '/emergency_state',
            self.emergency_callback,
            10
        )

        self.publisher_path = self.create_publisher(Path, '/trajectory_point', 10)

        self.current_position = None
        self.emergency_state = False

        self.goals = [
            SPECIAL_NODES['pickup1'],
            SPECIAL_NODES['pickup2'],
            SPECIAL_NODES['school']
        ]

        self.current_goal_index = -1  # start with no goal selected

        self.get_logger().info("PathPlanningNode started")

    def odom_callback(self, msg):
        self.current_position = (msg.pose.pose.position.x, msg.pose.pose.position.y)
        # Only plan if no emergency and goal assigned
        if not self.emergency_state and self.current_goal_index >= 0:
            self.plan_path()

    def emergency_callback(self, msg):
        prev_emergency = self.emergency_state
        self.emergency_state = msg.data

        if self.emergency_state:
            self.get_logger().info("Emergency active: routing to hospital")
            self.plan_path()
        else:
            # On every false, move to next goal (if any)
            if self.current_goal_index < len(self.goals) - 1:
                self.current_goal_index += 1
                self.get_logger().info(f"Emergency cleared, advancing to next goal index: {self.current_goal_index}")
            else:
                self.get_logger().info("Emergency cleared, but no more goals to advance to.")

            self.plan_path()

    def plan_path(self):
        if self.current_position is None:
            return

        start_node = self.find_nearest_node(self.current_position)

        if self.emergency_state:
            goal_node = SPECIAL_NODES['hospital']
            goal_name = 'hospital'
        else:
            if self.current_goal_index < 0 or self.current_goal_index >= len(self.goals):
                self.get_logger().info("No active goal to plan path for.")
                return
            goal_node = self.goals[self.current_goal_index]
            # Determine goal name for logging:
            if goal_node == SPECIAL_NODES['pickup1']:
                goal_name = 'pickup1'
            elif goal_node == SPECIAL_NODES['pickup2']:
                goal_name = 'pickup2'
            elif goal_node == SPECIAL_NODES['school']:
                goal_name = 'school'
            else:
                goal_name = f'goal {goal_node}'

        path = a_star_search(start_node, goal_node)
        if not path:
            self.get_logger().error(f"No path found from {start_node} to {goal_node}")
            return

        self.get_logger().info(f"Path from current to {goal_name} is: " + " -> ".join(str(n) for n in path))
        self.publish_path(path)

    def publish_path(self, path):
        path_msg = Path()
        path_msg.header.stamp = self.get_clock().now().to_msg()
        path_msg.header.frame_id = 'map'
        path_msg.poses = [node_to_pose(node_id) for node_id in path]
        self.publisher_path.publish(path_msg)

    def find_nearest_node(self, position):
        x, y = position
        nearest_node = min(NODES, key=lambda n: (n[0] - x)**2 + (n[1] - y)**2)
        return nearest_node[2]

def main(args=None):
    rclpy.init(args=args)
    node = PathPlanningNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
