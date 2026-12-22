#!/usr/bin/env python3
"""任务 3：由 waypoints.yaml 生成 goal_preview.json。"""
import argparse
import json
import math
from pathlib import Path

import yaml


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True)
    ap.add_argument("--waypoints", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    site = yaml.safe_load(Path(args.site).read_text(encoding="utf-8"))
    wp = yaml.safe_load(Path(args.waypoints).read_text(encoding="utf-8"))
    pt = wp["points"][0]

    theta = math.radians(float(pt["yaw"]))          # 角度 -> 弧度
    qz, qw = math.sin(theta / 2.0), math.cos(theta / 2.0)   # 纯偏航四元数 (0,0,sin,cos)

    goal = {
        "name": pt["name"],
        "frame_id": "map",
        "position": {"x": float(pt["x"]), "y": float(pt["y"]), "z": 0.0},
        "orientation": {"x": 0.0, "y": 0.0, "z": qz, "w": qw},
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(goal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    dx = site["device"]["x"] - pt["x"]
    dy = site["device"]["y"] - pt["y"]
    print(f"point {pt['name']} ({pt['x']}, {pt['y']}) yaw={pt['yaw']}° -> theta={theta:.6f} rad")
    print(f"Δx={dx} Δy={dy} -> 期望 yaw={math.degrees(math.atan2(dy, dx)):.4f}°")
    print(f"quaternion z={qz:.6f} w={qw:.6f}")
    print(f"written: {out}")


if __name__ == "__main__":
    main()
