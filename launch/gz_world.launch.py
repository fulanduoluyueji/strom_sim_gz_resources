import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    SetEnvironmentVariable,
)
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg_simulator = get_package_share_directory("strom_sim_gz_resources")

    world_sdf_path = LaunchConfiguration("world_sdf_path")
    gpu = LaunchConfiguration("gpu")
    gz_partition = LaunchConfiguration("gz_partition")

    declare_world_sdf_path = DeclareLaunchArgument(
        "world_sdf_path",
        default_value=os.path.join(
            pkg_simulator, "resource", "worlds", "rmuc2027.sdf"
        ),
        description="Path to the world SDF file",
    )

    declare_gpu = DeclareLaunchArgument(
        "gpu",
        default_value="true",
        description="Enable NVIDIA PRIME offload for rendering",
    )

    declare_gz_partition = DeclareLaunchArgument(
        "gz_partition",
        default_value="strom_uav_sim",
        description="Optional GZ_PARTITION for this session",
    )

    resources = [
        os.path.join(pkg_simulator, "resource", "models"),
        os.path.join(pkg_simulator, "resource", "worlds"),
    ]
    resource_path = os.pathsep.join(resources)
    existing = os.environ.get("GZ_SIM_RESOURCE_PATH", "")
    if existing:
        resource_path += os.pathsep + existing

    gz_sim = ExecuteProcess(
        cmd=["gz", "sim", "-r", world_sdf_path],
        name="gz_sim",
        output="screen",
        additional_env={"GZ_SIM_RESOURCE_PATH": resource_path},
    )

    gpu_env = [
        SetEnvironmentVariable("__NV_PRIME_RENDER_OFFLOAD", "1", condition=IfCondition(gpu)),
        SetEnvironmentVariable("__GLX_VENDOR_LIBRARY_NAME", "nvidia", condition=IfCondition(gpu)),
        SetEnvironmentVariable(
            "__EGL_VENDOR_LIBRARY_FILENAMES",
            "/usr/share/glvnd/egl_vendor.d/10_nvidia.json",
            condition=IfCondition(gpu),
        ),
        SetEnvironmentVariable("LIBGL_ALWAYS_SOFTWARE", "0", condition=IfCondition(gpu)),
        SetEnvironmentVariable("QT_QPA_PLATFORM", "xcb", condition=IfCondition(gpu)),
    ]

    ld = LaunchDescription()

    ld.add_action(declare_world_sdf_path)
    ld.add_action(declare_gpu)
    ld.add_action(declare_gz_partition)

    for action in gpu_env:
        ld.add_action(action)

    ld.add_action(SetEnvironmentVariable("GZ_PARTITION", gz_partition))
    ld.add_action(SetEnvironmentVariable(
        "GZ_SIM_SERVER_CONFIG_PATH",
        os.path.join(pkg_simulator, "config", "server.config"),
    ))
    ld.add_action(gz_sim)

    return ld
