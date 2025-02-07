Here is the updated `README.md` based on the changes in the code:

---

# Local Planning
ROS2 Local Planning package for Autonomous Vehicle Navigation by Team Blaze.

## Main Contributor
[Abhijith Balakrishnan](https://git.hs-coburg.de/AbhijithB)

## Overview
This package facilitates **local path planning** for autonomous vehicles by integrating inputs from **behavior decision making, lane information, and the global path**. It adjusts the vehicle's path dynamically based on traffic conditions and obstacles.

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
    path_output["/path"]

    behavior_decision_input --> local_planner
    lane_info_input --> local_planner
    global_path_input --> local_planner
    
    local_planner --> path_output
```

## Nodes

### Node: `local_planner`
This node generates a **local path** based on behavior decisions, lane information, and the global path.

#### Topics

| **Topic Name**                | **Input/Output** | **Type**                 | **Description**                                                     |
|--------------------------------|------------------|--------------------------|---------------------------------------------------------------------|
| `/behavior_decision`           | Input            | `std_msgs/Int8`          | Receives behavior decisions: **STOP, GO, OVERTAKE, SLOW, RE_PLAN**. |
| `/lane_info`                   | Input            | `custom_msgs/LaneInfo`   | Receives lane information, including alignment status.              |
| `/global_path`                 | Input            | `nav_msgs/Path`          | Receives the planned **global path** from the global planner.       |
| `/path`                        | Output           | `nav_msgs/Path`          | Publishes the **local path** for the vehicle's navigation.          |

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
To launch the **Local Planning** node and start publishing the local path, run the following command:
```bash
ros2 launch local_planning local_planning.launch.py
```

---

## Testing

### Unit Tests
To run the unit tests for this package, use the following command:
```bash
colcon test --packages-select local_planning
```

## License

This project is licensed under the **Apache 2.0 License** - see the [LICENSE](LICENSE) file for details.

--- 

The changes reflect the updated message type for the `/lane_info` topic (`LaneInfo` instead of `Bool`) and the use of `Int8` for the behavior decision topic. Additionally, runtime parameters have been clarified for path adjustments and overtaking maneuvers.