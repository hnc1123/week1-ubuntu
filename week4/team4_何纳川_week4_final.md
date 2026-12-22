# Week4 实操文档：巡检点位与导航目标预览

> **作者**：何纳川（Group 4，学号 2025010091）
> **适用读者**：会基本 Python、了解 Week3 ROS 基础的同学
> **预计耗时**：1–1.5 小时
> **目标**：照本文顺序操作，可以完成 Week4 的任务 1–3：设计巡检点位、校验配置、导出并反查目标位姿
> **环境**：Python 3（3.8+），依赖 `PyYAML`（Ubuntu 一般已随 ROS 安装；没有就 `pip3 install pyyaml`），绘图用 `Pillow`
> **版本**：final（2026-12-23 提交，内容与 draft 一致）

---

## 目录

1. [任务与验收](#1-任务与验收)
2. [准备与目录结构](#2-准备与目录结构)
3. [任务 1：计算朝向并编写配置](#3-任务-1计算朝向并编写配置)
4. [任务 2：检查格式和停车范围](#4-任务-2检查格式和停车范围)
5. [任务 3：输出并反查目标位姿](#5-任务-3输出并反查目标位姿)
6. [运行方法与核对依据](#6-运行方法与核对依据)
7. [提交前自检](#7-提交前自检)

---

## 1. 任务与验收

| 任务 | 要交的东西 | 验收要点 |
|---|---|---|
| 1 点位与朝向 | 带标注的俯视图、方向计算过程、`site.yaml` + `waypoints.yaml`、生成代码 | Δx、Δy 都非零且绝对值不相等；`yaw` 用度记录 |
| 2 校验 | 校验程序、原配置、两份错误副本、逐项检查记录 | 能区分“格式错误”和“越界错误” |
| 3 目标预览 | `goal_preview.json`、导出代码、读回图与方向对照 | 四元数能还原偏航；朝向错误能被发现 |

---

## 2. 准备与目录结构

```text
Week4/
├── map_A/                 # 以 map_id 命名的场地目录
│   ├── site.yaml
│   └── waypoints.yaml
├── invalid/               # 故意做错的三份副本
│   ├── missing_field/
│   ├── out_of_bounds/
│   └── wrong_yaw/
├── scripts/
│   ├── common.py          # 绘图工具
│   ├── make_site.py       # 任务 1：算 yaw、写 YAML、画俯视图
│   ├── validate_site.py   # 任务 2：校验
│   ├── export_goal.py     # 任务 3：导出 goal_preview.json
│   └── verify_goal.py     # 任务 3：读回反查 + 对照图
└── results/               # 图、目标文件、校验记录
```

**为什么目录以 `map_id` 命名**：任务书要求“把两个文件放在以地图标识命名的同一目录，按所选场地读取”，这样校验时可以用目录名反查 `map_id` 是否一致。

---

## 3. 任务 1：计算朝向并编写配置

### 3.1 设计场地（带尺寸俯视图）

- `map_id`：`map_A`
- 停车区：矩形，范围 `x ∈ [0, 10]`、`y ∈ [0, 6]`，单位米；
- 停车点：`P1 = (2.0, 2.0)`；
- 设备：`(7.0, 5.0)`。

![map_A 俯视图](results/task1_map.png)

**点位选择的依据**（任务书要求 Δx、Δy 都非零且绝对值不相等）：

```
Δx = 7.0 - 2.0 = 5.0
Δy = 5.0 - 2.0 = 3.0
Δx ≠ 0, Δy ≠ 0, |Δx| ≠ |Δy|  ✅
```

### 3.2 一次调整的记录

最初我把停车点选在 `(2.0, 5.0)`，与设备 `(7.0, 5.0)` 同高：

```
Δx = 5.0, Δy = 0  →  atan2(0, 5) = 0°
```

**问题**：Δy = 0，不满足“Δx、Δy 都非零且绝对值不相等”，且车头正对 +x 不利于检查不同象限的 yaw。

**改为** `(2.0, 2.0)`，复测：

```
Δx = 5.0, Δy = 3.0  →  atan2(3.0, 5.0) = 0.540420 rad = 30.9638°
```

调整前 0°，调整后 30.9638°，两个分量均非零且不相等，满足要求。

### 3.3 方向计算

```python
import math

dx = 7.0 - 2.0          # 5.0
dy = 5.0 - 2.0          # 3.0
yaw_rad = math.atan2(dy, dx)      # 0.540420 rad
yaw_deg = math.degrees(yaw_rad)   # 30.9638°
```

**为什么用 `atan2(dy, dx)` 而不是 `atan(dy/dx)`**：`atan2` 同时利用 y、x 的符号，能区分四个象限；`atan` 只能给出 (-90°, 90°) 的结果，分母为 0 时还会出错。

### 3.4 配置文件

`map_A/site.yaml`：

```yaml
map_id: map_A
bounds:
  xmin: 0.0
  xmax: 10.0
  ymin: 0.0
  ymax: 6.0
device:
  x: 7.0
  y: 5.0
```

`map_A/waypoints.yaml`：

```yaml
frame: map
points:
  - name: P1
    x: 2.0
    y: 2.0
    yaw: 30.9638
```

**为什么 `yaw` 用度记录**：任务书要求“`yaw` 以度记录”，后续导出四元数时再转弧度（见 5.1）。

### 3.5 生成代码

运行：

```bash
python3 scripts/make_site.py
```

`make_site.py` 做了三件事：按 `atan2` 计算 yaw 并写入 `waypoints.yaml`；写入 `site.yaml`；用 Pillow 画 10 m×6 m 的俯视图（含原点、+x/+y、停车区尺寸、设备、停车点、车头箭头、Δx/Δy 辅助线）。

**运行结果**（脚本输出）：

```
map_id=map_A bounds={'xmin': 0.0, 'xmax': 10.0, 'ymin': 0.0, 'ymax': 6.0} device={'x': 7.0, 'y': 5.0}
点 P1 (2.0, 2.0)
Δx=5.0000 Δy=3.0000 |Δx|!=|Δy|: True 非零: True
atan2(Δy, Δx) = 0.540420 rad = 30.9638°
```

**怎么确认成功**：终端输出 yaw = 30.9638°，且 `results/task1_map.png` 能看清尺寸、坐标轴与箭头。

---

## 4. 任务 2：检查格式和停车范围

### 4.1 校验项

`validate_site.py` 用 `yaml.safe_load` 读取两份配置，逐项检查：

| 类别 | 检查项 |
|---|---|
| 格式 | 顶层是映射；`bounds`/`device` 是映射且字段齐全；`points` 是列表且只有一个点；必填 `name/x/y/yaw`；`name` 非空；数值为有限数 |
| 引用 | `frame == "map"`；目录名与 `map_id` 一致 |
| 范围 | `xmin < xmax`、`ymin < ymax`；点与设备都在**闭区间**内 |

**为什么用 `math.isfinite`**：YAML 可能读到 `nan`/`inf`，比较大小不会报错但结果无意义；`isfinite` 能把它们挡掉。

### 4.2 运行

```bash
python3 scripts/validate_site.py \
  --site map_A/site.yaml --waypoints map_A/waypoints.yaml
```

### 4.3 原配置结果

```
结果：23/23 项通过
```

逐项输出见 `results/validation_valid.txt`。

### 4.4 两份错误副本

**副本 1：缺少必填字段**（`invalid/missing_field/waypoints.yaml`，删去 `name`）：

```
[FAIL] 点位含必填字段 name/x/y/yaw  (['x', 'y', 'yaw'])
[FAIL] name 非空  (None)
……
结果：20/22 项通过
```

**副本 2：坐标越界**（`invalid/out_of_bounds/waypoints.yaml`，把 `x` 改为 12.0）：

```
[FAIL] 点位在停车区闭区间内  ((12.0, 2.0) in x[0.0, 10.0] y[0.0, 6.0])
……
结果：21/22 项通过
```

**对照与修正办法**：

| | 原配置 | 缺字段副本 | 越界副本 |
|---|---|---|---|
| 判定 | 23/23 通过 | 2 项失败 | 1 项失败 |
| 具体错误 | — | 点位缺少 `name` | `x=12.0` 超出 `xmax=10.0` |
| 修正 | — | 补上 `name: P1` | 把 `x` 改回 [0, 10] 内，如 `2.0` |

**为什么先做格式检查再查范围**：字段缺失时后面取 `pt['x']` 会抛异常或拿到无意义的值；把格式检查放前面，错误信息更明确。

合法原件保留在 `map_A/`，供任务 3 使用。

---

## 5. 任务 3：输出并反查目标位姿

### 5.1 导出规则

`yaw`（度）→ θ（弧度），纯偏航四元数为：

```
x = 0, y = 0, z = sin(θ/2), w = cos(θ/2)
```

```bash
python3 scripts/export_goal.py --site map_A/site.yaml \
  --waypoints map_A/waypoints.yaml --out results/goal_preview.json
```

`results/goal_preview.json`：

```json
{
  "name": "P1",
  "frame_id": "map",
  "position": {"x": 2.0, "y": 2.0, "z": 0.0},
  "orientation": {"x": 0.0, "y": 0.0,
                  "z": 0.26693394746102245, "w": 0.9637148269549847}
}
```

### 5.2 读回与反查

```bash
python3 scripts/verify_goal.py --site map_A/site.yaml \
  --waypoints map_A/waypoints.yaml --goal results/goal_preview.json \
  --png results/task3_compare.png
```

反查用 `2 × atan2(z, w)` 还原纯偏航（弧度），再转度并按整圈折算角差：

```
quaternion=(0.0, 0.0, 0.26693394746102245, 0.9637148269549847)  模长=1.000000
读回 2*atan2(z,w) = 30.9638°
依据 site.device 的期望 yaw = 30.9638°
角差（折算到 -180..180）= +0.0000°  容差=0.5°  判定=PASS
```

![车头方向与设备方向对照](results/task3_compare.png)

**为什么除以整圈角差**：角度加减后可能超出 (-180°, 180°]，例如 -179° 与 179° 实际只差 2°；用 `(a - b + 180) % 360 - 180` 折算后再比较，才不会被 ±360° 误判。

### 5.3 朝向错误副本的复核

`invalid/wrong_yaw/waypoints.yaml` 把 `yaw` 改为 90.0（位置仍在界内）：

```
读回 2*atan2(z,w) = 90.0000°
依据 site.device 的期望 yaw = 30.9638°
角差 = +59.0362°  容差=0.5°  判定=FAIL
```

![朝向错误对照](results/task3_wrong_yaw_compare.png)

可见“位置合法”不代表“朝向正确”；把读回的四元数与 `site.device` 反算的期望方向比较，能发现 59.04° 的偏差。最终保留正确的 `results/goal_preview.json`（yaw = 30.9638°）。

---

## 6. 运行方法与核对依据

建议按顺序执行（在 `Week4/` 目录下）：

```bash
python3 scripts/make_site.py
python3 scripts/validate_site.py --site map_A/site.yaml --waypoints map_A/waypoints.yaml
python3 scripts/validate_site.py --site invalid/missing_field/site.yaml --waypoints invalid/missing_field/waypoints.yaml
python3 scripts/validate_site.py --site invalid/out_of_bounds/site.yaml --waypoints invalid/out_of_bounds/waypoints.yaml
python3 scripts/export_goal.py --site map_A/site.yaml --waypoints map_A/waypoints.yaml --out results/goal_preview.json
python3 scripts/verify_goal.py --site map_A/site.yaml --waypoints map_A/waypoints.yaml --goal results/goal_preview.json --png results/task3_compare.png
python3 scripts/verify_goal.py --site invalid/wrong_yaw/site.yaml --waypoints invalid/wrong_yaw/waypoints.yaml --goal invalid/wrong_yaw/goal_wrong.json --png results/task3_wrong_yaw_compare.png
```

核对依据（每条的“为什么”）：

| 结果 | 依据 |
|---|---|
| yaw = 30.9638° | `atan2(5.0−2.0, 7.0−2.0) = atan2(3,5)` 直接计算 |
| 校验 23/23 | 每个字段、类型、有限性、闭区间、目录名逐项打印 PASS |
| 缺字段 20/22 | 两条 FAIL 指向缺失的 `name` |
| 越界 21/22 | 一条 FAIL 指向 `x=12.0` 超出上界 |
| 反查角差 0.00° | `2×atan2(z,w)` 与 `site.device` 独立算出的方向一致 |
| 朝向错副本 59.04° | 90.0° − 30.9638° 的折算差，超出 0.5° 容差 |

**关于“下周使用同一目标，上车前重新实测”**：本目标是预览值，文档中已记录 `P1=(2.0, 2.0)`、`yaw=30.9638°`，下周上车前需用实际里程计/激光重新量测确认。

---

## 7. 提交前自检

- [ ] `map_A/site.yaml`、`map_A/waypoints.yaml` 内容与图一致
- [ ] `results/task1_map.png` 含尺寸、原点、±x/±y、停车区边界、停车点、设备、箭头
- [ ] `invalid/` 下三份错误副本与 `results/validation_*.txt`
- [ ] `results/goal_preview.json` 为“正确目标”
- [ ] `results/task3_compare.png` 与 `task3_wrong_yaw_compare.png`
- [ ] 报告图片用相对路径
- [ ] 文件名 `team4_何纳川_week4_final.md`（周日改 `_final.md`）
- [ ] 上传个人 GitHub 仓库 `Week4/` 目录，并打包交组长
