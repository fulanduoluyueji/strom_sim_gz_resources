# strom_sim_gz_resources

`strom_uav` 仿真用的 Gazebo Harmonic 资源包：RMUC 2027 竞技场模型、SDF world、
ROS 2 ↔ Gazebo 桥接配置和 launch 文件。机器人模型在 `strom_uav_description` 包中。

## 依赖

- ROS 2、Gazebo Harmonic
- `ros_gz_bridge`、`nav2_common`、`rclpy`、`sensor_msgs`、`nav_msgs`、`rosgraph_msgs`
- `xmacro` 与 Gazebo Python 绑定（`spawn_model.py` 使用）
- 配套包 `strom_uav_description`（启动无人机时需要）

## 构建

```bash
colcon build --packages-select strom_sim_gz_resources
source install/setup.bash
```

## 运行

```bash
# 1. 启动世界（默认 rmuc2027.sdf）
ros2 launch strom_sim_gz_resources gz_world.launch.py

# 2. 启动 ROS 2 ↔ Gazebo 桥接
ros2 launch strom_sim_gz_resources gz_to_ros_bridge.launch.py

# 3. 生成无人机（需已启动世界和 strom_uav_description）
ros2 launch strom_sim_gz_resources uav_robot.launch.py
```

- `gz_world.launch.py`：`world_sdf_path`（可用 `empty.sdf` 作无障碍测试）、
  `gpu`（非 NVIDIA 环境传 `gpu:=false`）、`gz_partition`
- `gz_to_ros_bridge.launch.py`：`world`（默认 `rmuc2027`）、`model`（默认 `strom_uav`）
- `uav_robot.launch.py`：初始位姿在 `config/gz_world.yaml` 中配置

## 目录

```text
config/      桥接、world 与 Gazebo server 配置
env-hooks/   资源路径环境钩子
launch/      三个启动文件
resource/    模型与 world
scripts/     spawn_model.py
```

## 版权与许可

代码、配置和文档以 MIT 许可证发布，见 [LICENSE](LICENSE)。

本仓库同时包含 `resource/models/rmuc2027/` 的竞技场模型（SDF 与 STL 网格）。
这些几何转换自 DJI / RoboMaster 官方 RMUC 2027 CAD
（`rmuc2027-simplified-glb-20261018/field.glb`，校验信息见
`resource/models/rmuc2027/measurements.json`），版权归 SZ DJI Technology Co., Ltd.
及 RoboMaster 组委会所有。**这些模型文件不适用 MIT 许可证**，使用与再分发须遵守
RoboMaster 官方条款，官方资料见 <https://www.robomaster.com>。本项目与
DJI / RoboMaster 官方无关联。
