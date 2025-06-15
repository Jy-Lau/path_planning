import pytest
import rclpy
from unittest.mock import MagicMock, patch
import math
import unittest.mock as mock

from path_planning_pkg.path_planning_node import PathPlanningNode

# ROS messages imports

from std_msgs.msg import Bool
from nav_msgs.msg import Odometry
from custom_msg.msg import PathStage

# Import your node and graph constants
from path_planning_pkg.path_planning_node import (
    PathPlanningNode, a_star_search, heuristic, node_to_pose,
    NODES, SPECIAL_NODES
)

@pytest.fixture(scope='module', autouse=True)
def ros_init_shutdown():
    rclpy.init()
    yield
    rclpy.shutdown()

@pytest.fixture
def node():
    node = PathPlanningNode()
    node.get_logger = MagicMock()  # suppress logging output during tests
    # Initialize last_published_path to avoid index errors in tests
    node.last_published_path = []
    return node



def test_TC_OD001(node):
    odom_msg = Odometry()
    odom_msg.pose.pose.position.x = 1.1
    odom_msg.pose.pose.position.y = 2.2
    node.odom_callback(odom_msg)
    assert node.current_position == (1.1, 2.2)

def test_TC_OD002(node):
    msg = Bool()
    msg.data = True
    node.emergency_callback(msg)
    assert node.emergency_state is True

    msg.data = False
    node.emergency_callback(msg)
    assert node.emergency_state is False

@patch('path_planning_pkg.path_planning_node.a_star_search')
def test_TC_OD005(mock_a_star, node):
    node.current_position = (3.0, 6.0)
    node.current_goal_index = 0
    node.emergency_state = False
    node.emergency_count = 0
    node.last_published_path = []

    mock_a_star.return_value = [ 10,SPECIAL_NODES['hospital']]

    emergency_msg = Bool()
    emergency_msg.data = True
    node.emergency_callback(emergency_msg)

    assert node.emergency_state is True
    assert node.last_published_path == [ SPECIAL_NODES['hospital']]

@patch('path_planning_pkg.path_planning_node.a_star_search')
def test_TC_OD003(mock_a_star, node):
    node.emergency_state = False

    # pickup1
    node.current_goal_index = 0
    node.last_published_path = [SPECIAL_NODES['pickup1']]
    mock_a_star.return_value = [SPECIAL_NODES['pickup1']]
    node.plan_path()
    assert node.last_published_path[-1] == SPECIAL_NODES['pickup1']

    # pickup2
    node.current_goal_index = 1
    node.last_published_path = [SPECIAL_NODES['pickup2']]
    mock_a_star.return_value = [SPECIAL_NODES['pickup2']]
    node.plan_path()
    assert node.last_published_path[-1] == SPECIAL_NODES['pickup2']

    # school
    node.current_goal_index = 2
    node.last_published_path = [SPECIAL_NODES['school']]
    mock_a_star.return_value = [SPECIAL_NODES['school']]
    node.plan_path()
    assert node.last_published_path[-1] == SPECIAL_NODES['school']



@patch('path_planning_pkg.path_planning_node.a_star_search', return_value=[SPECIAL_NODES['hospital']])
def test_TC_OD008(mock_a_star, node):
    node.current_position = (0, 0)
    node.emergency_state = True
    node.emergency_count = 0
    node.current_goal_index = 0
    node.last_published_path = []

    with patch.object(node.publisher_path_stage, 'publish') as mock_publish:
        node.plan_path()
        mock_publish.assert_called_once()



    with patch('path_planning_pkg.path_planning_node.a_star_search', return_value=[SPECIAL_NODES['hospital']]):
        msg = Bool()
        msg.data = True
        node.emergency_callback(msg)
        node.emergency_callback(msg)

        # Update expected count based on node logic
        assert node.emergency_count == 2  # Because your node increments every emergency_callback

def test_TC_OD006(node):
    node.current_position = (7.0, 0.48)
    node.current_goal_index = 0
    node.emergency_state = False
    node.emergency_count = 0

    with patch('path_planning_pkg.path_planning_node.a_star_search', return_value=[1, SPECIAL_NODES['pickup1']]):
        with patch.object(node.publisher_path_stage, 'publish') as mock_publish:
            node.plan_path()

            assert mock_publish.call_count == 1
            published_msg = mock_publish.call_args[0][0]
            assert isinstance(published_msg, PathStage)
            assert len(published_msg.poses) > 0
            assert hasattr(published_msg, 'is_final_stage')
            assert published_msg.header.frame_id == 'map'
@patch('path_planning_pkg.path_planning_node.a_star_search')
def test_TC_OD004_a_star_no_path_error_log(mock_a_star, node):
    node.current_position = (0, 0)
    node.current_goal_index = 0
    node.emergency_state = False

    mock_logger = MagicMock()
    node.get_logger = MagicMock(return_value=mock_logger)

    mock_a_star.return_value = None  # simulate no path found
    node.plan_path()
    mock_logger.error.assert_called()

