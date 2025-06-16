## 📚 Table of Contents

- [ Main Contributor](main-contributor)
- [ Path Planning Overview](path-planning-overview)
- [ Architecture Diagram](architecture-diagram)
- [ Algorithm](algorithm)
- [ User Story 1](user-story-1)
- [ Topics and Services](topics-and-services)
- [ Demo Video](demo-video)
- [ Testing Phase: Journey of Changing Waypoints](testing-phase-journey-of-changing-waypoints)
- [ Custom Message](custom-message)
- [ Installation](installation)
- [ Launching the Node](launching-the-node)
- [ Testing](testing)


##  Main Contributor

**[Tarek Abdelmeguid](https://git.hs-coburg.de/Tarek_Abdelmeguid)**  
Coburg University of Applied Sciences  
Master’s Student in Autonomous Driving


##  Path Planning Overview

This ROS 2 node implements **path planning** for an autonomous pupil transport vehicle navigating a simplified city represented as a graph. It uses the A* algorithm to generate an optimal route through key mission points, while also handling emergency rerouting logic.

###  Features

- Subscribes to:
  - `/odom` – Receives vehicle's current position
  - `/emergency_state` – Monitors emergency conditions
- Publishes:
  - `/path_stage` – Custom `PathStage` message with planned trajectory and stage status
- Mission flow:
  1. Waits for `emergency_state = False` to begin the mission.
  2. Follows this goal sequence:
     - Pickup 1
     - Pickup 2
     - School
  3. If `emergency_state = True` at any time, reroutes immediately to the **hospital**.
  4. If the emergency clears, resumes the mission from the current location and next unfinished goal.
- Detects nearest node from vehicle's current location to plan realistic routes.
- Indicates if a goal is the **final stage** (school or hospital) via the `is_final_stage` flag.



## Architecture diagram



```mermaid
%%{init: {"theme": "default"}}%%
graph LR
    odom["Localization"]:::grayEllipse
    emergency_state["Decision Core"]:::grayEllipse
    path_planner["PathPlanningNode"]:::cyanEllipse
    trajectory_control["Trajectory / Control"]:::grayEllipse
    vehicle_visualizer["VehicleVisualizer"]:::grayEllipse

    odom -- "/odom" --> path_planner
    emergency_state -- "/emergency_state" --> path_planner

    path_planner -- "/path_stage" --> path_stage_topic(( ))
    path_stage_topic --> trajectory_control
    path_stage_topic --> vehicle_visualizer

    %% Ellipse shape class
    classDef ellipseClass rx:50, ry:25, stroke:#FFFFFF, stroke-width:2px, font-weight:bold;

    %% Cyan for path planner
    classDef cyanEllipse fill:#00CED1, color:#000000;

    %% Gray for others
    classDef grayEllipse fill:#D3D3D3, color:#000000;

    %% Apply ellipse shape to each node
    class odom ellipseClass;
    class emergency_state ellipseClass;
    class path_planner ellipseClass;
    class trajectory_control ellipseClass;
    class vehicle_visualizer ellipseClass;









```
###  Algorithm

Uses the **A\*** search algorithm to find the shortest path between nodes based on a predefined city graph with nodes and directed edges.
 <p align="center">
  <img src="path_planning_pkg/visualization/modellstadt_colored_graph_with_labels_8.png" alt="Vehicle movement in RViz" width="900"height="700">
  </p>
      
                                                Final Graph of Nodes with Target Goals 

##  **User Story 1.1**

> **As a Path Planning component, I want to generate routes based on the vehicle’s state—normal or emergency—so the ego-vehicle can follow a smooth path or safely reroute to the hospital when needed.**


### Acceptance Criteria
- **1.1.1**-The Path Planning component shall define a directed graph with (x, y) nodes and weighted edges, covering all driving scenarios in the model city.

- **1.1.2**-The Path Planning component shall subscribe to the /odom topic to receive the vehicle’s position and orientation.
  
- **1.1.3**-The Path Planning component shall subscribe to the /emergency_state topic to determine whether the vehicle is in normal or emergency mode.

- **1.1.4** -If /emergency_state is true, the component shall immediately plan a path from the current location to the hospital.

- **1.1.5**-If /emergency_state is false, the Path Planning component shall plan to the next goal at each step — first pickup, then second pickup, then school — advancing on each false condition.
  
- **1.1.6**-The Path Planning component shall use the A* algorithm to compute the optimal path between nodes.

- **1.1.7**-The component shall publish the planned path as a list of PathStage messages to the /path_stage topic, Each PathStage shall include:
Position (x, y) ,
is_final_stage (if True : final , false>waiting)

- **1.1.8**-The coordinates for the required goals in the model city are as follows:
Start & School Goal: (2.33, 5.31)
Hospital Goal: (4.00, 7.52)
Pickup 1 Goal: (5.80, 0.48)
Pickup 2 Goal: (3.68, 1.03)

---



---

## Topics and Services

| Name               | Type                            | Description                                                |
|--------------------|---------------------------------|------------------------------------------------------------|
| `/odom`            | `nav_msgs/msg/Odometry`         | Provides the current vehicle position                      |
| `/emergency_state` | `std_msgs/msg/Bool`             | Indicates whether the vehicle should enter emergency mode  |
| `/path_stage`      | `custom_msg/msg/PathStage`      | Publishes the planned path and stage status                |

---
---


## Demo Video
[ Watch the Path Planning Demo Video(1)](https://drive.google.com/file/d/1AvINuhRXgeymQ6ViWZdlFxaa2AMpYwfO/preview)
[ Watch the Path Planning Demo Video(2) (Normal)](https://drive.google.com/file/d/1oCZOffvXLgmlehtXy7mJoyuOES08i3VU/view?usp=sharing)
[ Watch the Path Planning Demo Video(3) (emergency)](https://drive.google.com/file/d/1OqVuAvz1dz7ZVBV9gE2zk1mhMZa5zc3S/view?usp=sharing)



---
##  Testing Phase: Journey of Changing Waypoints

During the testing in the Model City , the vehicle paths were dynamically modified to evaluate the system's ability to adapt in real time. The journey involved **6 sequential waypoint changes**, reflecting real-world scenarios like normal and emergency rerouting.


### 🔄 Waypoint Change Journey

1. **1st verstion of Graph**
   - tested in Rviz.
   - tested without control component. 
    <p align="center">
  <img src="path_planning_pkg/visualization/modellstadt_colored_graph_with_labels_1.png" alt="Vehicle movement in RViz" width="900" height="600">
  </p>
                                            

2. **2st verstion of Graph**
   - tested in model city .
   - tested with control component (pure_pursuit).
   - tested in normal senario
   - movement accuracy of approximately 40%. 
   
   <p align="center">
  <img src="path_planning_pkg/visualization/modellstadt_colored_graph_with_labels_2.png" alt="Vehicle movement in RViz" width="900" height="600">
  </p>
                                           
                                           
3. **3st verstion of Graph**
   - tested in model city .
   - tested with control component (pure_pursuit).
   - tested in normal senario
   - movement accuracy of approximately 70%
  
   <p align="center">
  <img src="path_planning_pkg/visualization/modellstadt_colored_graph_with_labels_3.png" alt="Vehicle movement in RViz" width="900" height="600">
  </p>
                                         
4. **4st verstion of Graph**
   - tested in model city .
   - tested with control component (pure_pursuit).
   - tested in normal senario
   - movement accuracy of approximately 80%
   <p align="center">
  <img src="path_planning_pkg/visualization/modellstadt_colored_graph_with_labels_4.png" alt="Vehicle movement in RViz" width="900" height="600">
  </p>
                                         
5. **5st verstion of Graph**
   - tested in model city .
   - tested with control component (stanley).
   - tested in normal senario
   - tested in emergency senario
   - movement accuracy of approximately 90%
   <p align="center">
  <img src="path_planning_pkg/visualization/modellstadt_colored_graph_with_labels_5.jpeg" alt="Vehicle movement in RViz" width="900" height="600">
  </p>

                                        
6. **6st verstion of Graph**
   - tested in model city .
   - tested with control component (stanley).
   - tested in normal senario
   - tested in emergency senario
   - movement accuracy of approximately 95%
   <p align="center">
  <img src="path_planning_pkg/visualization/modellstadt_colored_graph_with_labels_6.png" alt="Vehicle movement in RViz" width="900" height="600">
  </p>
                                          
7. **7st verstion of Graph**
   - tested in model city .
   - tested with control component (stanley).
   - tested in normal senario
   - tested in emergency senario
   - movement accuracy of approximately 95%
   <p align="center">
  <img src="path_planning_pkg/visualization/modellstadt_colored_graph_with_labels_8.png" alt="Vehicle movement in RViz" width="900" height="600">
  </p>
      

---
###  Custom Message

We created a custom message type `PathStage.msg` instead of using the default `nav_msgs/Path` because we needed to:

1. **Publish the entire planned path** (`geometry_msgs/PoseStamped[] poses`).
2. **Indicate the stage of execution** – whether it's the final destination or an intermediate waiting point (using a `bool is_final_stage` flag).

This structure allows the system to:
- Adapt behavior based on the stage (e.g., wait at pickup points or stop at the school/hospital).
- Maintain clean and synchronized messaging between the planner and controller.

#### `PathStage.msg`
```text
std_msgs/Header header
geometry_msgs/PoseStamped[] poses
bool is_final_stage
```
---

## Installation

```bash
git clone https://github.com/TarekAbdelmeguid/Path-planning-project
cd Path-planning-project
colcon build
source install/setup.bash

---
```
## Launching the Node

```bash
ros2 run path_planning_pkg path_planning_node
```
## testing

```bash

pytest -v test_path_planner.py

```
---
