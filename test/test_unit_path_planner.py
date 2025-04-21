import pytest
from path_planning.path_planner import PathPlanner  # 👈 make sure this import works
import rclpy


@pytest.fixture(scope="module")
def planner_node():
    rclpy.init()
    node = PathPlanner()
    yield node
    node.destroy_node()
    rclpy.shutdown()


def test_TC00_node_starts(planner_node):
    assert planner_node.get_name() == "path_planner"
