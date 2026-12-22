#!/usr/bin/env python3
"""任务 2：用 yaml.safe_load 校验 site.yaml 与 waypoints.yaml。"""
import argparse
import math
import sys
from pathlib import Path

import yaml


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def check(results, ok, label, detail=""):
    results.append((ok, label, detail))


def validate(site_path, wp_path):
    results = []
    # ---------- site.yaml ----------
    try:
        site = yaml.safe_load(Path(site_path).read_text(encoding="utf-8"))
        check(results, True, "site.yaml 可由 yaml.safe_load 读取")
    except Exception as e:
        check(results, False, "site.yaml 可读取", str(e))
        return results, None, None

    check(results, isinstance(site, dict), "site 顶层是映射", type(site).__name__)
    map_id = site.get("map_id") if isinstance(site, dict) else None
    check(results, isinstance(map_id, str) and map_id.strip() != "", "map_id 为非空字符串", repr(map_id))

    bounds = site.get("bounds") if isinstance(site, dict) else None
    check(results, isinstance(bounds, dict), "bounds 是映射")
    keys = ("xmin", "xmax", "ymin", "ymax")
    b_ok = isinstance(bounds, dict) and all(k in bounds for k in keys)
    check(results, b_ok, "bounds 含 xmin/xmax/ymin/ymax", str(sorted(bounds.keys())) if isinstance(bounds, dict) else "")
    if b_ok:
        nums = all(is_num(bounds[k]) for k in keys)
        check(results, nums, "bounds 的四个值均为有限数值")
        if nums:
            check(results, bounds["xmin"] < bounds["xmax"], "xmin < xmax", f"{bounds['xmin']} < {bounds['xmax']}")
            check(results, bounds["ymin"] < bounds["ymax"], "ymin < ymax", f"{bounds['ymin']} < {bounds['ymax']}")
    device = site.get("device") if isinstance(site, dict) else None
    check(results, isinstance(device, dict), "device 是映射")
    d_ok = isinstance(device, dict) and all(k in device for k in ("x", "y"))
    check(results, d_ok, "device 含 x、y", str(sorted(device.keys())) if isinstance(device, dict) else "")
    if d_ok:
        check(results, is_num(device["x"]) and is_num(device["y"]), "device 坐标为有限数值")

    # ---------- waypoints.yaml ----------
    try:
        wp = yaml.safe_load(Path(wp_path).read_text(encoding="utf-8"))
        check(results, True, "waypoints.yaml 可由 yaml.safe_load 读取")
    except Exception as e:
        check(results, False, "waypoints.yaml 可读取", str(e))
        return results, site, None

    check(results, isinstance(wp, dict), "waypoints 顶层是映射")
    frame = wp.get("frame") if isinstance(wp, dict) else None
    check(results, frame == "map", "frame 为 map", repr(frame))
    points = wp.get("points") if isinstance(wp, dict) else None
    check(results, isinstance(points, list), "points 是列表", type(points).__name__)
    if isinstance(points, list):
        check(results, len(points) == 1, "单点列表（len == 1）", f"len={len(points)}")
    pt = points[0] if isinstance(points, list) and points else None
    check(results, isinstance(pt, dict), "点位是映射")
    req = ("name", "x", "y", "yaw")
    if isinstance(pt, dict):
        check(results, all(k in pt for k in req), "点位含必填字段 name/x/y/yaw", str(sorted(pt.keys())))
        check(results, isinstance(pt.get("name"), str) and pt.get("name", "").strip() != "", "name 非空", repr(pt.get("name")))
        check(results, all(is_num(pt.get(k)) for k in ("x", "y", "yaw")), "x/y/yaw 均为有限数值")
        if all(is_num(pt.get(k)) for k in ("x", "y")) and b_ok and all(is_num(bounds[k]) for k in keys):
            inside = bounds["xmin"] <= pt["x"] <= bounds["xmax"] and bounds["ymin"] <= pt["y"] <= bounds["ymax"]
            check(results, inside, "点位在停车区闭区间内",
                  f"({pt['x']}, {pt['y']}) in x[{bounds['xmin']}, {bounds['xmax']}] y[{bounds['ymin']}, {bounds['ymax']}]")
        if d_ok and is_num(device["x"]) and is_num(device["y"]) and b_ok:
            inside_d = bounds["xmin"] <= device["x"] <= bounds["xmax"] and bounds["ymin"] <= device["y"] <= bounds["ymax"]
            check(results, inside_d, "设备在停车区闭区间内")

    # ---------- 目录名与 map_id 一致性 ----------
    if isinstance(map_id, str) and map_id.strip():
        parent = Path(wp_path).resolve().parent.name
        if parent.startswith("map"):
            check(results, parent == map_id, "目录名与 map_id 一致", f"{parent} == {map_id}")

    return results, site, wp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True)
    ap.add_argument("--waypoints", required=True)
    args = ap.parse_args()
    results, _, _ = validate(args.site, args.waypoints)
    for ok, label, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {label}" + (f"  ({detail})" if detail else ""))
    passed = sum(1 for ok, _, _ in results if ok)
    print(f"\n结果：{passed}/{len(results)} 项通过")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
