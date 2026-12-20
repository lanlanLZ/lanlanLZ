#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 GitHub 个人主页的纸墨手绘风动态封面（桌面 + 手机两张 SVG）。

封面只留视觉元素：名字、三枚主题标签、一句短记，以及一轮由
断口墨线圆环组成的金色太阳。圆环用 SMIL 缓慢旋转，静态图
（cover.png / cover-mobile.png）由浏览器另存，作为 reduced-motion 的降级。

用法：
    python scripts/build_cover.py

输出：
    assets/cover.svg          桌面版（1440×500，带动画）
    assets/cover-mobile.svg   手机版（680×790，带动画）
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import svg_kit as k

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

# 金色太阳与印章的颜色，延续角标统计图里的粉彩纸墨配色
SUN = "#F5C55E"
SUN_EDGE = "#E6AE45"
CORAL = "#EA765A"
SEAL_TEXT = "#FFF8EA"
TAPE = "#F5C46B"


def snowman(cx: float, cy: float, s: float = 1.0) -> str:
    """雪人贴纸：呼应头像里的冬季雪人，全部用矢量手绘。"""
    def P(x: float, y: float) -> tuple[float, float]:
        return cx + x * s, cy + y * s

    def circle_body(x: float, y: float, r: float, seed: int) -> str:
        px, py = P(x, y)
        return (f'<path d="{k.rough_circle(px, py, r * s, amp=1.1 * s, n=30, seed=seed)}" '
                f'fill="#FFFDF6" stroke="{k.INK}" stroke-width="{2.3 * s:.2f}" stroke-linejoin="round"/>')

    out: list[str] = []
    # 手臂
    for pts, seed in (([(-27, 32), (-50, 22), (-53, 10)], 201), ([(27, 32), (50, 24), (55, 12)], 202)):
        p = " ".join(f"{k.num(P(x, y)[0])} {k.num(P(x, y)[1])}" for x, y in pts)
        out.append(f'<polyline points="{p}" fill="none" stroke="{k.INK}" stroke-width="{2.1 * s:.2f}" '
                   f'stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(circle_body(0, 42, 32, 211))
    out.append(circle_body(0, -12, 22, 212))
    # 纽扣
    for bx, by in ((-1, 34), (0, 50)):
        px, py = P(bx, by)
        out.append(f'<circle cx="{k.num(px)}" cy="{k.num(py)}" r="{3.0 * s:.2f}" fill="#E39A8B" '
                   f'stroke="{k.INK}" stroke-width="{1.1 * s:.2f}"/>')
    # 围巾
    scarf = " ".join(f"{k.num(P(x, y)[0])} {k.num(P(x, y)[1])}" for x, y in ((-23, 7), (0, 12), (23, 7)))
    out.append(f'<polyline points="{scarf}" fill="none" stroke="#C96E5A" stroke-width="{6.5 * s:.2f}" stroke-linecap="round"/>')
    tail = " ".join(f"{k.num(P(x, y)[0])} {k.num(P(x, y)[1])}" for x, y in ((14, 8), (19, 24), (21, 36)))
    out.append(f'<polyline points="{tail}" fill="none" stroke="#C96E5A" stroke-width="{4.6 * s:.2f}" stroke-linecap="round"/>')
    # 眼睛、腮红、微笑
    for ex, ey in ((-8, -19), (4, -19)):
        px, py = P(ex, ey)
        out.append(f'<circle cx="{k.num(px)}" cy="{k.num(py)}" r="{2.2 * s:.2f}" fill="{k.INK}"/>')
    for bx in (-15, 11):
        px, py = P(bx, -5)
        out.append(f'<circle cx="{k.num(px)}" cy="{k.num(py)}" r="{3.4 * s:.2f}" fill="#F4A6B0" opacity="0.75"/>')
    smile_pts = [(-9, -4), (-4, 2), (2, 3), (8, -3)]
    p0, p1, p2, p3 = [P(x, y) for x, y in smile_pts]
    out.append(f'<path d="M {k.num(p0[0])} {k.num(p0[1])} Q {k.num(p1[0])} {k.num(p1[1])} {k.num(p2[0])} {k.num(p2[1])} '
               f'T {k.num(p3[0])} {k.num(p3[1])}" fill="none" stroke="{k.INK}" stroke-width="{1.7 * s:.2f}" stroke-linecap="round"/>')
    # 胡萝卜鼻子
    nose = " ".join(f"{k.num(P(x, y)[0])} {k.num(P(x, y)[1])}" for x, y in ((3, -14), (27, -9), (4, -3)))
    out.append(f'<polygon points="{nose}" fill="#F2A64C" stroke="{k.INK}" stroke-width="{1.6 * s:.2f}" stroke-linejoin="round"/>')
    # 帽子
    hat = " ".join(f"{k.num(P(x, y)[0])} {k.num(P(x, y)[1])}" for x, y in ((-15, -31), (-12, -61), (13, -59), (16, -31)))
    out.append(f'<polygon points="{hat}" fill="#6B5344" stroke="{k.INK}" stroke-width="{2.2 * s:.2f}" stroke-linejoin="round"/>')
    band = " ".join(f"{k.num(P(x, y)[0])} {k.num(P(x, y)[1])}" for x, y in ((-15, -38), (15, -37)))
    b = band.split()
    out.append(f'<line x1="{b[0]}" y1="{b[1]}" x2="{b[2]}" y2="{b[3]}" stroke="{k.AMBER}" '
               f'stroke-width="{5.2 * s:.2f}" stroke-linecap="round" opacity="0.95"/>')
    brim = " ".join(f"{k.num(P(x, y)[0])} {k.num(P(x, y)[1])}" for x, y in ((-27, -31), (28, -30)))
    b = brim.split()
    out.append(f'<line x1="{b[0]}" y1="{b[1]}" x2="{b[2]}" y2="{b[3]}" stroke="{k.INK}" '
               f'stroke-width="{4.0 * s:.2f}" stroke-linecap="round"/>')
    return "".join(out)


def broken_ring(r: float, sweep: float, seed: int, wobble: float = 0.75, step_deg: float = 4.0) -> str:
    """围绕原点画一段断口圆弧，沿路径带轻微手抖，模拟圆规画歪的墨线。"""
    rnd = random.Random(seed)
    phases = (rnd.uniform(0, math.tau), rnd.uniform(0, math.tau))
    n = max(14, int(sweep / step_deg))
    pts: list[tuple[float, float]] = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(sweep * t)
        rr = (r
              + wobble * 0.62 * math.sin(2.0 * math.pi * t * 1.35 + phases[0])
              + wobble * 0.30 * math.sin(2.0 * math.pi * t * 3.1 + phases[1])
              + rnd.uniform(-wobble * 0.26, wobble * 0.26))
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return "M " + " L ".join(f"{k.num(x)} {k.num(y)}" for x, y in pts)


def sun_wheel(cx: float, cy: float, radius: float, seal_r: float, rings: int,
              first_r: float, last_r: float, ring_w: float, glyph_size: float,
              seed: int = 101, mobile: bool = False) -> str:
    """纸墨太阳：金色圆盘 + 一组各自缓慢旋转的断口墨线环 + 中心「译」字印章。"""
    rnd = random.Random(seed)
    out: list[str] = [f'<g transform="translate({k.num(cx)} {k.num(cy)})">']
    # 金色盘面：略微抖动的墨线勾边，像盖在纸上的一枚圆章
    out.append(f'<path d="{k.rough_circle(0, 0, radius, amp=1.0, n=120, seed=seed + 1)}" '
               f'fill="{SUN}" stroke="{SUN_EDGE}" stroke-width="{k.num(ring_w * 1.1)}" stroke-linejoin="round"/>')
    out.append(f'<path d="{k.rough_circle(0, 0, radius - 2.2, amp=0.9, n=120, seed=seed + 2)}" '
               f'fill="none" stroke="{k.INK}" stroke-width="{k.num(ring_w * 0.95)}" stroke-linejoin="round" opacity="0.92"/>')

    # 同心断口环：由内向外排开，长短不一、留出缺口，缺口的方向和转动速度各不相同
    for i in range(rings):
        frac = i / max(1, rings - 1)
        r = first_r + (last_r - first_r) * frac
        sweep = rnd.uniform(206, 304)
        start = rnd.uniform(0, 360)
        sw = ring_w + rnd.uniform(-0.32, 0.32)
        op = rnd.uniform(0.84, 0.97)
        dur = (16.5 if mobile else 19.0) + frac * (27.0 if mobile else 29.0) + rnd.uniform(0.0, 4.2)
        cw = (i % 2 == 0)
        frm, to = ("0", "360") if cw else ("360", "0")
        d = broken_ring(r, sweep, seed + 300 + i * 37, wobble=0.75)
        out.append(
            f'<g transform="rotate({k.num(start)})">'
            f'<path d="{d}" fill="none" stroke="{k.INK}" stroke-width="{k.num(sw)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{k.num(op)}">'
            f'<animateTransform attributeName="transform" attributeType="XML" type="rotate" '
            f'from="{frm}" to="{to}" dur="{k.num(dur)}s" repeatCount="indefinite"/>'
            f'</path></g>'
        )

    # 中心印章：暖橙色圆章，外加一圈浅色虚线，中心盖一个「译」字
    out.append(f'<path d="{k.rough_circle(0, 0, seal_r, amp=1.1, n=48, seed=seed + 77)}" '
               f'fill="{CORAL}" stroke="{k.INK}" stroke-width="{k.num(max(2.2, ring_w * 0.95))}" stroke-linejoin="round"/>')
    out.append(f'<circle r="{k.num(seal_r - (6.0 if mobile else 7.0))}" fill="none" stroke="{SEAL_TEXT}" '
               f'stroke-width="{k.num(1.7 if mobile else 1.9)}" stroke-dasharray="1.8 6.4" opacity="0.85"/>')
    gw = k.text_w("译", glyph_size)
    out.append(k.text(-gw / 2, glyph_size * 0.36, "译", glyph_size, SEAL_TEXT, "heavy"))
    out.append("</g>")
    return "".join(out)


def render_desktop() -> str:
    k.reset()
    W, H = 1440, 500
    rx = 26
    title = "lanlanLZ · GitHub 个人主页封面"
    desc = ("纸墨手绘风封面：米色纸面上是 lanlanLZ 的名字和三枚标签——Steam 汉化、小工具、Agent 技能。"
            "右侧是一轮金色的太阳，由一圈圈带缺口的墨线组成，缓慢旋转；太阳中心的橙色印章上写着“译”。")
    out: list[str] = []
    out.append(k.open_svg(W, H, title, desc))
    out.append(f'<defs><clipPath id="paperClip"><rect x="2.6" y="2.6" width="{W - 5.2}" height="{H - 5.2}" rx="{rx}"/></clipPath></defs>')
    out.append(k.paper_base(W, H, seed=11, rx=rx))

    out.append('<g clip-path="url(#paperClip)">')
    # 很淡的纸张底晕
    out.append(k.wash(600, 56, 170, 52, k.BLUE, 0.10, seed=22))
    out.append(k.wash(112, 468, 150, 52, k.GREEN, 0.09, seed=24))
    out.append(k.wash(1416, 460, 120, 64, k.AMBER, 0.16, seed=23))

    # 右侧动态太阳，先画，左侧文字和小雪人压在它上面
    out.append(sun_wheel(cx=1166, cy=250, radius=330, seal_r=62, rings=27,
                         first_r=78, last_r=318, ring_w=3.0, glyph_size=58, seed=101))

    # 顶部小签
    out.append(k.pill(76, 40, "GITHUB · 个人主页", 15, k.CARD, k.INK, 1.7, 15, 34, k.SUB, dot=k.AMBER_T)[0])

    # 名字：大号墨字压在一条蓝色荧光笔痕上
    name = "lanlanLZ"
    name_x, baseline, name_size = 72, 220, 136
    name_w = k.text_w(name, name_size)
    out.append(f'<path d="{k.rough_rect(name_x - 6, baseline - 46, name_w + 18, 55, r=10, amp=2.0, seed=77)}" '
               f'fill="{k.BLUE}" opacity="0.55"/>')
    out.append(k.text(name_x, baseline, name, name_size, k.INK, "heavy"))
    out.append(k.sparkle(name_x + name_w + 24, baseline - 92, 13, k.AMBER_T, 2.7))
    out.append(k.sparkle(name_x - 16, baseline - 88, 8, k.BLUE_T, 2.2))

    # 三枚主题标签
    tags = [
        ("Steam 汉化", k.BLUE, k.BLUE_T, k.BLUE_BG),
        ("小工具", k.AMBER, k.AMBER_T, k.AMBER_BG),
        ("Agent 技能", k.GREEN, k.GREEN_T, k.GREEN_BG),
    ]
    x = 76.0
    for label, base, dark, light in tags:
        svg, pw = k.pill(x, 270, label, 21.5, light, k.INK, 1.8, 20, 48, k.SUB, dot=base, weight="medium")
        out.append(svg)
        x += pw + 14

    # 底部一句短记
    note = "一边拆，一边记。"
    out.append(k.text(80, 408, note, 26, k.SUB, "medium"))
    note_w = k.text_w(note, 26)
    out.append(k.wavy_line(80, 424, 80 + note_w + 16, 424, amp=1.8, waves=5.5,
                           color=k.AMBER_T, width=2.2, opacity=0.8, seed=9))
    out.append(k.sparkle(80 + note_w + 38, 396, 7, k.GREEN_T, 2.0))

    # 小雪人从太阳左边探出来
    out.append(snowman(858, 412, 0.82))
    out.append(k.sparkle(900, 350, 8, k.BLUE_T, 2.2))
    out.append(k.sparkle(932, 132, 10, k.GREEN_T, 2.2))
    out.append(k.sparkle(1382, 394, 8, k.AMBER_T, 2.2))
    out.append("</g>")

    # 重新描一遍纸边，让太阳的圆盘被裁在圆角纸页里面
    out.append(f'<path d="{k.rough_rect(3.2, 3.2, W - 6.4, H - 6.4, rx, 1.3, 11)}" fill="none" '
               f'stroke="{k.INK}" stroke-width="2.4" stroke-linejoin="round"/>')
    out.append(k.glyph_defs())
    out.append("</svg>")
    return "".join(out)


def render_mobile() -> str:
    k.reset()
    W, H = 680, 790
    rx = 22
    title = "lanlanLZ · GitHub 个人主页封面 · 手机版"
    desc = ("纸墨手绘风手机封面：上方是 lanlanLZ 的名字和三枚标签——Steam 汉化、小工具、Agent 技能，"
            "下方是一轮带断口墨线圆环的金色太阳，圆环缓慢旋转，中心的橙色印章写着“译”。")
    out: list[str] = []
    out.append(k.open_svg(W, H, title, desc))
    out.append(f'<defs><clipPath id="paperClip"><rect x="2.6" y="2.6" width="{W - 5.2}" height="{H - 5.2}" rx="{rx}"/></clipPath></defs>')
    out.append(k.paper_base(W, H, seed=13, rx=rx))

    out.append('<g clip-path="url(#paperClip)">')
    out.append(k.wash(600, 54, 128, 56, k.BLUE, 0.11, seed=22))
    out.append(k.wash(60, 742, 140, 64, k.GREEN, 0.10, seed=24))
    out.append(k.wash(650, 714, 130, 70, k.AMBER, 0.16, seed=23))

    # 手机版太阳放在画面下半部，圆环同样各自缓慢旋转
    out.append(sun_wheel(cx=340, cy=552, radius=238, seal_r=46, rings=24,
                         first_r=56, last_r=230, ring_w=2.5, glyph_size=44,
                         seed=211, mobile=True))

    out.append(k.pill(34, 28, "GITHUB · 个人主页", 14, k.CARD, k.INK, 1.6, 12, 28, k.SUB, dot=k.AMBER_T)[0])

    name = "lanlanLZ"
    name_x, baseline, name_size = 30, 170, 112
    name_w = k.text_w(name, name_size)
    out.append(f'<path d="{k.rough_rect(name_x - 5, baseline - 38, name_w + 14, 45, r=8, amp=1.8, seed=77)}" '
               f'fill="{k.BLUE}" opacity="0.55"/>')
    out.append(k.text(name_x, baseline, name, name_size, k.INK, "heavy"))
    out.append(k.sparkle(name_x + name_w + 22, baseline - 72, 11, k.AMBER_T, 2.4))

    tags = [
        ("Steam 汉化", k.BLUE, k.BLUE_T, k.BLUE_BG),
        ("小工具", k.AMBER, k.AMBER_T, k.AMBER_BG),
        ("Agent 技能", k.GREEN, k.GREEN_T, k.GREEN_BG),
    ]
    x = 34.0
    for label, base, dark, light in tags:
        svg, pw = k.pill(x, 212, label, 19.5, light, k.INK, 1.7, 16, 42, k.SUB, dot=base, weight="medium")
        out.append(svg)
        x += pw + 11

    note = "一边拆，一边记。"
    out.append(k.text(38, 300, note, 23, k.SUB, "medium"))
    note_w = k.text_w(note, 23)
    out.append(k.wavy_line(38, 314, 38 + note_w + 14, 314, amp=1.6, waves=5.0,
                           color=k.AMBER_T, width=2.0, opacity=0.8, seed=9))

    # 小雪人站在太阳右上方，像贴在纸页上的小贴纸
    out.append(snowman(494, 356, 0.68))
    out.append(k.sparkle(556, 320, 8, k.AMBER_T, 2.1))
    out.append(k.sparkle(606, 408, 7, k.BLUE_T, 2.0))
    out.append(k.sparkle(78, 690, 8, k.GREEN_T, 2.0))
    out.append("</g>")

    out.append(f'<path d="{k.rough_rect(3.2, 3.2, W - 6.4, H - 6.4, rx, 1.3, 13)}" fill="none" '
               f'stroke="{k.INK}" stroke-width="2.4" stroke-linejoin="round"/>')
    out.append(k.glyph_defs())
    out.append("</svg>")
    return "".join(out)


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    desktop = render_desktop()
    mobile = render_mobile()
    for name, svg in (("cover.svg", desktop), ("cover-mobile.svg", mobile)):
        (ASSETS / name).write_text(svg, encoding="utf-8", newline="\n")
        print(f"wrote assets/{name}: {len(svg):,} chars")
    if k.MISSING:
        print("警告：以下字符不在字形子集里，已退回系统字体：" + "".join(sorted(k.MISSING)))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
