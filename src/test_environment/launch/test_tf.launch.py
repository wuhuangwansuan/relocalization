import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription,GroupAction
from launch.conditions import LaunchConfigurationEquals,LaunchConfigurationNotEquals,IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, TextSubstitution
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterFile
from nav2_common.launch import RewrittenYaml,ReplaceString

def generate_launch_description():
    start_tf_publisher_node = Node(
        package="test_environment",
        executable="tf_publisher_node",
        name="tf_publisher",
        output="screen",
    )

    start_loam_interface = Node(
        package="demo",
        executable="test",
        name="testdemo",
        output="screen",
        parameters=[
            {
                "state_estimation_topic": "aft_mapped_to_init",
                "registered_scan_topic": "cloud_registered",
                "odom_frame": "odom",
                "base_frame": "gimbal_yaw",
                "lidar_frame": "lidar_frame",
            }
        ],
    )

    ld = LaunchDescription()

    ld.add_action(start_tf_publisher_node)

    return ld