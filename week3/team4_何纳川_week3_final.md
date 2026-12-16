# Week3 实操文档：ROS 服务、TF 坐标树、RViz 与 Gazebo 仿真

> **作者**：何纳川（Group 4，学号 2025010091）
> **适用读者**：完成 Week2、已装好 ROS Noetic 与 `beginner_tutorials` 功能包的同学
> **预计耗时**：2.5–3 小时
> **目标**：照本文顺序操作，可以完成 Week3 任务 1–4，并理解每个命令在做什么
> **工作空间**：`~/catkin_ws`（任务书示例为 `~/Week2/catkin_ws`，以本机实际路径为准）
> **版本**：final（2026-12-18 提交，内容与 draft 一致）

---

## 目录

1. [任务与验收](#1-任务与验收)
2. [开始前：环境与依赖](#2-开始前环境与依赖)
3. [任务 1：Python 服务端与客户端](#3-任务-1python-服务端与客户端)
4. [任务 2：三位 TF 树](#4-任务-2三维-tf-树重点)
5. [任务 3：RViz 参考系对比](#5-任务-3rviz-参考系对比重点)
6. [任务 4：Gazebo 四轮车与 rosbag 回放](#6-任务-4gazebo-四轮车与-rosbag-回放)
7. [问题排查](#7-问题排查)
8. [提交前自检](#8-提交前自检)
9. [原理补充](#9-原理补充)

---

## 1. 任务与验收

| 任务 | 要交的东西 | 验收要点 |
|---|---|---|
| 1 服务 | `srv/AddTwoInts.srv`、服务端/客户端脚本、改好的 `package.xml` 与 `CMakeLists.txt` | 服务端返回 `Returning [2 + 3 = 5]`，客户端显示 `2 + 3 = 5` |
| 2 TF 树 | `scripts/pose_to_tf.py`、静态 TF 启动方式、`frames.pdf` | 六层树正确，动/静态关系能说清 |
| 3 RViz | Fixed Frame = odom 与 base_link 两张对比图 | 能分辨车体与相机坐标轴 |
| 4 Gazebo | world、URDF/Xacro、launch、`.bag`、Gazebo 与 RViz 回放截图 | 小车能按 `/cmd_vel` 运动，回放能看到轨迹 |

---

## 2. 开始前：环境与依赖

### 2.1 确认环境

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
rosversion -d                    # noetic
rospack find beginner_tutorials  # 应输出功能包路径
```

### 2.2 检查并安装依赖

```bash
for p in tf2_tools rviz gazebo_ros gazebo_plugins teleop_twist_keyboard xacro tf; do rospack find $p; done
command -v dot
```

缺的装：

```bash
sudo apt install -y ros-noetic-tf2-tools ros-noetic-teleop-twist-keyboard ros-noetic-xacro graphviz
sudo apt install -y ros-noetic-gazebo-ros-pkgs ros-noetic-gazebo-plugins
```

**为什么**：`tf2_tools` 提供 `view_frames.py`（生成 TF 树图），`graphviz` 提供 `dot`（绘图后端），`teleop_twist_keyboard` 是本周 Gazebo 小车的键盘控制节点，`gazebo_plugins` 里才有 `libgazebo_ros_skid_steer_drive.so`。

**怎么确认成功**：每个 `rospack find` 都有路径输出，`dot` 有路径。

---

## 3. 任务 1：Python 服务端与客户端

### 3.1 概念：服务是怎么工作的

```
客户端 add_two_ints_client.py  ── 请求(2, 3) ──▶  服务端 add_two_ints_server.py
                              ◀── 响应(5) ────   计算 2 + 3
```

- `srv` 文件定义接口：请求有 `int64 a`、`int64 b`，响应有 `int64 sum`；
- 服务端注册 `/add_two_ints`，收到请求后计算并返回；
- 客户端调用该服务，打印返回的 `sum`。

### 3.2 定义服务接口

```bash
cd ~/catkin_ws/src/beginner_tutorials
mkdir -p srv
cat > srv/AddTwoInts.srv <<'EOF'
int64 a
int64 b
---
int64 sum
EOF
```

`---` 上方是请求字段，下方是响应字段。

### 3.3 改 `package.xml` 与 `CMakeLists.txt`

**`package.xml`** 增加两项（编译期生成类型、运行期使用类型）：

```xml
<build_depend>message_generation</build_depend>
<exec_depend>message_runtime</exec_depend>
```

**`CMakeLists.txt`** 增加三块：

```cmake
find_package(catkin REQUIRED COMPONENTS
  roscpp rospy std_msgs message_generation
)

add_service_files(FILES AddTwoInts.srv)

generate_messages(DEPENDENCIES std_msgs)

catkin_package(CATKIN_DEPENDS message_runtime)
```

并把两个新脚本加入 `catkin_install_python` 的 `PROGRAMS` 列表。

**为什么**：srv 文件不是 Python 文件，必须由 catkin 在编译期生成 `AddTwoInts`、`AddTwoIntsRequest`、`AddTwoIntsResponse` 这几个 Python 类；`message_generation` 负责生成，`message_runtime` 是运行期依赖，缺一个都会导致 `from beginner_tutorials.srv import AddTwoInts` 失败。

### 3.4 服务端与客户端脚本

服务端（`scripts/add_two_ints_server.py`）：

```python
#!/usr/bin/env python3
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse
import rospy


def handle_add_two_ints(req):
    print("Returning [%s + %s = %s]" % (req.a, req.b, req.a + req.b))
    return AddTwoIntsResponse(req.a + req.b)


def add_two_ints_server():
    rospy.init_node("add_two_ints_server")
    rospy.Service("add_two_ints", AddTwoInts, handle_add_two_ints)
    print("Ready to add two ints.")
    rospy.spin()


if __name__ == "__main__":
    add_two_ints_server()
```

客户端（`scripts/add_two_ints_client.py`）：

```python
#!/usr/bin/env python3
import sys
import rospy
from beginner_tutorials.srv import AddTwoInts


def add_two_ints_client(x, y):
    rospy.wait_for_service("add_two_ints")
    try:
        add_two_ints = rospy.ServiceProxy("add_two_ints", AddTwoInts)
        resp = add_two_ints(x, y)
        return resp.sum
    except rospy.ServiceException as e:
        print("Service call failed: %s" % e)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        x = int(sys.argv[1])
        y = int(sys.argv[2])
    else:
        print("Usage: add_two_ints_client.py X Y")
        sys.exit(1)

    print("Requesting %d + %d" % (x, y))
    result = add_two_ints_client(x, y)
    print("%d + %d = %d" % (x, y, result))
```

```bash
chmod +x scripts/add_two_ints_server.py scripts/add_two_ints_client.py
cd ~/catkin_ws && catkin_make && source devel/setup.bash
rossrv show beginner_tutorials/AddTwoInts
```

`rossrv show` 能打印出 `int64 a / int64 b / --- / int64 sum`，说明类型生成成功。

### 3.5 运行

```bash
# 终端 1
roscore
# 终端 2
rosrun beginner_tutorials add_two_ints_server.py
# 终端 3
rosrun beginner_tutorials add_two_ints_client.py 2 3
```

**为什么需要三个终端**：每个节点是独立进程；服务端的 `rospy.spin()` 会一直阻塞等待请求，一个终端同一时刻只能前台运行一个程序，所以客户端必须另开终端。

**怎么确认成功**：

- 服务端：`Ready to add two ints.`，随后 `Returning [2 + 3 = 5]`
- 客户端：`Requesting 2 + 3`、`2 + 3 = 5`

![服务端运行](images/w3-01-server.png)

![客户端运行](images/w3-02-client.png)

---

## 4. 任务 2：三维 TF 树（重点）

目标坐标树：

```
odom
└── base_link
    ├── laser
    ├── imu_link
    └── camera_link
        └── camera_optical_frame
```

### 4.1 动态 TF：`pose_to_tf.py`

脚本订阅 `/turtle1/pose`，用 `tf2_ros.TransformBroadcaster` 发布 `odom → base_link`：

```python
#!/usr/bin/env python3
import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped
from tf.transformations import quaternion_from_euler
from turtlesim.msg import Pose

x0 = None
y0 = None


def pose_callback(msg):
    global x0, y0
    if x0 is None:
        x0 = msg.x
        y0 = msg.y

    t = TransformStamped()
    t.header.stamp = rospy.Time.now()
    t.header.frame_id = "odom"
    t.child_frame_id = "base_link"
    t.transform.translation.x = msg.x - x0
    t.transform.translation.y = msg.y - y0
    t.transform.translation.z = 0.0
    q = quaternion_from_euler(0.0, 0.0, msg.theta)
    t.transform.rotation.x = q[0]
    t.transform.rotation.y = q[1]
    t.transform.rotation.z = q[2]
    t.transform.rotation.w = q[3]
    broadcaster.sendTransform(t)


if __name__ == "__main__":
    rospy.init_node("pose_to_tf")
    broadcaster = tf2_ros.TransformBroadcaster()
    rospy.Subscriber("/turtle1/pose", Pose, pose_callback)
    rospy.spin()
```

**为什么**：乌龟的初始位置是 (5.54, 5.54)，按要求把第一帧的 X、Y 作为原点，因此平移用 `msg.x - x0`、`msg.y - y0`；旋转用 `msg.theta`（偏航角）转成四元数。时间戳用 `rospy.Time.now()`，这样 RViz/TF 才能把它当动态变换跟踪。

### 4.2 静态 TF：`static_tf.launch`

```xml
<launch>
  <node pkg="tf2_ros" type="static_transform_publisher" name="base_to_laser"
        args="0.15 0.0 0.20 0 0 0 1 base_link laser" />
  <node pkg="tf2_ros" type="static_transform_publisher" name="base_to_imu"
        args="0.0 0.0 0.05 0 0 0 1 base_link imu_link" />
  <node pkg="tf2_ros" type="static_transform_publisher" name="base_to_camera"
        args="0.20 0.0 0.30 0 0 0 1 base_link camera_link" />
  <node pkg="tf2_ros" type="static_transform_publisher" name="camera_to_optical"
        args="0.0 0.0 0.0 -0.5 0.5 -0.5 0.5 camera_link camera_optical_frame" />
</launch>
```

参数顺序是 `x y z qx qy qz qw parent child`。各安装位姿：

| 子坐标系 | 父坐标系 | 平移 (m) | 旋转（四元数） | 说明 |
|---|---|---|---|---|
| laser | base_link | (0.15, 0, 0.20) | (0, 0, 0, 1) | 自行确定，前移 0.15、上移 0.20 |
| imu_link | base_link | (0, 0, 0.05) | (0, 0, 0, 1) | 自行确定，车体中心上方 |
| camera_link | base_link | (0.20, 0, 0.30) | (0, 0, 0, 1) | 任务书指定：X 前移 0.20、Z 上移 0.30，方向一致 |
| camera_optical_frame | camera_link | (0, 0, 0) | (-0.5, 0.5, -0.5, 0.5) | REP 103：z 向前、x 向右、y 向下 |

**为什么光学坐标系要转四元数**：`camera_link` 的约定是 x 向前、y 向左、z 向上；相机光学系（REP 103）要求 z 向前、x 向右、y 向下，所以绕轴旋转 −90°/0/−90°，用四元数 `(-0.5, 0.5, -0.5, 0.5)` 表达。

### 4.3 启动与验证

为了少开终端，把 turtlesim、`pose_to_tf`、静态 TF 打包进 `task2.launch`：

```xml
<launch>
  <node pkg="turtlesim" type="turtlesim_node" name="turtlesim" output="screen"/>
  <node pkg="beginner_tutorials" type="pose_to_tf.py" name="pose_to_tf" output="screen"/>
  <include file="$(find beginner_tutorials)/launch/static_tf.launch"/>
</launch>
```

```bash
bash# 终端 1
roslaunch beginner_tutorials task2.launch
# 终端 2
rosrun turtlesim turtle_teleop_key
```

查询（新终端）：

```bash
rosrun tf tf_echo odom camera_optical_frame
rosrun tf tf_echo base_link camera_link
rosrun tf tf_echo base_link laser
```

生成 TF 树图：

```bash
rosrun tf2_tools view_frames.py
evince frames.pdf
```

![TF 树](images/w3-04-frames.png)

图中每个子坐标系只有一个父坐标系，六条边全部连通，且 `Broadcaster` 列能看出哪些是 `pose_to_tf`（动态）、哪些是 `base_to_*`（静态）。

### 4.4 移动前后的读数对比

移动前：

```
Translation: [0.200, 0.000, 0.300]
Rotation: in RPY (degree) [-90.000, 0.000, -90.000]
```

用 teleop 移动乌龟后：

```
Translation: [-0.407, 2.049, 0.300]
Rotation: in RPY (degree) [-90.000, 0.000, -85.692]
```

![移动后的 tf_echo](images/w3-06-tf-echo-after-move.png)

说明：

- `odom → base_link` 的平移和偏航角随乌龟位置变化（动态变换）；
- `base_link → camera_link` 始终是 `[0.200, 0.000, 0.300]`，旋转为单位四元数，`tf_echo` 显示 `At time 0.000`（静态变换没有时间戳）；
- 从 `odom` 到 `camera_optical_frame` 经过 `odom → base_link → camera_link → camera_optical_frame` 四个坐标系；车体运动只改变第一段。

![base_link 到 camera_link](images/w3-05-tf-echo-base-link-camera.png)

---

## 5. 任务 3：RViz 参考系对比（重点）

保持任务 2 的节点运行：

```bash
rosrun rviz rviz
```

1. Global Options → **Fixed Frame = odom**
2. Add → **TF**
3. Add → **Axes**，展开后把 **Reference Frame** 设为 **camera_link**
4. 用 teleop 移动乌龟，观察坐标轴 → 截图

![Fixed Frame = odom](images/w3-07-rviz-odom.png)

5. 把 Fixed Frame 改成 **base_link**，再移动乌龟 → 截图

![Fixed Frame = base_link](images/w3-08-rviz-baselink.png)

**两种参考系的区别**：

- Fixed Frame = `odom`：世界固定，车体坐标轴与相机坐标轴一起随运动移动；
- Fixed Frame = `base_link`：车体固定，相机坐标轴始终停在车体前方 0.2 m、上方 0.3 m，不随运动变化。

相机相对车体的安装关系是**静态 TF**，所以无论选哪个参考系，二者的相对位姿都不变；变化的只是"相机相对于所选基准的位置"。

---

## 6. 任务 4：Gazebo 四轮车与 rosbag 回放

### 6.1 文件

- `urdf/four_wheel_car.xacro`：底盘 box 0.40×0.25×0.10，四个圆柱轮（半径 0.05、宽 0.04），四个 `continuous` 关节，`axis="0 1 0"`；
- `worlds/week3.world`：空世界（`sun` + `ground_plane`）；
- `launch/gazebo_car.launch`：启动 Gazebo、加载 world、用 `xacro` 生成 `robot_description`、`spawn_model` 把小车的模型放到 (0,0,0.1)。

### 6.2 驱动插件

URDF 里的 `<gazebo>` 块：

```xml
<plugin name="skid_steer_drive_controller" filename="libgazebo_ros_skid_steer_drive.so">
  <updateRate>50.0</updateRate>
  <robotNamespace>/</robotNamespace>
  <leftFrontJoint>front_left_wheel_joint</leftFrontJoint>
  <rightFrontJoint>front_right_wheel_joint</rightFrontJoint>
  <leftRearJoint>rear_left_wheel_joint</leftRearJoint>
  <rightRearJoint>rear_right_wheel_joint</rightRearJoint>
  <wheelSeparation>0.30</wheelSeparation>
  <wheelDiameter>0.10</wheelDiameter>
  <torque>20</torque>
  <commandTopic>cmd_vel</commandTopic>
  <odometryTopic>odom</odometryTopic>
  <odometryFrame>odom</odometryFrame>
  <odometrySource>world</odometrySource>
  <robotBaseFrame>base_link</robotBaseFrame>
  <publishTf>1</publishTf>
  <publishOdomTF>true</publishOdomTF>
  <publishWheelTF>true</publishWheelTF>
  <publishWheelJointState>true</publishWheelJointState>
</plugin>
```

**为什么用 skid_steer 插件**：它支持四个轮关节，订阅 `/cmd_vel`（Twist）、发布 `/odom`，并负责把里程计转成 TF。参数里的四个关节名必须与 URDF 中的 `joint name` 完全一致，否则插件加载失败。

### 6.3 启动与控制

```bash
roslaunch beginner_tutorials gazebo_car.launch
```

![Gazebo 中的四轮车](images/w3-09-gazebo-car.png)

另开终端：

```bash
rosrun teleop_twist_keyboard teleop_twist_keyboard.py
```

用 `i/j/k/l` 控制（**不要按 `q/z/w/x/e/c`**，那是改速度倍率的键，按多了速度会被放大到几百 m/s，小车直接弹飞）。

![键盘控制小车](images/w3-10-teleop-car.png)

### 6.4 录制 rosbag

```bash
cd ~/catkin_ws/bags
rosbag record -O week3.bag /cmd_vel /odom /tf /tf_static
```

让小车前进、转弯、停车，录 20–30 秒后 `Ctrl+C`，查看：

```bash
rosbag info week3.bag
```

![rosbag info](images/w3-11-rosbag-info.png)

本次录到 47.1 s、2652 条消息：`/cmd_vel` 297 条、`/odom` 2354 条、`/tf_static` 1 条。

### 6.5 回放

1. 关闭 Gazebo、teleop 及所有发布 odom/tf 的节点，**保留 roscore**；
2. `rosparam set /use_sim_time true`；
3. 打开 RViz，Fixed Frame = `odom`，Add **TF**，Add **Odometry**（Topic `/odom`，Keep = 1000）；
4. 回放：

```bash
rosbag play --clock ~/catkin_ws/bags/week3.bag
```

![回放中的 RViz](images/w3-12-rviz-replay.png)

**本次实际情况**：`week3.bag` 里没有 `/tf` 消息（skid_steer 插件只发布了 `/odom`，没有广播 `odom → base_link` 的 TF），所以回放时 RViz 显示 `No TF data`，Odometry 数据能收到但坐标轴无法显示。解决方式是增加一个 `/odom → TF` 的桥接节点（`scripts/odom_to_tf.py`），重新录制一次带 `/tf` 的 bag；本次时间所限未重录，报告中如实说明。

回放时仿真时钟来自 `rosbag play --clock`：它把 bag 里记录的 `/clock` 发布出来，RViz 的 ROS Time 才会走。

---

## 7. 问题排查

| 现象 | 原因 | 怎么判断 | 解决 |
|---|---|---|---|
| `rospack Error: package 'beginner_tutorials' not found` | 新终端没加载工作空间 | `echo $ROS_PACKAGE_PATH` 不含 `catkin_ws` | 每个新终端先 `source ~/catkin_ws/devel/setup.bash` |
| `import beginner_tutorials.srv` 失败 | 服务类型没生成 | `rossrv show` 报错 | 检查 `package.xml`/`CMakeLists.txt`，重新 `catkin_make` 并 source |
| `from: can't read /var/mail/...`、`import: command not found` | 文件被 bash 执行（shebang 丢失/损坏/CRLF） | `head -1 脚本` 不是 `#!/usr/bin/env python3` | 重写文件，`sed -i 's/\r$//'`，再 `chmod +x` |
| 多个 teleop 报 `new node registered with same name` | 同名节点后启动的顶掉先启动的 | 另一个终端打印 `Shutdown request received` | 只保留一个 teleop（或用 `anonymous=True`） |
| 小车不动、速度变成几百 m/s | teleop 的 `q/z` 把速度倍率放大 | teleop 终端显示 `speed 167.46` | 重启 teleop 重置为 `speed 0.5`，只用 `i/j/k/l` |
| `task2.launch` 找不到 | launch 文件没放进行为包 | `ls launch/` 没有该文件 | 从共享文件夹复制到 `launch/` 后再 `roslaunch` |
| `Unable to communicate with master` | roscore 没运行 | `ps aux | grep ros` | 先 `roscore`，或直接 `roslaunch` 让它自动起 master |
| Gazebo 报 `Could not resolve host fuel.gazeboson.org` | Gazebo 访问在线资源超时 | 报错但 model 仍加载 | 可忽略，本地 world 不受影响 |
| 回放时 RViz 显示 `No TF data` | bag 里没有 `/tf` | `rosbag info` 的 topics 列表 | 加 `odom_to_tf.py` 后重新录制 |

---

## 8. 提交前自检

- [ ] `srv/AddTwoInts.srv`、两个服务脚本、`package.xml`、`CMakeLists.txt` 已修改
- [ ] `scripts/pose_to_tf.py`、`odom_to_tf.py`
- [ ] `launch/static_tf.launch`、`task2.launch`、`gazebo_car.launch`
- [ ] `urdf/four_wheel_car.xacro`、`worlds/week3.world`
- [ ] `frames.pdf` 位于 `week3/` 根目录
- [ ] `.bag` 位于 `bags/`，`rosbag info` 截图已附
- [ ] 四张任务截图齐全：服务端/客户端、TF 树、RViz 两种参考系、Gazebo 与回放
- [ ] 图片统一放在 `images/`，报告用相对路径引用
- [x] 文件名 `team4_何纳川_week3_final.md`（周五已交 draft，周日提交 final）
- [ ] GitHub 仓库新建 `week3/` 目录上传；同一份打包发给组长汇总

---

## 9. 原理补充

### 9.1 服务 vs 话题

| | 话题（Topic） | 服务（Service） |
|---|---|---|
| 通信方式 | 发布/订阅，单向、持续 | 请求/响应，双向、一次 |
| 同步性 | 异步 | 调用会等响应 |
| 典型用途 | 传感器数据、控制指令 | 计算、查询、命令执行 |

### 9.2 TF 树

- TF 是一棵**树**：每个坐标系只能有一个父坐标系，`view_frames.py` 会检查这一点；
- `tf2_ros` 有两个工具：`TransformBroadcaster`（发布）与 `TransformListener`/`tf_echo`（查询）；
- 静态变换用 `static_transform_publisher`，只在启动时发一次并持续重发，所以 `tf_echo` 显示 `At time 0.000`；
- `odom` 是里程计坐标系，会随累积误差漂移；`base_link` 是车体坐标系，与传感器安装关系固定。

### 9.3 仿真与 rosbag

- Gazebo 插件把物理仿真结果转成 ROS 话题：`/clock`（仿真时间）、`/odom`（里程计）、`/tf`（坐标变换）；
- `rosbag record` 把话题按时间保存；`rosbag play --clock` 回放时把 bag 内的 `/clock` 发布，配合 `/use_sim_time true`，RViz 就按录制时的时钟回放；
- `--clock` 与 `use_sim_time` 必须配套，否则 RViz 用的是现实时间，消息会被认为"来自未来/过去"而丢弃。
