# Path Planner Unit & Integration Tests 

## Included Tests

### Automated Tests
| Test Case ID | Description                           | Script                                 |
|--------------|---------------------------------------|----------------------------------------|
| TC01         | Publishes trajectory from odometry    | test_path_planner_with_launch.py       |
| TC02         | Emergency reroute to hospital         | test_path_planner_with_launch.py       |
| TC03         | Stop command at goal reached          | test_path_planner_with_launch.py       |
| TC00         | Node starts and is importable         | test_unit_path_planner.py              |

### Reports

- **Coverage Report (HTML):** `coverage_report/html/index.html`
- **Coverage Summary (XML):** `coverage_report/coverage.xml`
- **Test Protocol:** `test_protocol.log`

## How to Run

```bash
# Build and source the workspace
cd ~/ros2_ws1
colcon build --packages-select path_planning
source install/setup.bash

# Run all tests with launch
launch_test src/path_planning/test/test_path_planner_with_launch.py

# Run coverage test
python3 -m pytest src/path_planning/test/test_unit_path_planner.py \
  --cov=path_planning --cov-report=html:build/path_planning/coverage_html \
  --cov-report=xml:build/path_planning/coverage.xml
