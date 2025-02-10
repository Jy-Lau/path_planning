# Local Planning
ROS2 Local Planning package for Autonomous Vehicle Navigation by Team Blaze.

## Main Contributor
[Abhijith Balakrishnan](https://git.hs-coburg.de/AbhijithB)

## Overview
This package facilitates **local path planning** for autonomous vehicles by generating precise real-time trajectories that align with the tactical decisions provided by the Behavior Planning module. It dynamically integrates inputs from **behavior decision making, lane information, and the global path**, adapting to the environment in real-time to ensure safe and accurate vehicle movements. The planner adjusts the vehicle's trajectory based on traffic conditions and obstacles, enabling smooth navigation in complex scenarios 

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
    behavior_decision_input["/behavior_decision"]
    lane_info_input["/lane_info"]
    global_path_input["/global_path"]
    local_planner["local_planner"]
    trajectory_output["/trajectory_path"]

    behavior_decision_input --> local_planner
    lane_info_input --> local_planner
    global_path_input --> local_planner
    
    local_planner --> trajectory_output
```

## Nodes

### Node: `local_planner`
This node generates a **local trajectory** based on behavior decisions, lane information, and the global path.

#### Topics

| **Topic Name**                 | **Input/Output** | **Type**                   | **Description**                                                 |
|--------------------------------|------------------|----------------------------|-----------------------------------------------------------------|
| `/behavior_decision`           | Input            | `std_msgs/Int8`            | Receives behavior decisions: **STOP, GO, OVERTAKE, SLOW, RE_PLAN**. |
| `/lane_info`                   | Input            | `custom_msg/LaneInfo`      | Receives lane information, including alignment status.          |
| `/global_path`                 | Input            | `nav_msgs/Path`            | Receives the planned **global path** from the global planner.   |
| `/trajectory_point`             | Output           | `custom_msg/TrajectoryPoint` | Publishes the **local trajectory** for navigation.             |

#### Parameters (Runtime-Adjustable)

| **Parameter Name**                | **Type**         | **Default Value** | **Description**                                         |
|-----------------------------------|------------------|-------------------|---------------------------------------------------------|
| `lane_adjustment_x`               | `float64`        | `0.5`             | X-axis shift if misaligned with the lane.               |
| `lane_adjustment_y`               | `float64`        | `0.5`             | Y-axis shift if misaligned with the lane.               |
| `overtake_shift_x`                | `float64`        | `1.0`             | X-axis shift for overtaking maneuver.                   |
| `overtake_shift_y`                | `float64`        | `0.0`             | Y-axis shift for overtaking maneuver.                   |

## Installation

1. Clone the repository:
```bash
git clone https://git.hs-coburg.de/TEAM_BLAZE/local_planning.git
```

2. Build the package:
```bash
colcon build --packages-select local_planning
```

3. Source the workspace:
```bash
source install/setup.bash
```

## Usage

### Launching the Nodes
To launch the **Local Planning** node and start publishing the local trajectory, run the following command:
```bash
ros2 launch local_planning local_planning.launch.py
```

## Implementation Details

The `local_planner` node follows these key steps:

1. **Subscribe to Topics:** Receives behavior decisions, lane information, and global path.
2. **Process Data:** Uses received inputs to generate a trajectory.
3. **Generate Trajectory:**
   - If STOP is received, an empty trajectory is published.
   - If OVERTAKE is received, a shifted trajectory is created for overtaking.
   - Otherwise, a normal trajectory is planned using lane information and the global path.
4. **Publish Trajectory:** Sends the generated trajectory to `/trajectory_path`.

## Testing

### Unit Tests
To run the unit tests for this package, use the following command:
```bash
colcon test --packages-select local_planning
```

### Integration Testing with Dummy Data
For testing with dummy data, publish test messages to the subscribed topics using ROS2 CLI:

#### 1. Simulating Behavior Decision Input
```bash
ros2 topic pub /behavior_decision std_msgs/msg/Int8 "{data: 1}"
```

#### 2. Simulating Lane Information Input
```bash
ros2 topic pub /lane_info custom_msg/msg/LaneInfo "{lane_id: 2, alignment_status: true}"
```

#### 3. Simulating Global Path Input
```bash
ros2 topic pub /global_path nav_msgs/msg/Path "{}"  # Fill with sample path data
```

## License

This project is licensed under the **Apache 2.0 License** - see the [LICENSE](LICENSE) file for details.

