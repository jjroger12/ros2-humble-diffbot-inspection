# ROS2 Nav2 仿真踩坑笔记
记录本次项目从0到跑通全链路的核心问题与解决方案，避免重复踩坑。

## 1. 地图加载类
### 1.1 map_server 激活但不发 /map
- 原因：地图 yaml 中 `image` 为相对路径，map_server 运行时工作目录不是地图目录，找不到 pgm 文件
- 解决：把 `image` 改为 pgm 文件的**绝对路径**

### 1.2 RViz 显示 No map received
- 原因：静态地图是 `Transient Local` 锁存发布，RViz 默认 `Volatile` 模式，订阅晚了就错过发布瞬间
- 解决：RViz 中 Map 组件的 Durability Policy 改为 `Transient Local`

## 2. 定位 TF 类
### 2.1 AMCL 激活但无 map 坐标系
- 原因1：`use_sim_time` 为 false，仿真时间不同步，TF 时间戳不匹配
- 解决：在 nav2_params.yaml 的 amcl 块强制加 `use_sim_time: true`
- 原因2：未下发初始位姿，AMCL 不会自动输出 map→odom 变换
- 解决：通过 `/initialpose` 或 RViz 2D Pose Estimate 给一次初始位姿

### 2.2 AMCL 只有生命周期接口，不订阅 scan/initialpose
- 原因：参数文件末尾追加 amcl 块，覆盖了前面一整套核心参数，AMCL 缺少必要配置无法初始化算法
- 解决：YAML 同名键以后面为准，禁止重复定义 amcl 块，在原有块内补参数

## 3. 导航行为类
### 3.1 bt_navigator 启动即崩溃
- 原因：参数文件里写了 `$(find-pkg-share ...)` 语法，纯 YAML 不会解析该 launch 专属语法，BT 树路径无效
- 解决：把 `bt_xml_filename` 替换为行为树 xml 文件的绝对路径

### 3.2 终点调向超调、原地打圈
- 原因：默认朝向公差太小，旋转加速度过高，底盘惯性导致过冲修正
- 解决：放宽 `yaw_goal_tolerance` 到 0.15rad，降低 `acc_lim_theta` 到 1.5

## 4. 通用规则
- 仿真环境所有节点必须统一 `use_sim_time:=true`，时间戳不一致会导致 TF、消息全部失效
- 静态话题（map、静态TF）用 Transient Local 持久化策略
- YAML 参数文件不支持 `$(find-pkg)` 语法，仅 launch 文件支持
- 生命周期节点必须进入 active 状态才会对外提供服务
