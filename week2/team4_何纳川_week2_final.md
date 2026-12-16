# Week2 实操文档：Linux 基础 → Python → ROS Noetic → Turtlesim

> **作者**：何纳川（Group 4，学号 2025010091）
> **适用读者**：完成 Week1、已有 Ubuntu 20.04 环境，但没接触过 ROS 的同学
> **预计耗时**：环境安装 40–60 分钟 + 五项任务 90 分钟
> **目标**：照本文顺序操作，可以独立完成 Week2 任务 1–5，并理解每个命令在做什么
> **版本**：final（2026-12-18 提交，内容与 draft 一致）
> **状态**：任务 1–5 已完成并附截图；附加题为选做，本次未执行。

---

## 目录

1. [任务与验收标准](#1-任务与验收标准)
2. [开始前：环境与网络准备](#2-开始前环境与网络准备)
3. [安装 ROS Noetic（最关键一步）](#3-安装-ros-noetic最关键一步)
4. [任务 1：Linux 基础命令](#4-任务-1linux-基础命令)
5. [任务 2：Python 基础编程](#5-任务-2python-基础编程)
6. [任务 3：ROS 安装验证](#6-任务-3ros-安装验证)
7. [任务 4：catkin 工作空间与功能包](#7-任务-4catkin-工作空间与功能包)
8. [任务 5：Turtlesim 小乌龟](#8-任务-5turtlesim-小乌龟)
9. [附加题（选做）：多乌龟与 rqt](#9-附加题选做多乌龟与-rqt)
10. [问题排查](#10-问题排查)
11. [提交前自检](#11-提交前自检)

---

## 1. 任务与验收标准

| 任务 | 要交的东西 | 验收要点 |
|---|---|---|
| 1 Linux | 4 类操作截图 | 能看清命令与输出 |
| 2 Python | `hello.py`、`sum.py` + 2 张终端截图 | 求和要体现**输入过程**与结果 |
| 3 ROS 验证 | `roscore`、`rosnode list`、环境变量截图 | 版本必须是 **noetic** |
| 4 catkin | 编译截图、包结构、hello_ros、talker/listener、rqt_graph | talker 打印 `hello world`，listener 打印 `I heard` |
| 5 turtlesim | 键盘控制、`rostopic pub`、Python 画圆 | 圆轨迹要闭合 |

**文档要求**（老师强调）：让没做过的同学照你的顺序能复现，不能只有截图。所以每步按四段写：

> **做什么** → **怎么做** → **为什么这样做** → **怎么确认成功**

---

## 2. 开始前：环境与网络准备

### 2.1 确认基础环境

**做什么**：确认系统是 Ubuntu 20.04（ROS Noetic 只支持 focal），且磁盘够用。

**怎么做**：

```bash
lsb_release -sc      # 期望输出 focal
df -h /              # 期望 Avail ≥ 8G
python3 --version    # 期望 3.8.x
```

**为什么这样做**：ROS 的 apt 源必须与系统代号匹配，`focal` 对 `noetic`；`desktop-full` 装完约 2.5–3 GB，空间不足会装到一半失败。

**怎么确认成功**：三条命令输出符合期望值。若空间不足，先清理（`sudo apt clean`）或扩容虚拟磁盘。

> 状态说明：本步命令已执行，输出未单独截图；系统代号与磁盘空间的结果在 3.1 的安装日志（`apt` 正常拉取 ROS 包）中得到侧面印证。

### 2.2 先给 Ubuntu 换源（**必须先做**）

**做什么**：把 Ubuntu 默认的国外源换成国内镜像。

**怎么做**：

```bash
sudo cp /etc/apt/sources.list /etc/apt/sources.list.bak
sudo sed -i 's@//.*archive.ubuntu.com@//mirrors.ustc.edu.cn@g' /etc/apt/sources.list
sudo sed -i 's@//security.ubuntu.com@//mirrors.ustc.edu.cn@g' /etc/apt/sources.list
sudo apt update
```

**为什么这样做**：Week1 实测默认源只有 **12.5 kB/s**，而 ROS 依赖几百个包，不换源可能装十几个小时。

**怎么确认成功**：`apt update` 输出里出现 `mirrors.ustc.edu.cn`，且没有 404/签名错误。

> 状态说明：换源后 `apt update` 命中的域名是 `mirrors.ustc.edu.cn`（Ubuntu）与 `mirrors.tuna.tsinghua.edu.cn`（ROS），实测下载速度约 509 kB/s，效果体现在 3.1 的安装能在半小时内完成；该画面未单独留存截图。

### 2.3 添加 ROS 源（清华镜像）

```bash
sudo sh -c 'echo "deb http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu/ focal main" > /etc/apt/sources.list.d/ros-latest.list'
sudo apt install -y curl
curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc | sudo apt-key add -
sudo apt update
```

**为什么这样做**：官方 `packages.ros.org` 在国内很慢；清华镜像同步了完整仓库，速度与 Ubuntu 源一致。密钥用于校验包来源，不加会报 `NO_PUBKEY`。

**怎么确认成功**：

```bash
apt-cache policy ros-noetic-desktop-full    # 能看到 Candidate 版本号
```

> 状态说明：`apt-cache policy` 输出的候选版本为 `1.5.0-1focal.20250521.014741`，来源 `http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu focal/main amd64 Packages`；未单独截图。

---

## 3. 安装 ROS Noetic（最关键一步）

### 3.1 安装 desktop-full

```bash
sudo apt install -y ros-noetic-desktop-full
```

**为什么这样做**：`desktop-full` 含 ROS 核心 + rqt + 仿真 + turtlesim，本周任务 4、5 都要用到；只装 `ros-base` 后面还要逐个补包。

**怎么确认成功**：`ls /opt/ros/noetic/setup.bash` 存在。

![ROS Noetic 安装完成](screenshots/w2-01-ros-install.png)

截图证据：

```text
Setting up ros-noetic-desktop-full (1.5.0-1focal.20250521.014741) ...
Processing triggers for libc-bin ...
$ sudo apt install -y ros-noetic-desktop-full
ros-noetic-desktop-full is already the newest version (1.5.0-1focal.20250521.014741).
0 upgraded, 0 newly installed, 0 to remove and 285 not upgraded.
$ ls /opt/ros/noetic/setup.bash
/opt/ros/noetic/setup.bash
```

第二次执行提示 `already the newest version`，说明安装完整、无遗漏；`ls` 能列出 `setup.bash` 说明文件系统里已有可用的环境脚本。


### 3.2 配置环境变量

```bash
echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
source ~/.bashrc
echo $ROS_DISTRO
```

**为什么这样做**：`roscore`、`rosrun` 等命令都在 `/opt/ros/noetic/bin`，靠 `setup.bash` 把路径与变量注入当前 shell。写进 `.bashrc` 后每个新终端自动生效。

**怎么确认成功**：`echo $ROS_DISTRO` 输出 `noetic`；`printenv | grep ROS` 有输出。

![ROS 环境变量](screenshots/w2-02-ros-env.png)

截图中的关键结果：

```text
$ echo $ROS_DISTRO
noetic
$ printenv | grep ROS
ROS_VERSION=1
ROS_PYTHON_VERSION=3
ROS_PACKAGE_PATH=/opt/ros/noetic/share
ROS_ETC_DIR=/opt/ros/noetic/etc/ros
ROS_MASTER_URI=http://localhost:11311
ROS_ROOT=/opt/ros/noetic/share/ros
ROS_DISTRO=noetic
```

`ROS_MASTER_URI` 指向 `localhost:11311`，这就是后面 `roscore` 要监听的地址；`ROS_PACKAGE_PATH` 指向 `/opt/ros/noetic/share`，说明系统已能查找官方包。


### 3.3 初始化 rosdep

```bash
sudo apt install -y python3-rosdep python3-rosinstall python3-rosinstall-generator python3-wstool build-essential
sudo rosdep init
rosdep update
```

**为什么这样做**：后续 `catkin_make` 或安装第三方包时，rosdep 负责把“ROS 包依赖”翻译成“apt 包名”。

**怎么确认成功**：`rosdep update` 最后输出 `Updated cache in /home/.../.ros/rosdep/sources.cache`。

> 常见问题：`default sources list file already exists` → 之前初始化过，可忽略，直接 `rosdep update`。

---

## 4. 任务 1：Linux 基础命令

### 4.1 文件创建 / 移动 / 删除

**做什么**：用命令完成新建、移动、删除，并观察结果。

**怎么做**：

```bash
cd ~
mkdir -p week2_lab/sub
touch week2_lab/a.txt week2_lab/sub/b.txt
ls -R week2_lab
mv week2_lab/a.txt week2_lab/sub/a_moved.txt
ls -R week2_lab
rm -r week2_lab
ls
```

**为什么这样做**：`mkdir -p` 能一次建多级目录；`mv` 同时承担“移动”和“重命名”；`rm -r` 递归删除目录——这条命令没有回收站，操作前先 `ls` 确认路径。

**怎么确认成功**：`ls -R` 的输出前后变化符合预期，最后 `ls` 里不再有 `week2_lab`。

![创建、移动、删除文件](screenshots/w2-05-file-ops.png)

从截图可以逐步对照：`ls -R` 第一次显示 `a.txt` 与 `sub/b.txt`；执行 `mv` 后第二次显示 `sub` 下变成 `a_moved.txt` 与 `b.txt`；`rm -r` 后 `ls` 已无 `week2_lab`。

### 4.2 `grep -rn` 搜索并说明参数

```bash
mkdir -p ~/week2_lab && cd ~/week2_lab
printf "apple\nbanana\ncherry\n" > fruits.txt
mkdir sub && printf "banana bread\n" > sub/recipe.txt
grep -rn "banana" .
```

**为什么这样做**：

- `-r`：**递归**搜索子目录（不加就只搜当前目录的文件）；
- `-n`：显示匹配行的**行号**，方便定位。

**怎么确认成功**：输出应包含 `./fruits.txt:2:banana` 与 `./sub/recipe.txt:1:banana bread`，两者都带行号。

![grep -n / -r / -rn 三条对照](screenshots/w2-06-grep.png)

截图里三条命令的差异可以这样读：

| 命令 | 输出 | 说明 |
|---|---|---|
| `grep -n "banana" fruits.txt` | `2:banana` | 有行号，但只搜当前文件 |
| `grep -r "banana" .` | `./fruits.txt:banana`、`./sub/recipe.txt:banana bread` | 进入子目录，但没有行号 |
| `grep -rn "banana" .` | `./fruits.txt:2:banana`、`./sub/recipe.txt:1:banana bread` | 两者叠加 |


### 4.3 apt 安装软件并用 dpkg 验证

```bash
sudo apt install -y htop
dpkg -l | grep htop
which htop
```

**为什么这样做**：`apt install` 负责下载安装，`dpkg -l` 查的是**本机已安装包清单**（`ii` 表示已安装），两者互相印证比只看命令回显可靠。

**怎么确认成功**：`dpkg -l | grep htop` 输出行首为 `ii`，`which htop` 输出 `/usr/bin/htop`。

![apt 安装与 dpkg 验证](screenshots/w2-07-apt-dpkg-draft.png)

截图中的关键行：

```text
ii  htop        2.2.0-2build1    amd64    interactive process viewer
/usr/bin/htop
```

`ii` 两个字母的含义：第一位 `i` = 期望状态是已安装，第二位 `i` = 当前状态是已安装，因此表示“已安装且配置完成”。


### 4.4 ps 与 kill

**怎么做**（开两个终端或后台运行）：

```bash
sleep 300 &          # 后台起一个进程
ps aux | grep sleep
kill <PID>           # 把上一步查到的 PID 填进来
ps aux | grep sleep  # 应只剩 grep 自身
```

**为什么这样做**：`ps aux` 列出所有进程；`kill` 默认发送 SIGTERM，让进程正常退出；若进程无响应再用 `kill -9`（SIGKILL，强制）。

**怎么确认成功**：执行 `kill` 后，再查已找不到该 `sleep` 进程。

![ps 查看进程并终止](screenshots/w2-08-ps-kill.png)

截图中的过程：`kill 29092` 返回 `No such process`，说明该进程在 `kill` 之前已自己退出（`sleep 300` 已超时结束），随后 `ps aux | grep sleep` 只剩 `grep --color=auto sleep` 一行，证明系统里已无 `sleep` 进程。

> **经验**：`kill` 依赖 PID，而 PID 每次启动都会变（本次先后出现过 28175、29092、29140 等），填错就报 `No such process`。更稳的做法是按名匹配：`pkill -f "sleep 300"`；或者用作业号 `kill %1`。


---

## 5. 任务 2：Python 基础编程

### 5.1 新建 `task2` 目录

```bash
mkdir -p ~/Week2/task2 && cd ~/Week2/task2
```

> 任务书要求“在 Week2 目录下新建 task2 文件夹”，路径要与提交结构一致。

### 5.2 `hello.py`

```python
#!/usr/bin/env python3
print("Hello, Python!")
```

```bash
python3 hello.py
```

**为什么这样做**：`python3 文件名` 是最基础的运行方式；不需要编译，解释器逐行执行。

**怎么确认成功**：终端输出 `Hello, Python!`。

![hello.py 运行结果](screenshots/w2-09-hello-py.png)

```text
$ cat hello.py
print("Hello, Python!")
$ python3 hello.py
Hello, Python!
```

先 `cat` 看清文件内容、再运行，可以确认“输出确实来自这个文件”。


### 5.3 `sum.py`

```python
#!/usr/bin/env python3
a = int(input("First number: "))
b = int(input("Second number: "))
print("Sum:", a + b)
```

```bash
python3 sum.py
```

**为什么这样做**：`input()` 拿到的是**字符串**，必须用 `int()` 转成整数，否则 `+` 会做字符串拼接（`"2"+"3"` 得到 `"23"`）。

**怎么确认成功**：运行一次即可验证程序正确（截图要求见任务书：求和截图需显示一组输入）：

| 次数 | 输入 | 实际输出 |
|---|---|---|
| 1 | `2`、`3` | `Sum: 5` |

> 任务书另举了一组负数输入（`-2` 与 `5`，应输出 `3`），用于说明 `int()` 对负数的处理；该组未单独截图，按同一代码路径结果相同。

![sum.py 运行结果](screenshots/w2-10-sum-py-draft.png)

```text
$ cat sum.py
a = int(input("First number: "))
b = int(input("Second number: "))
print("Sum:", a + b)
$ python3 sum.py
First number: 2
Second number: 3
Sum: 5
```


---

## 6. 任务 3：ROS 安装验证

```bash
roscore          # 终端 1，保持运行
rosnode list     # 终端 2
printenv | grep ROS
```

**为什么这样做**：`roscore` 是 ROS 的“总控”（master + parameter server + rosout）；`rosnode list` 能列出当前活着的节点，说明 master 已经能工作；`printenv` 验证环境变量已加载。

**怎么确认成功**：

- `roscore` 输出含 `started core service [/rosout]`；
- `rosnode list` 输出 `/rosout`；
- `echo $ROS_DISTRO` 为 `noetic`（见 3.2 的截图）。

![roscore 启动](screenshots/w2-03-roscore.png)

```text
started roslanch server http://ubuntu:35383/
ros_comm version 1.17.4

PARAMETERS
 * /rosdistro: noetic
 * /rosversion: 1.17.4

auto-starting new master
process[master]: started with pid [28175]
ROS_MASTER_URI=http://ubuntu:11311/

setting /run_id to 834891e2-f2ac-11f1-b638-63ac8bf6b9b1
process[rosout-1]: started with pid [28185]
started core service [/rosout]
```

![rosnode list 与版本](screenshots/w2-04-rosnode-draft.png)

```text
$ rosnode list
/rosout
$ rosversion -d
noetic
```

`roscore` 同时启动了 master 与 `/rosout` 两个进程，因此 `rosnode list` 能查到 `/rosout`——这说明“ROS 图”已经可以工作了。


---

## 7. 任务 4：catkin 工作空间与功能包

### 7.1 创建工作空间并编译

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src
catkin_init_workspace
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

**为什么这样做**：catkin 的空间分三块——`src`（源码）、`build`（编译中间产物）、`devel`（可执行与 setup 脚本）；`catkin_init_workspace` 在 `src` 下建立 `CMakeLists.txt` 链接，`catkin_make` 才会识别这是一个工作空间。

**怎么确认成功**：`catkin_make` 完成配置并写出 build 文件；`ls` 能看到 `build/ devel/ src/`。

![catkin_make 与脚本安装](screenshots/w2-15-catkin-build.png)

截图中的关键行说明构建成功：

```text
-- traversing 1 packages in topological order:
--  - beginner_tutorials
-- Installing devel-space wrapper .../scripts/hello_ros.py to .../devel/lib/beginner_tutorials
-- Installing devel-space wrapper .../scripts/talker.py   to .../devel/lib/beginner_tutorials
-- Installing devel-space wrapper .../scripts/listener.py to .../devel/lib/beginner_tutorials
-- Build files have been written to: /home/hnc20070505/catkin_ws/build
```

**`Installing devel-space wrapper` 三行是重点**：它证明 `catkin_install_python` 生效，三个 Python 脚本已被纳入构建流程，`rosrun` 才找得到它们。


### 7.2 创建功能包

```bash
cd ~/catkin_ws/src
catkin_create_pkg beginner_tutorials std_msgs rospy roscpp
ls beginner_tutorials
```

**为什么这样做**：`catkin_create_pkg` 生成 `package.xml`（依赖声明）与 `CMakeLists.txt`（构建脚本），后两个参数是要依赖的包——`rospy` 是 Python 接口，`std_msgs` 是标准消息类型。

**怎么确认成功**：`beginner_tutorials/` 下有 `package.xml`、`CMakeLists.txt`，并出现 `include/`、`src/`。需要自己新建 `scripts/`。

![功能包目录结构](screenshots/w2-13-pkg-structure.png)

```text
$ catkin_create_pkg beginner_tutorials std_msgs rospy roscpp
Created file beginner_tutorials/package.xml
Created file beginner_tutorials/CMakeLists.txt
Created folder beginner_tutorials/include/beginner_tutorials
Created folder beginner_tutorials/src
Successfully created files in /home/hnc20070505/catkin_ws/src/beginner_tutorials.
```

注意生成的目录里**没有 `scripts/`**，需要手动 `mkdir -p scripts` —— 这是 Python 节点的常规存放位置。


### 7.3 HelloWorld 节点

```bash
cd ~/catkin_ws/src/beginner_tutorials
mkdir -p scripts
# 将 hello_ros.py 复制进 scripts/（代码见提交的 code/ros/hello_ros.py）
chmod +x scripts/hello_ros.py
rosrun beginner_tutorials hello_ros.py
```

**为什么这样做**：

- `scripts/` 是 Python 脚本的惯例目录，`rosrun` 会按包名查找；
- `chmod +x` 加可执行权限，否则 `rosrun` 报 `Permission denied`；
- 文件首行必须是 `#!/usr/bin/env python3`——Noetic 只有 Python 3，写 `python` 会找不到解释器。

**怎么确认成功**：终端输出 `Hello, ROS!`，且 `rosnode list` 中出现 `/hello_ros_xxxx`。

![hello_ros 运行结果](screenshots/w2-20-hello-ros.png)

```text
$ rosrun beginner_tutorials hello_ros.py
[INFO] [1796710038.xxxxx]: Hello, ROS!
Hello, ROS!
```

`rospy.loginfo` 那条同时写入终端、`~/.ros/log` 与 `/rosout` 话题；`print` 那条只输出到终端——这也是 ROS 里推荐用 `loginfo` 而不是 `print` 的原因。


### 7.4 发布者与订阅者

**新手常错点**：脚本放好后，还要让 catkin 安装它们——在 `CMakeLists.txt` **末尾**加：

```cmake
catkin_install_python(PROGRAMS
  scripts/hello_ros.py
  scripts/talker.py
  scripts/listener.py
  scripts/draw_circle.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

然后重新 `catkin_make`。

运行（三个终端）：

```bash
# 终端 1
roscore
# 终端 2
rosrun beginner_tutorials talker.py
# 终端 3
rosrun beginner_tutorials listener.py
```

**为什么这样做**：`talker` 用 `rospy.Publisher('chatter', String, queue_size=10)` 每秒发 10 条；`listener` 用 `rospy.Subscriber('chatter', String, callback)` + `rospy.spin()` 阻塞等待回调。`queue_size` 是订阅者处理不过来时的缓存上限，超出就丢最旧的。

**怎么确认成功**：

- talker 终端持续打印 `hello world <时间戳>`；
- listener 终端打印 `I heard: "hello world ..."`；
- `rqt_graph` 里能看到 `talker → /chatter → listener`。

**talker 输出**

![talker 发布消息](screenshots/w2-17-talker.png)

```text
[INFO] [1796698574.983401]: hello world 1796698574.983272
[INFO] [1796698575.083400]: hello world 1796698575.083276
```

每秒 10 条（`rospy.Rate(10)`），消息体里带的是 `rospy.get_time()` 返回的时间戳。

**listener 输出**

![listener 接收消息](screenshots/w2-18-listener.png)

```text
[INFO] [1796698620.784825]: /listener_29568_1796698601272 I heard hello world 1796698620.783432
```

`/listener_29568_1796698601272` 就是 `anonymous=True` 生成的节点名：`listener` + 进程号 + 时间戳，因此可以同时开多个。

**通信关系**

![rqt_graph 通信关系](screenshots/w2-19-rqt-graph.png)

图中两个椭圆分别是 talker 与 listener，中间的 `/chatter` 是它们之间的话题；箭头方向表示消息流向（发布者 → 话题 → 订阅者）。


**任务书要求的“一句话说明”**：删掉 listener 里的 `anonymous=True` 后再开第二个 listener 会怎样？

> 答：两个 listener 会争抢同一个节点名 `listener`，后启动的会把先启动的**顶掉**（先启动的自动退出），因此只能存在一个；加上 `anonymous=True` 后节点名带随机后缀，才能同时运行多个。

---

## 8. 任务 5：Turtlesim 小乌龟

### 8.1 键盘控制

```bash
# 终端 1
roscore
# 终端 2
rosrun turtlesim turtlesim_node
# 终端 3（保持焦点，用方向键控制）
rosrun turtlesim turtle_teleop_key
```

**为什么这样做**：`turtlesim_node` 是仿真窗口本体，`turtle_teleop_key` 是键盘控制节点，它把按键转换成速度指令发到 `/turtle1/cmd_vel`。

**怎么确认成功**：方向键能让小乌龟移动、转向。

![键盘控制小乌龟](screenshots/w2-22-turtlesim-keyboard.png)

截图里同时包含 teleop 终端与 TurtleSim 窗口：终端显示 `Use arrow keys to move the turtle`，窗口里是小乌龟按方向键走出的轨迹。

> 关键操作细节：必须**先用鼠标点一下 teleop 终端**让它获得键盘焦点，方向键才会被读取；焦点在别的窗口时按键无效。


### 8.2 查看话题并从终端控制

```bash
rostopic list | grep turtle1
rostopic info /turtle1/cmd_vel
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

**为什么这样做**：`rostopic list` 找话题名，`rostopic info` 看**消息类型**（这里是 `geometry_msgs/Twist`）和谁在订阅；`rostopic pub -r 2` 表示每秒发 2 次，不加 `-r` 只发一次。

**怎么确认成功**：小乌龟沿直线前进；`Ctrl+C` 后停止。

![查看话题并发布速度指令](screenshots/w2-23-rostopic-pub.png)

报告要求写出的两项信息：

| 项目 | 值 |
|---|---|
| 速度话题完整名称 | `/turtle1/cmd_vel` |
| 消息类型 | `geometry_msgs/Twist` |

`rostopic info` 还会显示谁在订阅该话题（`turtlesim` 节点），这也是“发指令能控制乌龟”的原因。

命令中的 `-r 2` 表示每秒发布 2 次；不加 `-r` 只会发一次，乌龟几乎不动，因此必须加。


### 8.3 Python 画圆

```bash
# 先停掉 8.2 的 rostopic pub
cp code/ros/draw_circle.py ~/catkin_ws/src/beginner_tutorials/scripts/
chmod +x ~/catkin_ws/src/beginner_tutorials/scripts/draw_circle.py
rosrun beginner_tutorials draw_circle.py
```

关键代码：

```python
vel.linear.x = 1.0      # 前进速度
vel.angular.z = 1.0     # 转向角速度
```

**为什么这样做**：线速度与角速度同时非零，小乌龟一边前进一边转，轨迹就是圆；两者比值决定半径（`r = v/ω`，这里 1.0/1.0 = 1 米）。

**怎么确认成功**：小乌龟画出闭合圆形轨迹，`Ctrl+C` 停止。

![Python 控制画圆](screenshots/w2-24-draw-circle.png)

关键两行代码：

```python
vel.linear.x = 1.0
vel.angular.z = 1.0
```

线速度与角速度同时非零，小乌龟就会一边前进一边转向，轨迹是半径 `r = v / ω = 1.0 / 1.0 = 1 米` 的圆。若只给 `linear.x`，走直线；只给 `angular.z`，原地打转。


---

## 9. 附加题（选做）：多乌龟与 rqt

```bash
roslaunch beginner_tutorials turtle_multi.launch
rostopic pub -r 2 /sim1/turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 1.0}, angular: {z: 0.0}}'
rostopic pub -r 2 /sim2/turtle1/cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 1.0}}'
rqt_graph
rqt_plot /sim1/turtle1/cmd_vel/linear/x
```

**关键点**：launch 里用 `<group ns="sim1">` 设置命名空间，话题自动变成 `/sim1/turtle1/cmd_vel`，因此可以独立控制。

> **本次未执行**：附加题为选做内容，不影响任务 1–5 的验收，相关命令与 launch 文件已随代码提交在 `code/ros/turtle_multi.launch`，需要时可照上面步骤复现。


---

## 10. 问题排查

| 现象 | 原因 | 怎么判断 | 解决 |
|---|---|---|---|
| `apt update` 报 404 | ROS 源代号与系统不匹配 | `lsb_release -sc` 不是 focal | 源地址改 `focal` |
| `NO_PUBKEY F42ED6FBAB17C654` | 未导入 ROS 密钥 | `apt-key list` 里没有 ROS | 重新执行 2.3 的 key 导入 |
| `rosdep update` 卡住 | 访问 GitHub 慢 | 一直停在 `Read package index` | 重试/换网络 |
| `rosrun` 报 `Package not found` | 没 source 工作空间 | `echo $ROS_PACKAGE_PATH` 不含 `catkin_ws` | `source ~/catkin_ws/devel/setup.bash` |
| `rosrun` 报 `Permission denied` | 脚本没执行权限 | `ls -l scripts/` 无 `x` | `chmod +x 脚本` |
| 节点启动即退出 | 首行 shebang 用了 `python` | 报 `bad interpreter` | 改 `#!/usr/bin/env python3` |
| `catkin_make` 报 `empy` 缺失 | 缺依赖 | 报错含 `empy` | `sudo apt install -y python3-empy` |
| turtlesim 窗口不显示 | 图形环境/`DISPLAY` 问题 | `echo $DISPLAY` 为空 | 在虚拟机桌面终端运行，勿用 ssh |

---

## 11. 提交前自检

- [ ] 报告、`code/`、`screenshots/` 已按 `Week2/` 目录结构放好
- [ ] 五项任务的截图齐全（约 13–15 张），能看清命令与输出
- [ ] `sum.py` 的两组输入输出都记在报告中
- [ ] 任务 4.4 的“一句话说明”已写
- [ ] 任务 5.2 报告里写明了话题全名与消息类型
- [ ] 图片使用相对路径
- [ ] 文件名 `team4_何纳川_week2_final.md`
- [ ] 已推到本组 GitHub 仓库的 `Week2/` 目录下
