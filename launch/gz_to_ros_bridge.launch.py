import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from nav2_common.launch import ReplaceString


def generate_launch_description():
    pkg_simulator = get_package_share_directory("strom_sim_gz_resources")

    config_file = LaunchConfiguration("config_file")
    world = LaunchConfiguration("world")
    model = LaunchConfiguration("model")
    gz_partition = LaunchConfiguration("gz_partition")

    bridge_config = ReplaceString(
        source_file=config_file,
        replacements={
            "<world>": world,
            "<model>": model,
        },
    )

    gz_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[{"config_file": bridge_config}],
        output="screen",
    )

    ld = LaunchDescription()
    ld.add_action(DeclareLaunchArgument(
        "config_file",
        default_value=os.path.join(pkg_simulator, "config", "ros_gz_bridge.yaml"),
    ))
    ld.add_action(DeclareLaunchArgument("world", default_value="rmuc2027"))
    ld.add_action(DeclareLaunchArgument("model", default_value="strom_uav"))
    ld.add_action(DeclareLaunchArgument("gz_partition", default_value="strom_uav_sim"))
    ld.add_action(SetEnvironmentVariable("GZ_PARTITION", gz_partition))
    ld.add_action(gz_bridge)
    return ld
