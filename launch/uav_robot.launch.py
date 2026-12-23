import os
import sys

import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, LogInfo, OpaqueFunction
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg_simulator = get_package_share_directory("strom_sim_gz_resources")
    pkg_description = get_package_share_directory("strom_uav_description")

    gz_world_path = os.path.join(pkg_simulator, "config", "gz_world.yaml")
    with open(gz_world_path) as f:
        config = yaml.safe_load(f) or {}
    default_world = config.get("world", "rmuc2027")

    xmacro = LaunchConfiguration("xmacro")
    world = LaunchConfiguration("world")
    gz_partition = LaunchConfiguration("gz_partition")
    timeout = LaunchConfiguration("timeout")

    resources = [
        os.path.join(pkg_simulator, "resource", "models"),
        os.path.join(pkg_description, "resource", "models"),
    ]
    resource_path = os.pathsep.join(resources)
    existing = os.environ.get("GZ_SIM_RESOURCE_PATH", "")
    if existing:
        resource_path += os.pathsep + existing

    ld = LaunchDescription()

    ld.add_action(DeclareLaunchArgument("world", default_value=default_world))
    ld.add_action(DeclareLaunchArgument(
        "xmacro",
        default_value=os.path.join(
            pkg_description,
            "resource",
            "xmacro",
            "strom_uav_preview.sdf.xmacro",
        ),
    ))
    ld.add_action(DeclareLaunchArgument("gz_partition", default_value="strom_uav_sim"))
    ld.add_action(DeclareLaunchArgument("timeout", default_value="60.0"))

    def launch_setup(context, *args, **kwargs):
        world_v = world.perform(context) or default_world
        robots = (config.get("robots") or {}).get(world_v) or []
        if not robots:
            robots = [{
                "name": "strom_uav",
                "x_pose": "0.0",
                "y_pose": "0.0",
                "z_pose": "3.0",
                "yaw": "0.0",
            }]
        xmacro_v = xmacro.perform(context)
        partition_v = gz_partition.perform(context)
        timeout_v = timeout.perform(context)
        actions = []
        for robot in robots:
            name = robot.get("name", "strom_uav")
            x = str(robot.get("x_pose", "0.0"))
            y = str(robot.get("y_pose", "0.0"))
            z = str(robot.get("z_pose", "0.0"))
            yaw = str(robot.get("yaw", "0.0"))
            actions.append(LogInfo(
                msg="[uav_robot] world=%s name=%s pose=(%s, %s, %s, %s)"
                    % (world_v, name, x, y, z, yaw)))
            actions.append(ExecuteProcess(
                cmd=[
                    sys.executable,
                    os.path.join(pkg_simulator, "scripts", "spawn_model.py"),
                    "--world", world_v,
                    "--name", name,
                    "--x", x,
                    "--y", y,
                    "--z", z,
                    "--yaw", yaw,
                    "--xmacro", xmacro_v,
                    "--timeout", timeout_v,
                ],
                name="spawn_%s" % name,
                output="screen",
                additional_env={
                    "GZ_SIM_RESOURCE_PATH": resource_path,
                    "IGN_GAZEBO_RESOURCE_PATH": resource_path,
                    "GAZEBO_MODEL_PATH": resource_path,
                    "GZ_PARTITION": partition_v,
                },
            ))
        return actions

    ld.add_action(OpaqueFunction(function=launch_setup))

    return ld
