<div align="center">

# 🤖 ROS2 差速移动机器人自主巡检仿真项目

### 🔥 激光 SLAM 建图 · AMCL 全局定位 · Nav2 自主导航 · 多点巡检 · 全链路闭环

<img src="docs/images/navigation_demo.gif" alt="自主巡检导航演示" width="760">

<p><em>差速轮式移动机器人 · Gazebo 物理仿真 · Cartographer 建图 · Nav2 导航栈</em></p>

[![ROS 2 Humble](https://img.shields.io/badge/ROS2-Humble-383E8C?logo=ros&logoColor=white)](https://docs.ros.org/en/humble/)
[![Gazebo](https://img.shields.io/badge/Simulator-Gazebo-E38001?logoColor=white)](https://gazebosim.org/)
[![Cartographer](https://img.shields.io/badge/SLAM-Cartographer-2EAF4B?logoColor=white)](https://google-cartographer.readthedocs.io/)
[![Nav2](https://img.shields.io/badge/Nav-Nav2-3C9A3C?logoColor=white)](https://navigation.ros.org/)
[![License](https://img.shields.io/badge/License-Apache%202.0-0B7A75?logoColor=white)](LICENSE)

</div>

---

## 📌 项目简介

基于 **ROS2 Humble** 实现的差速轮式移动机器人**全链路仿真项目**：从机器人 URDF 建模、Gazebo 物理仿真、Cartographer 激光 SLAM 建图，到 AMCL 自主定位、Nav2 路径规划与运动控制，再到**多点自动巡检**，端到端可跑通，可直接用于二次开发与场景验证。

> 一句话：**给一组航点，它自己走完。**

## ✨ 效果预览

| Gazebo 仿真环境 | RViz 自主导航 |
|:---:|:---:|
| ![Gazebo 仿真环境](docs/images/gazebo_simulation.png) | ![RViz 自主导航](docs/images/rviz_navigation.png) |
| 差速机器人 + 2D 激光雷达 + 里程计 | 全局路径规划 + 局部避障 + 实时控制 |

## 🚀 功能特性

| 模块 | 能力 | 说明 |
|------|------|------|
| 🦾 机器人建模 | 差速驱动 URDF/Xacro | 搭载 2D 激光雷达与里程计，TF 链完整 |
| 🌍 物理仿真 | Gazebo | 碰撞检测、传感器数据真实模拟 |
| 🗺️ 激光 SLAM | Cartographer | 实时建图，输出标准二维栅格地图 |
| 📍 自主定位 | AMCL | 融合激光与里程计，估计全局位姿 |
| 🧭 导航控制 | Nav2 | 全局规划、局部 DWB 控制、行为树调度、故障恢复 |
| 🎯 多点巡检 | Waypoint Follower | 批量下发目标点，自动依次遍历 |

## 🧰 环境依赖

- 操作系统：Ubuntu 22.04 LTS
- ROS 版本：Humble Hawksbill
- 核心依赖包：
  - `nav2_bringup`、`nav2_bt_navigator`、`nav2_waypoint_follower`
  - `cartographer_ros`
  - `gazebo_ros_pkgs`
  - `tf2_ros`、`geometry_msgs`、`sensor_msgs`

## 📁 项目结构

```
ros2_ws/
├── src/
│   └── my_robot_description/     # 机器人核心功能包
│       ├── urdf/                  # URDF/Xacro 机器人模型文件
│       ├── worlds/                # Gazebo 仿真世界场景
│       ├── config/
│       │   └── nav2_params.yaml  # Nav2 导航核心参数配置
│       ├── launch/                # 各模块启动文件
│       └── maps_myrobot/          # SLAM 建图输出
│           ├── my_map.pgm         # 栅格地图数据
│           └── my_map.yaml        # 地图元数据配置
├── docs/
│   └── images/                    # 演示 GIF 与截图素材
├── build/                         # 编译产物（Git 已忽略）
├── install/                       # 安装产物（Git 已忽略）
└── log/                           # 运行日志（Git 已忽略）
```

## 🏁 快速开始

### 1. 编译工作空间

```bash
cd ~/ros2_ws
colcon build --symlink-install
```

### 2. 加载环境变量

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

## 📖 使用教程

### 1. 启动机器人仿真环境

```bash
ros2 launch my_robot_description gazebo.launch.py
```

启动后自动生成差速机器人与仿真场景，发布 `/scan` 激光数据、`/odom` 里程计数据与完整 TF 变换链。

### 2. 激光 SLAM 建图

```bash
ros2 launch cartographer_ros cartographer.launch.py use_sim_time:=true
```

遥控机器人遍历整个环境，建图完成后保存地图：

```bash
ros2 service call /map_saver/save_map nav2_msgs/srv/SaveMap "{map_url: /home/ubt/maps_myrobot/my_map}"
```

> 保存后需手动将 yaml 中 `image` 字段修改为 pgm 文件的**绝对路径**，避免后续 map_server 加载失败。

### 3. 全局定位（AMCL）

```bash
ros2 launch nav2_bringup localization_launch.py \
  map:=$HOME/maps_myrobot/my_map.yaml \
  params_file:=$HOME/ros2_ws/src/my_robot_description/config/nav2_params.yaml \
  use_sim_time:=true
```

下发初始位姿，触发 AMCL 发布全局坐标变换：

```bash
ros2 topic pub /initialpose geometry_msgs/msg/PoseWithCovarianceStamped "{ header: {frame_id: map}, pose: {pose: {position: {x: 0.0, y: 0.0, z: 0.0}, orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}}} }" -1
```

验证定位链路：

```bash
ros2 run tf2_ros tf2_echo map base_link
```

输出变换矩阵即为定位链路打通。

### 4. 自主导航

```bash
ros2 launch nav2_bringup navigation_launch.py \
  params_file:=$HOME/ros2_ws/src/my_robot_description/config/nav2_params.yaml \
  use_sim_time:=true
```

启动 RViz 可视化导航：

```bash
rviz2
```

1. Fixed Frame 选择 `map`
2. 添加 Map 组件，将 **Durability Policy** 设为 `Transient Local`
3. 使用 2D Pose Estimate 校准初始位姿，使激光点云与地图墙体对齐
4. 使用 Nav2 Goal 下发单点导航目标，验证路径规划与行驶效果

### 5. 多点自动巡检

启动航点跟随节点：

```bash
ros2 run nav2_waypoint_follower waypoint_follower \
  --ros-args \
  -r __node:=waypoint_follower \
  -p use_sim_time:=true \
  -p stop_on_failure:=false \
  -p robot_frame:=base_link \
  -p global_frame:=map
```

下发批量巡检航点（坐标可通过 RViz 的 Nav2 Goal 点击获取）：

```bash
ros2 action send_goal /follow_waypoints nav2_msgs/action/FollowWaypoints "{
  poses: [
    {header: {frame_id: map}, pose: {position: {x: 0.443, y: 1.602, z: 0.0}, orientation: {x: 0.0, y: 0.0, z: 0.570, w: 0.822}}},
    {header: {frame_id: map}, pose: {position: {x: -1.596, y: 2.774, z: 0.0}, orientation: {x: 0.0, y: 0.0, z: 0.534, w: 0.845}}},
    {header: {frame_id: map}, pose: {position: {x: 2.037, y: 2.141, z: 0.0}, orientation: {x: 0.0, y: 0.0, z: -0.877, w: 0.480}}}
  ]
}"
```

任务完成后终端返回 `Result: SUCCEEDED`，即多点巡检链路闭环。

## ⚙️ 核心参数说明

| 参数 | 所属模块 | 说明 |
|------|----------|------|
| `use_sim_time` | 全节点通用 | 仿真环境必须设为 `true`，保证时间戳与 TF 链路一致 |
| `xy_goal_tolerance` | controller_server | 终点位置公差，单位米，放宽可减少终点震荡 |
| `yaw_goal_tolerance` | controller_server | 终点朝向公差，单位弧度，放宽可减少原地修正 |
| `acc_lim_theta` | controller_server | 旋转角加速度上限，降低可减少转向超调 |
| `default_nav_to_pose_bt_xml` | bt_navigator | 行为树 XML 绝对路径，纯 YAML 不支持 `$(find-pkg)` 语法 |

## 🔌 核心话题清单

| 话题名 | 消息类型 | 发布者 | 说明 |
|--------|----------|--------|------|
| `/scan` | sensor_msgs/LaserScan | Gazebo 激光插件 | 2D 激光雷达数据，10Hz |
| `/odom` | nav_msgs/Odometry | Gazebo 里程计插件 | 底盘里程计位姿，30Hz |
| `/map` | nav_msgs/OccupancyGrid | map_server | 静态栅格地图，锁存发布 |
| `/tf` | tf2_msgs/TFMessage | AMCL / 仿真 | 坐标变换链 |
| `/plan` | nav_msgs/Path | planner_server | 全局规划路径 |
| `/local_plan` | nav_msgs/Path | controller_server | 局部实时路径 |
| `/cmd_vel` | geometry_msgs/Twist | controller_server | 速度控制指令 |

## 🧩 坐标帧链

```
map → odom → base_link → laser_link
```

- `map`：全局世界坐标系，AMCL 发布
- `odom`：里程计坐标系，仿真底盘发布
- `base_link`：机器人底盘中心
- `laser_link`：激光雷达安装位置

## 🛠️ 常见问题排查

1. **map_server 已激活，但 RViz 显示 No map received**
   - 静态地图为 `Transient Local` 锁存发布，RViz 的 Map 组件需将 Durability Policy 改为 `Transient Local`
   - 确认地图 yaml 中 `image` 字段为 pgm 文件的绝对路径

2. **AMCL 节点激活，但不存在 map 坐标系**
   - 确认 `use_sim_time` 参数为 `true`
   - AMCL 需接收初始位姿后才会发布 `map→odom` 变换，先下发 `/initialpose`
   - 确认 `/scan` 激光话题正常发布，且帧名与 TF 链路匹配

3. **bt_navigator 启动即崩溃退出**
   - 参数文件中行为树路径必须为绝对路径，`$(find-pkg-share)` 语法仅在 launch 文件中生效
   - 检查 `navigators` 列表与对应插件声明是否完整

4. **点击 Nav2 Goal 后小车无反应**
   - 确认 bt_navigator 处于 `active` 状态
   - 确认 `/navigate_to_pose` 动作服务正常存在
   - 检查目标点是否落在障碍物上或处于不可达区域

---

<div align="center">
<p><strong>🦾 从建模到巡检，一条链路跑到底</strong></p>
<p><sub>如果这个项目帮到了你，欢迎 Star ⭐ 支持</sub></p>
</div>
