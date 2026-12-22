#!/usr/bin/env python3
"""任务 1：计算朝向并生成 site.yaml / waypoints.yaml 与俯视图。"""
import math
from pathlib import Path

from PIL import ImageDraw

from common import draw_base_map, font

ROOT = Path(__file__).resolve().parents[1]
SITE = {
    "map_id": "map_A",
    "bounds": {"xmin": 0.0, "xmax": 10.0, "ymin": 0.0, "ymax": 6.0},
    "device": {"x": 7.0, "y": 5.0},
}
POINT = {"name": "P1", "x": 2.0, "y": 2.0}

# 记录一次调整：最初把停车点选在 (2.0, 5.0)，与设备同高 -> Δy = 0，不满足“Δx、Δy 都非零”
BEFORE_POINT = {"x": 2.0, "y": 5.0}


def heading_deg(px, py, dx, dy):
    return math.degrees(math.atan2(dy - py, dx - px))


def main():
    dx, dy = SITE["device"]["x"] - POINT["x"], SITE["device"]["y"] - POINT["y"]
    yaw = heading_deg(POINT["x"], POINT["y"], SITE["device"]["x"], SITE["device"]["y"])
    yaw_str = f"{yaw:.4f}"

    site_dir = ROOT / SITE["map_id"]
    site_dir.mkdir(parents=True, exist_ok=True)
    (site_dir / "site.yaml").write_text(
        f"""map_id: {SITE['map_id']}
bounds:
  xmin: {SITE['bounds']['xmin']}
  xmax: {SITE['bounds']['xmax']}
  ymin: {SITE['bounds']['ymin']}
  ymax: {SITE['bounds']['ymax']}
device:
  x: {SITE['device']['x']}
  y: {SITE['device']['y']}
""",
        encoding="utf-8",
    )
    (site_dir / "waypoints.yaml").write_text(
        f"""frame: map
points:
  - name: {POINT['name']}
    x: {POINT['x']}
    y: {POINT['y']}
    yaw: {yaw_str}
""",
        encoding="utf-8",
    )

    # 画图
    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    c = draw_base_map(SITE["bounds"], f"{SITE['map_id']} 俯视图（单位：m）")
    d = c.d

    # Δx、Δy 辅助线
    p1 = c.px(POINT["x"], POINT["y"])
    dev = c.px(SITE["device"]["x"], SITE["device"]["y"])
    elbow = c.px(SITE["device"]["x"], POINT["y"])
    for a, b in [(p1, elbow), (elbow, dev)]:
        n = max(1, int(math.dist(a, b) // 14))
        for i in range(n):
            t0, t1 = i / n, (i + 0.55) / n
            s = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
            e = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            d.line([s, e], fill=(120, 120, 120), width=2)
    c.text((POINT["x"] + SITE["device"]["x"]) / 2, POINT["y"] + 0.30, f"Δx = {dx:.1f} m", (90, 90, 90), 17, "ma")
    c.text(SITE["device"]["x"] - 0.15, (POINT["y"] + SITE["device"]["y"]) / 2, f"Δy = {dy:.1f} m", (90, 90, 90), 17, "rm")

    # 停车点、设备
    d.ellipse([p1[0] - 8, p1[1] - 8, p1[0] + 8, p1[1] + 8], fill=(220, 40, 40))
    d.rectangle([dev[0] - 9, dev[1] - 9, dev[0] + 9, dev[1] + 9], fill=(40, 150, 70))
    c.text(POINT["x"] + 0.18, POINT["y"] - 0.42, f"{POINT['name']} ({POINT['x']:.1f}, {POINT['y']:.1f})", (170, 20, 20), 18, "la")
    c.text(SITE["device"]["x"] + 0.18, SITE["device"]["y"] + 0.12, f"设备 ({SITE['device']['x']:.1f}, {SITE['device']['y']:.1f})", (20, 110, 50), 18, "la")

    # 车头方向箭头（从停车点出发，长度 2.2 m）
    c.arrow(POINT["x"], POINT["y"], POINT["x"] + 2.2 * math.cos(math.radians(yaw)),
            POINT["y"] + 2.2 * math.sin(math.radians(yaw)), (200, 0, 0), 4, 14)
    c.text(POINT["x"] + 0.18, POINT["y"] - 0.78, f"车头 yaw = {yaw:.2f}°", (200, 0, 0), 18, "la")

    # 图例
    d.text((c.width - 300, c.height - 52), "● 停车点   ■ 设备", font=font(18), fill="black")
    out = results / "task1_map.png"
    c.img.save(out)

    before_yaw = heading_deg(BEFORE_POINT["x"], BEFORE_POINT["y"], SITE["device"]["x"], SITE["device"]["y"])
    print(f"map_id={SITE['map_id']} bounds={SITE['bounds']} device={SITE['device']}")
    print(f"点 {POINT['name']} ({POINT['x']}, {POINT['y']})")
    print(f"Δx={dx:.4f} Δy={dy:.4f} |Δx|!=|Δy|: {abs(dx) != abs(dy)} 非零: {dx != 0 and dy != 0}")
    print(f"atan2(Δy, Δx) = {math.atan2(dy, dx):.6f} rad = {yaw:.4f}°")
    print(f"[调整记录] 初始点位 (2.0, 5.0)：Δy=0，yaw={before_yaw:.4f}° 不满足“两个分量都非零”；改为 (2.0, 2.0) 后 yaw={yaw:.4f}°")
    print(f"written: {site_dir / 'site.yaml'}")
    print(f"written: {site_dir / 'waypoints.yaml'}")
    print(f"written: {out}")


if __name__ == "__main__":
    main()


