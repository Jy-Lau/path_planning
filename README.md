Here is your updated `README.md` tailored for your **Path Planning** package, matching the exact format you provided for the "Local Planning" package:

---

### 📄 Updated `README.md` for `path_planning`

```markdown
# Path Planning
ROS2 Path Planning package for Autonomous Vehicle Navigation by Team Blaze.

## Main Contributor
[Abhijith Balakrishnan](https://git.hs-coburg.de/AbhijithB)

## Overview
This package facilitates **goal-based and emergency path planning** for autonomous vehicles by generating real-time trajectories based on current odometry and predefined or dynamic goals. It adapts to the environment by rerouting during emergencies and publishes smooth, safe trajectory points for the vehicle controller. The module visualizes planned paths in RViz and ensures stop behavior upon reaching the target.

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

---

Let me know if you’d like me to:
- Save this to a `README.md` file in your repo
- Add a second section for controller/launch testing
- Convert it to PDF for documentation or submission

You're now set with a professional, ADM4-ready documentation! 💯