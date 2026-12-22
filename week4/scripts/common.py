#!/usr/bin/env python3
"""通用绘图与小工具：坐标变换、箭头、字体。"""
import math

from PIL import Image, ImageDraw, ImageFont

FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"


def font(size):
    return ImageFont.truetype(FONT_PATH, size)


class MapCanvas:
    """把 map 坐标（米、y 向上）画到像素（y 向下）画布上。"""

    def __init__(self, bounds, width=1300, height=860, left=130, right=100, top=120, bottom=110):
        self.bounds = bounds
        self.width = width
        self.height = height
        xmin, xmax = bounds["xmin"], bounds["xmax"]
        ymin, ymax = bounds["ymin"], bounds["ymax"]
        self.scale = min((width - left - right) / (xmax - xmin), (height - top - bottom) / (ymax - ymin))
        self.x0 = left
        self.y0 = height - bottom
        self.xmin, self.xmax, self.ymin, self.ymax = xmin, xmax, ymin, ymax
        self.img = Image.new("RGB", (width, height), "white")
        self.d = ImageDraw.Draw(self.img)

    def px(self, x, y):
        return (self.x0 + (x - self.xmin) * self.scale, self.y0 - (y - self.ymin) * self.scale)

    def arrow(self, x1, y1, x2, y2, color, width=4, head=14):
        p1, p2 = self.px(x1, y1), self.px(x2, y2)
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        self.d.line([p1, p2], fill=color, width=width)
        left = (p2[0] - head * math.cos(ang - 0.35), p2[1] - head * math.sin(ang - 0.35))
        right = (p2[0] - head * math.cos(ang + 0.35), p2[1] - head * math.sin(ang + 0.35))
        self.d.polygon([p2, left, right], fill=color)

    def text(self, x, y, s, color="black", size=20, anchor="la"):
        self.d.text(self.px(x, y), s, font=font(size), fill=color, anchor=anchor)


def draw_base_map(bounds, title):
    """画网格、坐标轴、停车区边界与尺寸。"""
    c = MapCanvas(bounds)
    d = c.d
    xmin, xmax, ymin, ymax = c.xmin, c.xmax, c.ymin, c.ymax

    # 1 m 网格
    for gx in range(int(math.floor(xmin)), int(math.ceil(xmax)) + 1):
        d.line([c.px(gx, ymin), c.px(gx, ymax)], fill=(232, 232, 232), width=1)
    for gy in range(int(math.floor(ymin)), int(math.ceil(ymax)) + 1):
        d.line([c.px(xmin, gy), c.px(xmax, gy)], fill=(232, 232, 232), width=1)

    # 停车区边界（虚线）
    corners = [c.px(xmin, ymin), c.px(xmax, ymin), c.px(xmax, ymax), c.px(xmin, ymax), c.px(xmin, ymin)]
    for a, b in zip(corners, corners[1:]):
        n = max(1, int(math.dist(a, b) // 18))
        for i in range(n):
            t0, t1 = i / n, (i + 0.55) / n
            s = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
            e = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            d.line([s, e], fill=(70, 110, 190), width=3)

    # 坐标轴原点与方向
    ox, oy = c.px(0, 0)
    d.ellipse([ox - 5, oy - 5, ox + 5, oy + 5], fill="black")
    c.arrow(0, 0, 1.6, 0, (200, 0, 0), 3, 12)
    c.arrow(0, 0, 0, 1.2, (0, 150, 0), 3, 12)
    c.text(1.62, -0.38, "+x", (200, 0, 0), 18)
    c.text(0.12, 1.25, "+y", (0, 150, 0), 18)
    c.text(0.12, -0.38, "O(0,0)", "black", 16)

    # 尺寸标注：宽度画在停车区内部上沿，高度画在内部左沿
    y_dim = ymax - 0.35
    c.arrow(xmin + 0.2, y_dim, xmax - 0.2, y_dim, "black", 2, 10)
    c.arrow(xmax - 0.2, y_dim, xmin + 0.2, y_dim, "black", 2, 10)
    d.text(c.px((xmin + xmax) / 2, ymax - 0.8), f"停车区宽度 {xmax - xmin:.1f} m", font=font(18), fill="black", anchor="ma")
    x_dim = xmin + 0.35
    c.arrow(x_dim, ymin + 0.2, x_dim, ymax - 0.2, "black", 2, 10)
    c.arrow(x_dim, ymax - 0.2, x_dim, ymin + 0.2, "black", 2, 10)
    d.text(c.px(xmin + 0.55, (ymin + ymax) / 2), f"高度 {ymax - ymin:.1f} m", font=font(18), fill="black", anchor="lm")

    d.text((c.width / 2, 26), title, font=font(26), fill="black", anchor="ma")
    return c

