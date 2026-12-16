# Week1 实操文档：从零搭建 Ubuntu 20.04 开发环境并完成首次 Git 提交

> **作者**：何纳川（Group 4，学号 2025010091）
> **版本**：final（2026-12-08 提交，内容与 draft 一致）
> **适用读者**：没有接触过 Linux、没有装过双系统、没用过 Git 的同学
> **预计耗时**：1.5–2 小时（下载 ISO 的时间另计）
> **目标**：读完后，你可以独立完成 Week1 的三项任务——搭好 Ubuntu 环境、跑通 C++ Hello World、用 Git 把代码提交到远程仓库
> **最终产出**：一个可运行 Ubuntu 的虚拟机（或用 U 盘装好的双系统）、一份 Hello World 源码、一个 GitHub 仓库

---

## 目录

1. [先读这一段：任务与验收标准](#1-先读这一段任务与验收标准)
2. [动手前的准备清单](#2-动手前的准备清单)
3. [路线选择：你有 U 盘吗](#3-路线选择你有-u-盘吗)
4. [实操 A：用虚拟机完成（本次采用）](#4-实操-a用虚拟机完成本次采用)
5. [实操 B：真机双系统（有 U 盘时选这条）](#5-实操-b真机双系统有-u-盘时选这条)
6. [遇到问题怎么查](#6-遇到问题怎么查)
7. [提交前自检清单](#7-提交前自检清单)
8. [原理补充：为什么这样做](#8-原理补充为什么这样做)

---

## 1. 先读这一段：任务与验收标准

本周要交三样东西，缺任何一项都会扣分：

| 任务 | 交付物 | 验收要点 |
|---|---|---|
| 任务 1：安装双系统 | 安装完成截图 + 双系统启动菜单截图 + Ubuntu 桌面截图 | 截图要能看清版本、菜单两个选项 |
| 任务 2：VSCode + C++ | C/C++ 插件截图 + Hello World 运行结果截图 | 截图中要能同时看到代码与输出 |
| 任务 3：Markdown 文档 | 本文件（`.md` 源码） | 能让别人照着做完 |

**文档要求**（老师明确强调）：不是“我做了”，而是“**你照着这个顺序做，也能做成**”。所以本文每个步骤都按下面四段写：

> **做什么** → **怎么做** → **为什么这样做** → **怎么确认成功**

---

## 2. 动手前的准备清单

### 2.1 硬件与软件

| 项目 | 要求 | 怎么确认 |
|---|---|---|
| 电脑 | Windows 11，C 盘剩余 ≥ 60 GB | `此电脑` → 右键 C 盘 → 属性 |
| 内存 | ≥ 8 GB（建议 16 GB） | 任务管理器 → 性能 → 内存 |
| 虚拟化 | CPU 支持 VT-x/AMD-V | 任务管理器 → 性能 → CPU → 右下角“虚拟化：已启用” |
| Ubuntu 镜像 | `ubuntu-20.04.6-desktop-amd64.iso`（约 4.15 GB） | 见 4.1 的校验方法 |
| VMware | Workstation 17.x（本次 17.6.4） | 开始菜单搜索 VMware |

### 2.2 账号

- **GitHub 账号**（任务 4 要 push）；没有的话先去 github.com 注册，邮箱验证通过即可。

### 2.3 两条必须遵守的安全规则

1. **动手前备份重要文件**：后面会涉及磁盘操作，虽然虚拟机路线不碰真实磁盘，但养成习惯；
2. **不要为了装系统关闭“内存完整性”等长期安全功能**，如果必须临时关闭，做完实验要重新打开。

---

## 3. 路线选择：你有 U 盘吗

这一步决定后面走 A 还是 B，**先确认再往下看**。

| 你的情况 | 走哪条路 | 说明 |
|---|---|---|
| 有 ≥ 8 GB 的空 U 盘 | **路线 B：真机双系统** | 能拍出“Windows + Ubuntu 双系统菜单”，任务 1 最完整 |
| 没有 U 盘 | **路线 A：虚拟机**（本文实测路线） | 不需要 U 盘，2 小时可完成；代价是拍不到双系统菜单 |
| 有 U 盘但不敢动分区 | 路线 A，之后再补 B | 先用虚拟机把任务 2、3 做完，避免卡在任务 1 |

> 本文主线走 **路线 A（虚拟机）**，因为这是本次实际执行的路径，每一步都有真实截图佐证。路线 B 的完整步骤在[第 5 节](#5-实操-b真机双系统有-u-盘时选这条)作为补充。

---

## 4. 实操 A：用虚拟机完成（本次采用）

### 4.1 下载并校验 Ubuntu 镜像

**做什么**：拿到一个完整、未被篡改的 Ubuntu 20.04 镜像文件。

**怎么做**：用浏览器打开清华镜像（浏览器下载比命令行快，且不会被镜像站拦截）：

```
https://mirrors.tuna.tsinghua.edu.cn/ubuntu-releases/20.04/ubuntu-20.04.6-desktop-amd64.iso
```

下载完成后，在 **PowerShell** 里校验（把路径换成你的实际路径）：

```powershell
Get-FileHash "$env:USERPROFILE\Downloads\ubuntu-20.04.6-desktop-amd64.iso" -Algorithm SHA256
```

**为什么这样做**：ISO 有 4 GB，下载中断或镜像站被劫持都可能得到一个“看起来正常但装到一半报错”的文件。校验一次只要 30 秒，能避免后面所有玄学问题。

**怎么确认成功**：输出里的 `Hash` 必须等于官方值（可在 `https://releases.ubuntu.com/20.04/SHA256SUMS` 查）：

```
510ce77afcb9537f198bc7daa0e5b503b6e67aaed68146943c231baeaab94df1
```

文件大小同时应为 **4,351,463,424 字节**（右键属性可见）。

---

### 4.2 检查虚拟化状态（决定下一步是否要处理冲突）

**做什么**：确认 CPU 虚拟化可用，且没有被 Windows 的安全功能占用。

**怎么做**：以管理员身份打开 PowerShell，粘贴：

```powershell
$cs = Get-CimInstance Win32_ComputerSystem
"HypervisorPresent = $($cs.HypervisorPresent)"          # True 说明已有 Hyper-V/VBS 在占用
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
"VT-x firmware = $($cpu.VirtualizationFirmwareEnabled)"
```

**为什么这样做**：如果 `HypervisorPresent = True`，VMware 直接启动虚拟机会报 `VT-x is not available`。提前查出来，就不会在装到一半时被这个错误卡住。

**怎么确认成功**：

- `HypervisorPresent = False` → 直接跳到 4.4；
- `HypervisorPresent = True` → 先看 4.3。

---

### 4.3 解决 VT-x 冲突（仅 4.2 结果为 True 时需要）

**做什么**：让 VMware 和 Windows 的虚拟化功能共存。

**怎么做**（两种，选一种，都要重启）：

- **方案 1（推荐，保留系统安全功能）**：管理员 PowerShell 执行

```powershell
DISM /Online /Enable-Feature /FeatureName:HypervisorPlatform /All
```

- **方案 2（更省资源，但要临时关安全功能）**：Windows 安全中心 → 设备安全性 → 内核隔离详细信息 → 关闭「内存完整性」

**为什么这样做**：VMware 有两种运行方式——独占 VT-x（速度快，但与 Hyper-V/VBS 冲突），或改走 Windows Hypervisor Platform 接口（兼容，性能略低）。方案 1 是让 VMware 走后者。

**怎么确认成功**：重启后打开 VMware，能正常创建并启动虚拟机（不报 VT-x 错误）即成功。若仍报错，用方案 2 再试。

---

### 4.4 创建虚拟机

**做什么**：建立一个 30 GB 的虚拟电脑，参数如下。

**怎么做**：VMware → **创建新的虚拟机** → 自定义（高级）→ 安装来源选 **安装程序光盘映像文件** → 浏览到 4.1 下载的 ISO → 按下表填写：

| 配置项 | 填什么 | 为什么这么选 |
|---|---|---|
| 客户机系统 | Linux → Ubuntu 64 位 | 决定 VMware 默认给的硬件与驱动 |
| 名称 / 位置 | `Ubuntu20.04-Week1` / `C:\Users\<你>\Documents\Virtual Machines\` | C 盘空间充足；路径不要有中文和空格 |
| 磁盘大小 | **30 GB**，单个文件 | 系统约 10 GB + 开发工具 3 GB，留余量 |
| 磁盘分配 | **不勾**“立即分配所有磁盘空间” | 按需增长，不立刻吃掉 30 GB |
| SCSI 控制器 | **LSI Logic SAS** | 64 位 Linux 默认，驱动在内核里 |
| 虚拟磁盘类型 | **SCSI** | 与上面的控制器配套 |
| 处理器 | **1 × 4 核** | 宿主 24 核，给 4 核足够且不抢资源 |
| 内存 | **8192 MB** | 宿主 32 GB；低于 4 GB 桌面会卡 |
| 网络 | **NAT** | 无需额外配置即可上网，且不暴露虚拟机 |
| 显示 | 勾选 **加速 3D 图形** | GNOME 桌面不卡顿 |

**为什么这样做**：参数不是随便填的——内存决定桌面流畅度，SCSI/LSI 决定安装器能否识别磁盘，NAT 决定 `apt` 能不能联网。这些一旦装完再改，轻则重装，重则进不去系统。

**怎么确认成功**：点“完成”后，虚拟机列表出现 `Ubuntu20.04-Week1`，点“开启此虚拟机”能看到 Ubuntu 启动画面。

---

### 4.5 安装 Ubuntu（逐屏操作）

**做什么**：把 Ubuntu 装进虚拟磁盘。

**怎么做**：启动后按顺序操作，**每一屏的选择和原因都列在表里**：

| 屏幕 | 选什么 | 说明 |
|---|---|---|
| 启动菜单 | `Try Ubuntu` 或直接安装 | 先试能进桌面，说明显卡/分辨率正常 |
| Welcome | 左侧滚到 **English** → Continue | 英文界面下命令行报错可搜索，中文报错搜不到 |
| Keyboard | **English (US)** → Continue | 与后续命令输入一致 |
| Updates | **Normal installation** + 勾选第三方驱动 | 含浏览器等常用软件 |
| Installation type | **Erase disk and install Ubuntu** → Install Now | ⚠️ 只清除虚拟磁盘 |
| 确认框 | 应显示 `/dev/sda`（30.0 GB）→ Continue | **若显示几百 GB，说明磁盘没建对，立即 Back 退出** |
| Where are you | 输入 **Shanghai** → Continue | 时区影响日志时间 |
| Who are you | 用户名 `hnc20070505`，密码记牢 | 密码用于 `sudo`，忘了只能重装 |
| 安装中 | 等待 5–15 分钟，不要关机 | 屏幕可能短暂黑屏，属正常 |
| Installation Complete | **先按 PrtSc 截图**，再点 Restart Now | 这个页面只出现一次，错过无法复现 |
| 重启提示 | 直接按 **回车** | 提示移除安装介质，虚拟机自动处理 |

**为什么这样做**：`Erase disk` 听起来吓人，但在虚拟机里它只作用那块 30 GB 的虚拟磁盘；确认框里的容量就是“安全阀”——看清是 30 GB 再点，就不会误格式化真实硬盘。

**怎么确认成功**：进入桌面（左侧 dock 栏 + 顶部状态栏），此时应截图：

![Ubuntu 20.04 桌面](screenshots/03-ubuntu-desktop.png)

> **本次说明**：安装完成界面（Installation Complete）因先点了重启而未留存截图；系统版本以 4.6 的命令输出为准。双系统菜单截图因虚拟机只有一个系统，客观无法拍摄，见第 5 节说明。

---

### 4.6 首次登录与系统确认

**做什么**：确认装的是对的系统，并拿到可核验的版本信息。

**怎么做**：登录后跳过首次向导（Online Accounts → Skip；Livepatch → Next；Help → Next；Privacy → Next；Ready → Done），按 `Ctrl + Alt + T` 开终端，执行：

```bash
lsb_release -a
df -h /
```

**为什么这样做**：`lsb_release` 是“系统身份证明”，`df -h /` 能看出根分区是否真的挂载在 30 GB 的磁盘上——这两条输出比一张模糊的安装截图更有说服力。

**怎么确认成功**：

```text
Description:    Ubuntu 20.04.6 LTS
Release:        20.04
Codename:       focal

Filesystem      Size  Used Avail Use% Mounted on
/dev/sda5        29G  8.0G   20G  30% /
```

`/dev/sda5` 挂载在 `/`、容量约 29 G，说明系统已装在虚拟磁盘上，不是 Live 环境。

---

### 4.7 安装基础工具

**做什么**：装好编译与版本管理所需的软件。

**怎么做**：

```bash
sudo apt update
sudo apt install -y build-essential gdb git vim curl open-vm-tools open-vm-tools-desktop
g++ --version
git --version
```

**为什么这样做**：

- `build-essential` 提供 `gcc`/`g++`/`make`，**没有它 VSCode 也无法编译 C++**；
- `open-vm-tools-desktop` 让虚拟机支持剪贴板共享、窗口自适应，否则复制命令都困难；
- 先 `apt update` 再安装，否则可能报“找不到软件包”。

**怎么确认成功**：`g++ --version` 输出 `9.4.0`，`git --version` 输出 `2.34+`。

> **关于换源（可选优化）**：任务书列出“更换国内源”。本次未更换，仍用默认 `us.archive.ubuntu.com`，实测下载速度约 12.5 kB/s，装大软件会慢但可用。若你想提速，执行：
> ```bash
> sudo cp /etc/apt/sources.list /etc/apt/sources.list.bak
> sudo sed -i 's@//.*archive.ubuntu.com@//mirrors.ustc.edu.cn@g' /etc/apt/sources.list
> sudo apt update    # 输出中出现 mirrors.ustc.edu.cn 即生效
> ```

---

### 4.8 安装 VSCode 与 C++ 插件

**做什么**：装编辑器，并让它具备 C++ 语法与调试能力。

**怎么做**：

```bash
cd ~
curl -L -o code.deb "https://update.code.visualstudio.com/latest/linux-deb-x64/stable"
ls -lh code.deb          # 应在 90 MB 左右
sudo apt install -y ./code.deb
code --version
```

然后打开 VSCode → `Ctrl + Shift + X` → 搜索 **C/C++** → 选发行者为 **Microsoft** 的那个 → Install。

**为什么这样做**：

- 用 `curl -L -o` 而不是 `wget -o`：`-o`（小写）是“写日志”，`-O`（大写）才是“输出到文件”，这是新手最常踩的坑；
- `ls -lh` 先看大小：如果只有几 KB，说明下载到的是错误页，直接安装会失败；
- 插件必须选 Microsoft 版：扩展市场里有多个同名 C++ 扩展，装错的那个没有调试能力。

**怎么确认成功**：`code --version` 输出版本号；扩展面板里该扩展显示 **Disable/Uninstall**（表示已安装）：

![VSCode 已安装 C/C++ 扩展](screenshots/04-vscode-cpp-ext.png)

---

### 4.9 编写并运行 Hello World

**做什么**：创建源码文件，编译成可执行文件并运行。

**怎么做**（**推荐用终端创建，避免图形界面出错**）：

```bash
mkdir -p ~/week1 && cd ~/week1
cat > hello.cpp <<'EOF'
#include <iostream>

int main() {
    std::cout << "Hello, World!" << std::endl;
    return 0;
}
EOF
cat hello.cpp      # 确认内容已写入
```

```bash
g++ hello.cpp -o hello
./hello
```

**为什么这样做**：

- 用 `cat > 文件 <<'EOF'` 写文件，是为了绕开 VSCode 保存对话框——把代码粘进“文件名”框是高频事故（本文作者就踩了两次）；
- `g++ 源文件 -o 输出名` 完整走完预处理 → 编译 → 汇编 → 链接四步；
- `./hello` 的 `./` 表示“当前目录”，否则系统会去 PATH 里找同名命令。

**怎么确认成功**：终端输出 `Hello, World!`，并把代码与输出同屏截图：

![Hello World 运行结果](screenshots/05-hello-world.png)

---

### 4.10 Git 本地提交

**做什么**：把代码纳入版本控制。

**怎么做**：

```bash
cd ~/week1
git init
git config --global user.name "你的GitHub用户名"
git config --global user.email "你的GitHub邮箱或 noreply 地址"
git branch -M main
git add .
git commit -m "week1 submit"
git log --oneline
```

**为什么这样做**：

- `git init` 建的是本地仓库（`.git/` 目录），**这一步完全不需要联网**；
- `git config` 只是给提交记录标作者，不是登录凭据；
- `git add` 把改动放进**暂存区**，`git commit` 才写入版本库——理解这两层，后面所有报错都能解释；
- `git branch -M main` 把默认分支从 `master` 改名 `main`，与 GitHub 默认一致。

**怎么确认成功**：`git log --oneline` 显示一行提交，形如 `99ee730 week1 submit`。

---

### 4.11 处理编译产物：写 `.gitignore`

**做什么**：避免把 `hello` 这个可执行文件提交进仓库。

**怎么做**：

```bash
git rm --cached hello      # 从暂存区/版本库移除，磁盘文件保留
printf "hello\n*.o\n" > .gitignore
git add .gitignore
git commit -m "chore: ignore build artifacts"
```

**为什么这样做**：`hello` 是平台相关的二进制（约 17 KB），换电脑就不能用，提交它既占空间又没意义。注意 `.gitignore` **只对未跟踪文件生效**，已经提交过的必须先 `git rm --cached` 移出索引。

**怎么确认成功**：`git log --stat` 里不再出现 `hello | Bin ...`，只显示 `hello.cpp` 与 `.gitignore`。

---

### 4.12 推送到 GitHub

**做什么**：把本地仓库同步到远程。

**怎么做**：

1. 在 GitHub 网页新建仓库：名称 `week1-ubuntu`，可见性按需要选，**不要勾 README / .gitignore / license**；
2. 生成访问令牌：`Settings → Developer settings → Personal access tokens → Tokens (classic)` → 勾选 **`repo`** → 生成并复制 `ghp_...`（只显示一次）；
3. 在虚拟机终端执行：

```bash
cd ~/week1
git remote add origin https://github.com/你的用户名/week1-ubuntu.git
git push -u origin main
```

4. 提示 `Username` 填 GitHub 用户名，`Password` **粘贴 token**（终端不显示字符，属正常）。

**为什么这样做**：

- 建仓库时不能勾 README，否则远程已有提交，第一次 push 会报 `non-fast-forward`；
- GitHub 早已不支持密码推送，必须用 token 或 SSH key；
- token 权限只勾 `repo`，最小权限原则，泄露影响面小。

**怎么确认成功**：终端出现 `* [new branch] main -> main`，且 GitHub 页面能看到 `hello.cpp`：

![git log 与远程配置](screenshots/06-git-log.png)

---

## 5. 实操 B：真机双系统（有 U 盘时选这条）

> 本路线未能实际执行（本次无 U 盘），以下为按官方流程整理的步骤。若你有 U 盘，建议按此操作以拿到“双系统菜单”截图。

### 5.1 前置：三件必须先做的事

1. **暂停 BitLocker**：设置 → 隐私和安全性 → 设备加密 → 关闭（改 BIOS 后可能要求恢复密钥，没有就进不去系统）；
2. **关闭快速启动**：控制面板 → 电源选项 → 选择电源按钮的功能 → 取消“启用快速启动”；
3. **备份数据**：分区操作不可逆。

### 5.2 制作启动盘

- Rufus → 选择 ISO → **分区类型 GPT**、**目标系统 UEFI（非 CSM）** → 开始（U 盘会被清空）。

### 5.3 BIOS 设置

| 项目 | 设为 | 不设会怎样 |
|---|---|---|
| Boot Mode | UEFI | Legacy 模式下装完无法与 Windows 共存 |
| Secure Boot | Disabled | 部分显卡/驱动加载失败 |
| SATA Mode | AHCI | RST/RAID 模式下安装器看不到硬盘 |
| 启动顺序 | U 盘第一 | 直接进 Windows |

### 5.4 腾出空间

磁盘管理 → 右键 C 盘 → 压缩卷 → 输入 ≥ 102400 MB → 得到“未分配”空间（不要新建分区）。

### 5.5 安装与分区

安装类型选 **Something else**，在未分配空间上建三个分区：

| 分区 | 大小 | 类型 | 挂载点 | 注意事项 |
|---|---|---|---|---|
| EFI | 512 MB | EFI System Partition | `/boot/efi` | 已有 Windows ESP 就**复用它**，不要格式化 |
| swap | 8192 MB | swap area | — | 内存 ≤ 8 GB 时建议建 |
| 根 | 剩余全部 | ext4 | `/` | — |

底部 `Device for boot loader installation` 选**整块磁盘**（如 `/dev/nvme0n1`），不是分区。

### 5.6 首次启动与验证

重启后应出现 GRUB 菜单（Ubuntu / Advanced options / Windows Boot Manager）——**这就是任务 1 要的截图**。若没有 Windows 选项，进系统后执行：

```bash
sudo os-prober && sudo update-grub
```

---

## 6. 遇到问题怎么查

按“现象 → 原因 → 怎么判断 → 解决”四步定位。下表是本次真实遇到的 8 个问题，可直接对照：

| # | 现象 | 原因 | 怎么判断 | 解决 |
|---|---|---|---|---|
| 1 | 没有 U 盘，无法做启动盘 | UEFI 安装必须从外部介质引导 | — | 改用虚拟机（第 4 节），流程与真机一致 |
| 2 | VMware 报 `VT-x is not available` | VBS/内核隔离占用 VT-x | `HypervisorPresent = True` | 启用 Hypervisor Platform 或临时关内存完整性（4.3） |
| 3 | `wget -o code.deb` 报 `invalid option -- 'o'` | `-o` 是写日志，`-O` 才是输出文件 | `wget --help` 查参数 | 改用 `curl -L -o` |
| 4 | `git remote add` 报 `remote origin already exists` | 之前已添加同名远程 | `git remote -v` | `git remote set-url origin <新地址>` |
| 5 | GitHub 建库提示“无法确认可用性” | 名称校验请求超时（网络） | 换个网络/刷新后重试 | 直接点创建即可，实际会成功 |
| 6 | 提交里出现 `hello | Bin 0 -> 17320 bytes` | `git add .` 把编译产物一起加了 | `git log --stat` 查看 | `git rm --cached hello` + `.gitignore`（4.11） |
| 7 | 代码粘到了保存对话框的“文件名”里 | 焦点在文件名框时按了 Ctrl+V | 文件名变成 `#include<iostream>.cpp` | 改用终端 `cat > hello.cpp` 创建（4.9） |
| 8 | `apt update`/安装极慢 | 使用默认国外源 | `sources.list` 里是 `archive.ubuntu.com` | 换国内源（4.7 末尾），或耐心等待 |

---

## 7. 提交前自检清单

- [ ] 已确认 `lsb_release -a` 输出 `Ubuntu 20.04.6 LTS`
- [ ] 桌面截图、VSCode 插件截图、Hello World 截图、git log 截图齐全
- [ ] 截图里的关键信息能看清（版本号、输出文字、仓库地址）
- [ ] `hello.cpp` 能独立编译运行（换目录再跑一次验证）
- [ ] 仓库里**没有**可执行文件等构建产物
- [x] 报告文件名：`team4_何纳川_week1_final.md`（周五已交 draft，周日提交 final）
- [ ] 图片使用相对路径 `screenshots/xx.png`，换电脑打开不裂图

---

## 8. 原理补充：为什么这样做

### 8.1 UEFI、ESP 与 GRUB

- UEFI 固件从 **EFI 系统分区（ESP，FAT32）** 加载 `.efi` 引导程序，而不是读磁盘第一扇区；
- Linux 的 `/boot/efi` 挂的就是 ESP；**复用 Windows 的 ESP** 可让两个系统引导共存；
- GRUB 是 Linux 的引导管理器，`update-grub` 会调用 `os-prober` 自动发现 Windows 并写入菜单。

### 8.2 虚拟机与双系统的本质区别

- 双系统：两个系统共享硬件，同时只能运行一个，靠 GRUB 切换；
- 虚拟机：宿主通过 Hypervisor 模拟硬件，客户机看到的 `sda` 是虚拟磁盘，与真实分区隔离——所以“在虚拟机里选 Erase disk”不会伤到宿主数据；
- 冲突来源：VBS 占用 VT-x，VMware 需改走 WHP 后端（对应 4.3）。

### 8.3 C++ 编译四阶段

`g++ hello.cpp -o hello` 依次完成：**预处理**（展开 `#include`、宏）→ **编译**（生成汇编）→ **汇编**（生成 `.o`）→ **链接**（合并库，生成可执行文件）。`-o` 指定输出名，不加则默认 `a.out`。

### 8.4 Git 的四层结构

| 层级 | 位置 | 命令 |
|---|---|---|
| 工作区 | 你编辑的文件 | — |
| 暂存区 | `.git/index` | `git add` |
| 本地版本库 | `.git/` | `git commit` |
| 远程仓库 | GitHub | `git push` / `git pull` |

`git status` 显示的是工作区与暂存区、暂存区与本地库的差异；`.gitignore` 只对未跟踪文件生效。

---

## 附：本次环境信息

| 项目 | 值 |
|---|---|
| 宿主系统 | Windows 11 (25H2, Build 26200) |
| 虚拟化 | VMware Workstation 17.6.4 |
| 客户机 | Ubuntu 20.04.6 LTS (focal) |
| 磁盘 | 30 GB SCSI（LSI Logic SAS） |
| 编译器 | g++ 9.4.0 |
| 编辑器 | VSCode 1.148.0 + C/C++ 扩展（Microsoft） |
| 代码仓库 | <https://github.com/hnc1123/week1-ubuntu> |
