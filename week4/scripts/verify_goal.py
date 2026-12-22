#!/usr/bin/env python3
"""任务 3 后半：读回 goal_preview.json，反查偏航并与设备方向对照。"""
import argparse
import json
import math
import sys
from pathlib import Path

import yaml
from PIL import ImageDraw

from common import draw_base_map, font


def fold_deg(a):
    return (a + 180.0) % 360.0 - 180.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True)
    ap.add_argument("--waypoints", required=True)
    ap.add_argument("--goal", required=True)
    ap.add_argument("--png", required=True)
    ap.add_argument("--tolerance", type=float, default=0.5)
    args = ap.parse_args()

    site = yaml.safe_load(Path(args.site).read_text(encoding="utf-8"))
    goal = json.loads(Path(args.goal).read_text(encoding="utf-8"))
    wp = yaml.safe_load(Path(args.waypoints).read_text(encoding="utf-8"))
    pt = wp["points"][0]

    # 读回
    pos = goal["position"]
    q = goal["orientation"]
    norm = math.sqrt(q["x"] ** 2 + q["y"] ** 2 + q["z"] ** 2 + q["w"] ** 2)
    yaw_from_q = math.degrees(2.0 * math.atan2(q["z"], q["w"]))
    yaw_expected = math.degrees(math.atan2(site["device"]["y"] - pt["y"], site["device"]["x"] - pt["x"]))
    diff = fold_deg(yaw_from_q - yaw_expected)

    print(f"goal name={goal['name']} frame_id={goal['frame_id']}")
    print(f"position=({pos['x']}, {pos['y']}, {pos['z']}) 文件中的点位置=({pt['x']}, {pt['y']})")
    print(f"quaternion=({q['x']}, {q['y']}, {q['z']}, {q['w']})  模长={norm:.6f}")
    print(f"读回 2*atan2(z,w) = {yaw_from_q:.4f}°")
    print(f"依据 site.device 的期望 yaw = {yaw_expected:.4f}°")
    print(f"角差（折算到 -180..180）= {diff:+.4f}°  容差={args.tolerance}°  判定={'PASS' if abs(diff) <= args.tolerance else 'FAIL'}")

    # 画对照图
    results = Path(args.png)
    c = draw_base_map(site["bounds"], f"{site['map_id']}：车头方向与设备方向对照（任务 3）")
    d = c.d
    p1 = c.px(pt["x"], pt["y"])
    dev = c.px(site["device"]["x"], site["device"]["y"])
    d.ellipse([p1[0] - 8, p1[1] - 8, p1[0] + 8, p1[1] + 8], fill=(220, 40, 40))
    d.rectangle([dev[0] - 9, dev[1] - 9, dev[0] + 9, dev[1] + 9], fill=(40, 150, 70))
    c.text(site["device"]["x"] + 0.18, site["device"]["y"] + 0.12, f"设备 ({site['device']['x']:.1f}, {site['device']['y']:.1f})", (20, 110, 50), 18, "la")

    # 车头方向（从 goal 读回）与设备方向
    c.arrow(pt["x"], pt["y"], pt["x"] + 2.4 * math.cos(math.radians(yaw_from_q)),
            pt["y"] + 2.4 * math.sin(math.radians(yaw_from_q)), (200, 0, 0), 4, 14)
    c.arrow(pt["x"], pt["y"], pt["x"] + 2.4 * math.cos(math.radians(yaw_expected)),
            pt["y"] + 2.4 * math.sin(math.radians(yaw_expected)), (30, 120, 200), 3, 12)
    c.text(pt["x"] + 0.18, pt["y"] - 0.42, f"车头（goal 读回）{yaw_from_q:.2f}°", (200, 0, 0), 18, "la")
    c.text(pt["x"] + 0.18, pt["y"] - 0.78, f"设备方向 {yaw_expected:.2f}°", (30, 120, 200), 18, "la")
    c.text(pt["x"] + 0.18, pt["y"] - 1.14, f"角差 {diff:+.2f}°", (150, 0, 0), 20, "la")
    c.img.save(results)
    print(f"written: {results}")
    sys.exit(0 if abs(diff) <= args.tolerance else 1)


if __name__ == "__main__":
    main()


