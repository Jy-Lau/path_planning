Here's a clean and well-documented `README.md` for your **`path_planning`** package, tailored for your ROS 2 node implementation and ADM4 validation:

---

### 📄 `README.md` (Place inside `src/path_planning/`)

```markdown
# 🚗 Path Planning Node (ROS 2)

This package implements a ROS 2 node `PathPlanner` that generates trajectories based on current odometry and a predefined goal or emergency reroute conditions.

---

## 📦 Package: `path_planning`

### 🧠 Node: `path_planner`

The `PathPlanner` node performs:

- Goal-based trajectory generation
- Emergency reroute handling
- Trajectory publishing for control
- Marker publishing for visualization in RViz

---

## 🚀 Topics

| Topic                  | Type                          | Role                         |
|------------------------|-------------------------------|------------------------------|
| `/odom`               | `nav_msgs/msg/Odometry`        | Subscribes to current robot pose |
| `/trajectory_point`   | `custom_msg/msg/TrajectoryPoint` | Publishes trajectory points to controller |
| `/reroute_request`    | `std_msgs/msg/String`          | Subscribes to reroute trigger |
| `/planned_path`       | `nav_msgs/msg/Path`            | Publishes path for visualization |
| `/trajectory_marker`  | `visualization_msgs/msg/Marker` | Publishes line marker in RViz |

---

## 🎯 Goal Logic

The goal is predefined inside the node at:

```python
x = 7.0687, y = 0.6728
```

Once the robot reaches the goal (within `arrival_tol = 0.1`), a stop trajectory (0 speed) is published.

---

## 🆘 Emergency Reroute

If the string `"emergency_reroute"` is published to `/reroute_request`, the node immediately switches trajectory to the emergency goal at:

```python
x = 10.0, y = -5.0
```

---

## 🧪 Testing (ADM4)

All unit and integration tests are located in the [`test/`](./test) folder.

| Test Case ID | Description |
|--------------|-------------|
| TC01         | Publishes trajectory when odometry is near the goal |
| TC02         | Publishes emergency reroute trajectory when requested |
| TC03         | Sends a 0-speed command when the goal is reached |
| TC00         | Confirms node starts without crash (unit-level) |

See [test/README.md](./test/README.md) for instructions on running tests and collecting coverage.

---

## 📊 Coverage Report

Coverage is collected using `pytest-cov`. Reports are located in:

```
test/coverage_report/html/index.html
test/coverage_report/coverage.xml
```

---

## 🛠 Usage

### Launch the node:

```bash
ros2 run path_planning path_planner
```

### Publish emergency reroute request:

```bash
ros2 topic pub /reroute_request std_msgs/String "data: 'emergency_reroute'"
```

---

## 🧩 Dependencies

- `rclpy`
- `tf_transformations`
- `custom_msg` package (for `TrajectoryPoint`)
- Standard ROS 2 message types

---

## 📁 Structure

```
path_planning/
├── path_planning/
│   └── path_planner.py
├── test/
│   ├── test_path_planner_with_launch.py
│   ├── test_unit_path_planner.py
│   ├── coverage_report/
│   └── test_protocol.log
├── launch/
├── package.xml
├── setup.py
└── README.md
```

---

## 👨‍💻 Author

Abhijith Balakrishnan  
Coburg University of Applied Sciences

---
```

---

Would you like me to:
- Drop this file into your workspace and zip the final folder?
- Help write a `setup.py` or `package.xml` validator script?

Let me know if this should also be included in your Git repo or as part of submission 🎯