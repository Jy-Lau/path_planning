# test/conftest.py

import pytest
import rclpy
from path_planning.path_planner import PathPlanner  # Import your node class

@pytest.fixture(scope="module")
def test_node():
    """
    Fixture to initialize and return the PathPlanner node instance.
    This allows the same instance to be used across all tests.
    """
    rclpy.init()
    node = PathPlanner()
    yield node
    node.destroy_node()
    rclpy.shutdown()
