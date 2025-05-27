# Path Planning
ROS2 Path Planning package for Autonomous Vehicle Navigation by Team Blaze.


## Main Contributor
[Tarek Abdelmeguid](https://git.hs-coburg.de/Tarek_Abdelmeguid)

## Component Description

Component PathPlanner is responsible for generating a smooth, straight-line trajectory from the robot's current position to a predefined goal. It subscribes to odometry data (/odom) for localization and receives goal poses (/goal_pose) either from RViz or command-line input. The component outputs a TrajectoryPoint message containing intermediate waypoints and their corresponding velocities on the /trajectory_point topic. Additionally, it publishes a red marker at the goal location on /trajectory_marker for visualization in RViz. It provides a SetBool service on /reroute_request to enable or disable emergency rerouting to a fixed hospital location (0.4, 6.8). The component is currently tested in isolation, without integration with a high-level planner.

Key features include:

- ✅ **Goal-Based Planning:** Computes a direct, real-time trajectory to a predefined or dynamically received goal using straight-line interpolation.
- ⚠️ **Emergency Rerouting:** On receiving a trigger message (e.g., `emergency_reroute`), the system overrides the current path and redirects the vehicle to a designated emergency location such as a hospital.
- 🛑 **Goal Arrival Logic:** Upon reaching the destination within a configurable tolerance (`arrival_tol`), the node publishes a stop trajectory (0 velocity), ensuring safe halting of the vehicle.
- 🎯 **Marker-Based Visualization:** Visual feedback via the `/trajectory_marker` topic allows live visualization of planned paths in RViz for debugging and demonstration.
- ⚙️ **Configurable Parameters:** Vehicle speed, goal tolerance, and emergency reroute coordinates are exposed as tunable parameters.
- 🔄 **Continuous Feedback Loop:** The planner operates at 30 Hz, continuously adjusting the trajectory in response to updated odometry.

---

## 🔓 User Story 1.1

> 1.1)As a Path Planning component, I want to generate routes based on the vehicle’s state—normal or emergency—so the ego-vehicle can follow a smooth path or safely reroute to the hospital when needed.

### Acceptance Criteria

1.1.1 )The Path Planning component shall define a directed graph with (x, y) nodes and weighted edges, covering all driving scenarios in the model city.
 1.1.2 ) The Path Planning component shall subscribe to the /odom topic to receive the vehicle’s position and orientation.
 1.1.3 ) The Path Planning component shall subscribe to the /emergency_state topic to determine whether the vehicle is in normal or emergency mode.

1.1.4) If /emergency_state is true, the component shall immediately plan a path from the current location to the hospital.

1.1.5)If /emergency_state is false, the Path Planning component shall plan to the next goal at each step — first pickup, then second pickup, then school — advancing on each false condition.
 1.1.6)The Path Planning component shall use the A* algorithm to compute the optimal path between nodes.
 
1.1.7)The component shall publish the planned path as a list of PathStage messages to the /path_stage topic, Each PathStage shall include:
Position (x, y) ,
is_final_stage (if True : final , false>waiting)
---

## Package: `path_planning`

### Node: `path_planning_node`

The `PathPlanning_node` node performs:

- Goal-based trajectory generation
- Emergency reroute handling
- Trajectory publishing for control
- Marker publishing for visualization in RViz

---

##  Topics and Services

| Name                | Type                                | Description                           |
|---------------------|-------------------------------------|---------------------------------------|
| `/odom`             | `nav_msgs/msg/Odometry`             | Current robot position                | 
| `/path_stage`      | `custom_msg/msg/PathStage`    | Trajectory sent to controller         |
       |
| `/emergency_state`  | `std_srvs/srv/SetBool`              | Enable emergency rerouting            |

---
---

## Images


![alt text](path_planning/rqt_graph.png)
                    *ROS 2 graph visualization via rqt_graph*





![alt text](path_planning/Trajectory_visualization_RViz.png)
            *Trajectory visualization using a red sphere marker in RViz*
            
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
## Example Goal Command

```bash
ros2 topic pub /goal_pose geometry_msgs/PoseStamped "{
  header: {
    frame_id: 'map'
  },
  pose: {
    position: {x: 7.2, y: 0.6, z: 0.0},
    orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}
  }
}" --once
```

---

## Installation

```bash
git clone https://git.hs-coburg.de/TEAM_BLAZE/control.git
cd control
sudo apt install python3-vcstool
vcs import --recursive < dependencies.repos
colcon build
source install/setup.bash
```

---

## Launching the Node

```bash
ros2 run path_planning path_planner
```

To launch all related components:

```bash
ros2 launch control control.launch.py
```

---

## Testing

### Unit Tests

Install required tools:
```bash
pip3 install pytest pytest-cov
```

Run tests:
```bash
python3 -m pytest path_planning/test/test_path_planner.py
```

Generate coverage:
```bash
python3 -m pytest --cov=path_planning.path_planner \
  --cov-report=term \
  --cov-report=html:path_planning/test/coverage_html \
  --cov-report=term-missing path_planning/test/test_path_planner.py
```

### View HTML Coverage Report
> Note: Gitea does not support in-browser rendering of standalone HTML. To view the report:
> - Clone the repository or download the `coverage_html` folder
> - Open `index.html` in any local web browser

---

## 🔗 Reference

- Sensors 2018, *Path Smoothing Techniques in Robot Navigation*.
  DOI: [10.3390/s18093170](https://doi.org/10.3390/s18093170)

---

## Author

**Abhijith Balakrishnan**  
Coburg University of Applied Sciences

---
