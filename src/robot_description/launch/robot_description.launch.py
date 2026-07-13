import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchContext, LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    GroupAction,
    OpaqueFunction,
    SetEnvironmentVariable,
)
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, TextSubstitution,FileContent,PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterFile
from nav2_common.launch import RewrittenYaml
from sdformat_tools.urdf_generator import UrdfGenerator
from xmacro.xmacro4sdf import XMLMacro4sdf


def generate_launch_description():

    bringup_dir = get_package_share_directory("robot_description")

    namespace = LaunchConfiguration('namespace')
    use_sim_time = LaunchConfiguration('use_sim_time')
    params_file = LaunchConfiguration('params_file')
    rviz_config = LaunchConfiguration('rviz_config_file')
    use_rviz = LaunchConfiguration('use_rviz')
    use_respawn = LaunchConfiguration('use_respawn')
    log_level = LaunchConfiguration('log_level')
    robot_desc_file = LaunchConfiguration('robot_description_file')

    #获取urdf文件路径
    declare_robot_description_file = DeclareLaunchArgument(
        "robot_description_file",
        default_value=os.path.join(bringup_dir, 'urdf', 'hero.urdf'),
    )

    declare_robot_name = DeclareLaunchArgument(
        'robot_name', default_value='my_robot', description='Base name of the robot file (without suffix)'
    )

    declare_params_file = DeclareLaunchArgument(
        'params_file',
        default_value=os.path.join(bringup_dir, 'params', 'robot_description.yaml'),
        description='Path to ROS2 parameters file (optional)'
    )

    declare_namespace = DeclareLaunchArgument(
    'namespace', default_value='', description='Namespace for nodes'
    )

    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time', default_value='false', description='Use simulation time'
    )

    declare_rviz_config = DeclareLaunchArgument(
        'rviz_config_file',
        default_value=os.path.join(bringup_dir, 'rviz', 'visualize_robot.rviz'),
        description='RViz config file'
    )

    declare_use_rviz = DeclareLaunchArgument(
        'use_rviz', default_value='true', description='Launch RViz'
    )

    declare_use_respawn = DeclareLaunchArgument(
        'use_respawn', default_value='false', description='Respawn nodes if crashed'
    )

    declare_log_level = DeclareLaunchArgument(
        'log_level', default_value='info', description='Log level'
    )

    # 读取并解析机器人描述文件
    robot_description_content = FileContent(robot_desc_file)
    # 构造参数替换（使用 use_sim_time）
    param_substitutions = {'use_sim_time': use_sim_time}
    configured_params = ParameterFile(
        RewrittenYaml(
            source_file=params_file,
            root_key=namespace,
            param_rewrites=param_substitutions,
            convert_types=True
        ),
        allow_substs=True
    )

    # 启动节点
    start_joint_state_publisher_node = Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            output='screen',
            respawn=use_respawn,
            respawn_delay=2.0,
            parameters=[configured_params],
            arguments=['--ros-args', '--log-level', log_level],
            namespace=namespace if namespace else '',
        )
    start_robot_description_node = Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            respawn=use_respawn,
            respawn_delay=2.0,
            parameters=[
                configured_params,
                {'robot_description': robot_description_content}
            ],
            arguments=['--ros-args', '--log-level', log_level],
            namespace=namespace if namespace else '',
        )
    start_rviz_node = Node(
            condition=IfCondition(use_rviz),
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config],
            output='screen',
            namespace=namespace,
        )
    
    ld = LaunchDescription()
    ld.add_action(declare_robot_description_file)
    ld.add_action(declare_robot_name)
    ld.add_action(declare_params_file)
    ld.add_action(declare_namespace)
    ld.add_action(declare_use_sim_time)
    ld.add_action(declare_rviz_config)
    ld.add_action(declare_use_rviz)
    ld.add_action(declare_use_respawn)
    ld.add_action(declare_log_level)

    ld.add_action(start_joint_state_publisher_node)
    ld.add_action(start_robot_description_node)
    ld.add_action(start_rviz_node)

    return ld