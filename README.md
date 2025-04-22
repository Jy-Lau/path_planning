# Path Planning
ROS2 Path Planning package for Autonomous Vehicle Navigation by Team Blaze.

## Main Contributor
[Abhijith Balakrishnan](https://git.hs-coburg.de/AbhijithB)

## Overview

This ROS 2 package provides a robust and flexible **path planning** tailored for autonomous ground vehicles. It is responsible for computing and publishing **real-time trajectories** from the vehicle’s current pose to a target goal. The system supports both **standard goal-following behavior** and **emergency rerouting**, ensuring safe and efficient navigation in both normal and critical scenarios.

The core logic is implemented in the `path_planner` node, which subscribes to current localization data (`/odom`) and outputs a structured `TrajectoryPoint` message that guides the vehicle along a smooth and dynamically computed path. A fixed target goal can be configured internally, while the node also supports dynamic goal reception through the `/goal_pose` topic (optional) or emergency triggers via the `/reroute_request` topic.

Key features include:

- ✅ **Goal-Based Planning:** Computes a direct, real-time trajectory to a predefined or dynamically received goal using straight-line interpolation.
- ⚠️ **Emergency Rerouting:** On receiving a trigger message (e.g., `emergency_reroute`), the system overrides the current path and redirects the vehicle to a designated emergency location such as a hospital.
- 🛑 **Goal Arrival Logic:** Upon reaching the destination within a configurable tolerance (`arrival_tol`), the node publishes a stop trajectory (0 velocity), ensuring safe halting of the vehicle.
- 🎯 **Marker-Based Visualization:** Visual feedback via the `/trajectory_marker` topic allows live visualization of planned paths in RViz for debugging and demonstration.
- ⚙️ **Configurable Parameters:** Vehicle speed, goal tolerance, and emergency reroute coordinates are exposed as tunable parameters.
- 🔄 **Continuous Feedback Loop:** The planner operates at 30 Hz, continuously adjusting the trajectory in response to updated odometry.


## Package: `path_planning`

### Node: `path_planner`

The `PathPlanner` node performs:

- Goal-based trajectory generation
- Emergency reroute handling
- Trajectory publishing for control
- Marker publishing for visualization in RViz

---

## Topics

| Topic                | Type                                 | Role                                  |
|----------------------|--------------------------------------|---------------------------------------|
| `/odom`              | `nav_msgs/msg/Odometry`              | Subscribes to current robot pose      |
| `/goal_pose`         | `geometry_msgs/msg/PoseStamped`      | Subscribes to desired goal pose       |
| `/trajectory_point`  | `custom_msg/msg/TrajectoryPoint`     | Publishes trajectory points to controller |
| `/trajectory_marker` | `visualization_msgs/msg/Marker`      | Publishes goal marker in RViz         |
| `/reroute_request`   | `std_srvs/srv/SetBool`               | Service for emergency reroute toggle  |

---

## Algorithm

### 1. Waypoint Generation (Linear Interpolation)

- **Objective**: Generate a set of `N` (default 3) intermediate waypoints on the straight line from the current robot position \((c_x, c_y)\) to the goal \((g_x, g_y)\).  
- **Method**: For each `i` in `1..N`, compute the parameter

  ```text
  t = i / N
  x = c_x + t * (g_x - c_x)
  y = c_y + t * (g_y - c_y)
  ```

- **Heading**: Compute a constant yaw angle toward the goal:

  ```text
  yaw = atan2(g_y - c_y, g_x - c_x)
  ```

- **Quaternion Conversion**: Convert `(roll=0, pitch=0, yaw)` into a quaternion via `quaternion_from_euler` to set the pose orientation.

### 2. Path Smoothing (Moving Average Filter)

- **Objective**: Reduce sudden changes in direction for a smoother trajectory.  
- **Method**: For each waypoint index `i`, define a window of size `w` (default 2) on either side:

  ```python
  start = max(0, i - w)
  end   = min(len(poses), i + w + 1)
  avg_x = sum(p.pose.position.x for p in poses[start:end]) / (end - start)
  avg_y = sum(p.pose.position.y for p in poses[start:end]) / (end - start)
  ```

- **Result**: Replace each original waypoint with the averaged coordinates `(avg_x, avg_y)`, keeping its original quaternion orientation.

### 3. Velocity Assignment and Arrival Handling

- **Speed profile**: Assign a base speed (default 0.4 m/s) to the first waypoint, then decrement by 0.1 m/s per subsequent waypoint.  
- **Arrival tolerance**: If the robot is within `arrival_tol` (default 0.3 m) of the goal, set all waypoint speeds to zero and deactivate the goal.

---

## Goal Logic

- **Predefined goal**: Set via `/goal_pose` topic or overridden to a fixed hospital location `(3.0, 7.0)` when emergency reroute is enabled.
- **Arrival**: When within `arrival_tol`, a final zero‑speed trajectory is published.

---

## Emergency Reroute

- **Trigger**: Call the `/reroute_request` service (`std_srvs/SetBool`) with `data: true` or `false`.
- **Behavior**: If `true`, the goal changes immediately to the hospital coordinates.

---

## Algorithm

The path planner generates a short sequence of waypoints along the straight line from current position to goal, applies smoothing, and assigns velocities as follows:

1. **Linear interpolation**
   - Define current position \((c_x, c_y)\) and goal \((g_x, g_y)\).  
   - Choose `num_points` segments (default 3).  
   - For each index \(i=1\dots num_points\):
     \[
       t = i / num\_points
       \quad
       x = c_x + t (g_x - c_x)
       \quad
       y = c_y + t (g_y - c_y)
     \]
   - Results in evenly spaced waypoints along the straight-line.

2. **Heading computation**
   - Compute constant yaw to face the goal:
     \[
       \psi = \operatorname{atan2}(g_y - c_y,\; g_x - c_x)
     \]

3. **Quaternion conversion**
   - Convert Euler angles \((0,0,\psi)\) to quaternion \((x,y,z,w)\) via `quaternion_from_euler`.
   - Ensures proper orientation in ROS coordinate frames.

4. **Smoothing (moving average)**
   - Apply a windowed average of size `window_size` around each waypoint:
     \[
       x'_i = \frac{1}{|W|} \sum_{j\in W} x_j
       \quad
       y'_i = \frac{1}{|W|} \sum_{j\in W} y_j
     \]
     where \(W = [i - w,\dots,i + w]\) with boundary checks.
   - Reduces kinks and creates a smoother trajectory.

5. **Velocity assignment**
   - If distance to goal &lt; `arrival_tol`, set speed = 0.  
   - Otherwise, start at `speed` (0.4 m/s) and decrement by 0.1 m/s for each subsequent waypoint.

All waypoints and their corresponding velocities are published in a `TrajectoryPoint` message. A visualization marker at the final goal is also published for RViz.

---

## Testing and Coverage

All unit and integration tests are in [`test/`](./test). Coverage reports (via `pytest-cov`) are in `test/coverage_report`.

---

## Usage

### Launch the node

```bash
ros2 run path_planning path_planner
```

### Publish emergency reroute request

```bash
ros2 topic pub /reroute_request std_msgs/String "data: 'emergency_reroute'"
```

---


## Dependencies

- `rclpy`
- `tf_transformations`
- `custom_msg` package (for `TrajectoryPoint`)
- Standard ROS 2 message and service types

---

## Package Structure

```
path_planning/
├── launch/
├── path_planning/
│   └── path_planner.py
├── test/
│   ├── test_path_planner_with_launch.py
│   └── test_unit_path_planner.py
├── package.xml
├── setup.py
└── README.md
```

## Author

Abhijith Balakrishnan\
Coburg University of Applied Sciences

