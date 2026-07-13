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
    # Get the launch directory
    bringup_dir = get_package_share_directory("nav_bringup")
    launch_dir = os.path.join(bringup_dir,"launch")
    
    # Create the launch configuration variables

    namespace = LaunchConfiguration("namespace")
    params_file = LaunchConfiguration("params_file")
    use_sim_time = LaunchConfiguration("use_sim_time")
    rviz = LaunchConfiguration("rviz")
    rviz_cfg = LaunchConfiguration("rviz_cfg")
    

    # Declare the launch arguments
    declare_namespace_cmd = DeclareLaunchArgument(
        "namespace",
        default_value="",
        description="Top-level namespace",
    )

    declare_params_file_cmd = DeclareLaunchArgument(
        "params_file",
        default_value=os.path.join(
            bringup_dir, "config", "reality", "nav2_params.yaml"
        ),
        description="Full path to the ROS2 parameters file to use for all launched nodes",
    )

    declare_rviz_path =DeclareLaunchArgument(
        "rviz",default_value = "true",
    )

    declare_rviz_cfg_path = DeclareLaunchArgument(
        "rviz_cfg",default_value=os.path.join(bringup_dir,"rviz","fastlio.rviz"),
    )

    # Declare the launch arguments

    configured_params = ParameterFile(
        RewrittenYaml(
            source_file=params_file,
            root_key=namespace,
            param_rewrites={},
            convert_types=True,
        ),
        allow_substs=True,
    )

    start_livox_ros_driver2_node = Node(
        package="livox_ros_driver2",
        executable="livox_ros_driver2_node",
        name="livox_ros_driver2",
        output="screen",
        namespace=namespace,
        parameters=[configured_params],
    )

    start_fast_lio_node = Node(
        package = "fast_lio",
        executable = "fastlio_mapping",
        name = "fast_lio",
        namespace = namespace,
        parameters = [configured_params],
        output = "screen",
    )

    start_loam_interface_node = Node(
        package = "loam_interface",
        executable="loam_interface_node",
        name="loam_interface",
        namespace=namespace,
        remappings=[("/tf", "tf"), ("/tf_static", "tf_static")],
        output="screen",
        parameters=[configured_params],
    )

    start_sensor_scan_generation = Node(
        package = "sensor_scan_generation",
        executable = "sensor_scan_generation_node",
        namespace = namespace,
        output = "screen",
        remappings = [("/tf", "tf"), ("/tf_static", "tf_static")],
        parameters = [configured_params],

    )

    start_rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        arguments=["-d", rviz_cfg],
        condition=IfCondition(rviz),
    )



    ld = LaunchDescription()

    # Declare the launch options
    ld.add_action(declare_namespace_cmd)
    ld.add_action(declare_params_file_cmd)
    ld.add_action(declare_rviz_cfg_path)
    ld.add_action(declare_rviz_path)

    # Add the actions to launch all of the navigation nodes
    ld.add_action(start_livox_ros_driver2_node)
    ld.add_action(start_fast_lio_node)
    ld.add_action(start_loam_interface_node)
    ld.add_action(start_sensor_scan_generation)
    ld.add_action(start_rviz_node)

    return ld
