# Path Planning
ROS2 Path Planning package for Autonomous Vehicle Navigation by Team Blaze.

## Main Contributor
[Abhijith Balakrishnan](https://git.hs-coburg.de/AbhijithB)

## Overview

This ROS 2 package provides a robust and flexible **local path planning module** tailored for autonomous ground vehicles. It is responsible for computing and publishing **real-time trajectories** from the vehicle’s current pose to a target goal. The system supports both **standard goal-following behavior** and **emergency rerouting**, ensuring safe and efficient navigation in both normal and critical scenarios.

The core logic is implemented in the `path_planner` node, which subscribes to current localization data (`/odom`) and outputs a structured `TrajectoryPoint` message that guides the vehicle along a smooth and dynamically computed path. A fixed target goal can be configured internally, while the node also supports dynamic goal reception through the `/goal_pose` topic (optional) or emergency triggers via the `/reroute_request` topic.

Key features include:

- ✅ **Goal-Based Planning:** Computes a direct, real-time trajectory to a predefined or dynamically received goal using straight-line interpolation.
- ⚠️ **Emergency Rerouting:** On receiving a trigger message (e.g., `emergency_reroute`), the system overrides the current path and redirects the vehicle to a designated emergency location such as a hospital.
- 🛑 **Goal Arrival Logic:** Upon reaching the destination within a configurable tolerance (`arrival_tol`), the node publishes a stop trajectory (0 velocity), ensuring safe halting of the vehicle.
- 🎯 **Marker-Based Visualization:** Visual feedback via the `/trajectory_marker` topic allows live visualization of planned paths in RViz for debugging and demonstration.
- ⚙️ **Configurable Parameters:** Vehicle speed, goal tolerance, and emergency reroute coordinates are exposed as tunable parameters.
- 🔄 **Continuous Feedback Loop:** The planner operates at 30 Hz, continuously adjusting the trajectory in response to updated odometry.

This package is designed to serve as a modular component in larger autonomous vehicle systems and is compliant with structured **unit and integration testing** workflows. It aligns with the **ADM4 - Validation Methods I** assignment by providing traceable test cases, automated verification, and detailed code coverage analysis.

## Table of Contents
- [Architecture Diagram](#architecture-diagram)
- [Nodes](#nodes)
- [Installation](#installation)
- [Usage](#usage)
- [Testing](#testing)
- [License](#license)

## Architecture Diagram
```mermaid
graph LR
    odom_input["/odom"]
    reroute_input["/reroute_request"]
    path_planner["path_planner"]
    trajectory_output["/trajectory_point"]
    path_marker["/trajectory_marker"]

    odom_input --> path_planner
    reroute_input --> path_planner

    path_planner --> trajectory_output
    path_planner --> path_marker
```

## Nodes

### Node: `path_planner`
This node generates a **goal-directed local trajectory**, responds to emergency reroute commands, and visualizes the path.

#### Topics

| **Topic Name**                 | **Input/Output** | **Type**                        | **Description**                                                  |
|--------------------------------|------------------|----------------------------------|------------------------------------------------------------------|
| `/odom`                        | Input            | `nav_msgs/msg/Odometry`          | Robot's current position and orientation.                        |
| `/reroute_request`            | Input            | `std_msgs/msg/String`            | Emergency reroute trigger.                                       |
| `/trajectory_point`           | Output           | `custom_msg/msg/TrajectoryPoint` | Publishes the planned trajectory.                                |
| `/planned_path`               | Output           | `nav_msgs/msg/Path`              | Publishes full path as ROS path message.                         |
| `/trajectory_marker`          | Output           | `visualization_msgs/msg/Marker`  | Publishes marker line for visualization in RViz.                 |

#### Parameters

| **Parameter Name**  | **Type**  | **Default Value** | **Description**                           |
|---------------------|-----------|-------------------|-------------------------------------------|
| `arrival_tol`       | `float`   | `0.1`             | Tolerance for considering goal as reached |
| `speed`             | `float`   | `0.6`             | Linear speed used in trajectory           |
| `hospital_x/y`      | `float`   | `10.0, -5.0`      | Emergency reroute goal coordinates        |

## Installation

1. Clone the repository:
```bash
git clone https://git.hs-coburg.de/TEAM_BLAZE/path_planning.git
```

2. Build the package:
```bash
colcon build --packages-select path_planning
```

3. Source the workspace:
```bash
source install/setup.bash
```

## Usage

### Launching the Node
To start the **Path Planning** node and publish the local trajectory:
```bash
ros2 run path_planning path_planner
```

### Sending an Emergency Reroute Trigger
```bash
ros2 topic pub /reroute_request std_msgs/msg/String "data: 'emergency_reroute'"
```

## Implementation Details

The `path_planner` node follows these steps:

1. **Initialize with a fixed goal**
2. **Subscribe to `/odom` and wait for localization**
3. **Publish trajectory to the goal**
4. **If `/reroute_request` = "emergency_reroute" → reroute to hospital**
5. **Stop trajectory when within `arrival_tol` of goal**

## Testing

### Unit and Integration Tests

```bash
colcon test --packages-select path_planning
```

### Additional Manual Testing

Simulate odometry input:
```bash
ros2 topic pub /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: 6.0, y: 0.67}}}}"
```

Trigger reroute:
```bash
ros2 topic pub /reroute_request std_msgs/msg/String "data: 'emergency_reroute'"
```

## License

This project is licensed under the **Apache 2.0 License** – see the [LICENSE](LICENSE) file for details.
```

