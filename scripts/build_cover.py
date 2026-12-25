#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 GitHub 个人主页的纸墨手绘风动态封面（桌面 + 手机两张 SVG）。

封面只留视觉元素：名字、三枚主题标签、一句短记，以及一只举着纸风车
的小雪人。风车的四片粉彩纸翼缓缓转动，外圈的断续风线与小星芒慢慢
绕转；静态图（cover.png / cover-mobile.png）由浏览器另存，作为
reduced-motion 的降级。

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

# 纸风车四色：蓝、粉、绿、杏，都是纸墨手账里已有的粉彩，不另起高饱和色
BLADE_SETS = (
    ("#A9D4EB", "#7FB6D4", k.BLUE_T),      # 右：天蓝
    ("#F2B8C4", "#D790A2", k.PINK_T),      # 下：藕粉
    ("#A9DDB6", "#7FBF96", k.GREEN_T),     # 左：豆绿
    ("#F4D0AC", "#DDB58C", k.AMBER_T),     # 上：杏子
)
STICK_OUTER = k.INK
STICK_INNER = "#DEB783"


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


def snowflake(cx: float, cy: float, r: float, color: str, width: float = 1.6,
              opacity: float = 0.75, seed: int = 1) -> str:
    """手绘小雪花：三道轻轻抖动的短线交叉。"""
    out: list[str] = []
    for idx, ang in enumerate((18, 78, 138)):
        a = math.radians(ang)
        dx, dy = r * math.cos(a), r * math.sin(a)
        out.append(k.rough_line(cx - dx, cy - dy, cx + dx, cy + dy, amp=0.45,
                                color=color, width=width, opacity=opacity, seed=seed + idx * 5))
    return "".join(out)


def drift(content: str, dx: float, dy: float, dur: float, begin: float = 0.0) -> str:
    """把一小段画面包进缓慢漂浮的 SMIL 动画。"""
    return (f'<g>{content}<animateTransform attributeName="transform" attributeType="XML" '
            f'type="translate" values="0 0; {k.num(dx)} {k.num(dy)}; 0 0" '
            f'dur="{k.num(dur)}s" begin="-{k.num(begin)}s" repeatCount="indefinite"/></g>')


def wind_halo(cx: float, cy: float, radius: float, mobile: bool = False) -> str:
    """风车外圈的两道断续风线：一蓝一杏，方向相反地慢慢绕转。"""
    out: list[str] = [f'<g transform="translate({k.num(cx)} {k.num(cy)})">']
    dur_a = 52.0 if mobile else 72.0
    dur_b = 72.0 if mobile else 96.0
    wob = 0.58 if mobile else 0.65

    # 外层：淡蓝实线断弧 + 三颗随弧线慢慢公转的小星芒
    out.append(f'<g><animateTransform attributeName="transform" attributeType="XML" type="rotate" '
               f'from="0" to="360" dur="{k.num(dur_a)}s" repeatCount="indefinite"/>')
    d = broken_ring(radius, 208, seed=501 if not mobile else 511, wobble=wob, step_deg=3.2)
    out.append(f'<g transform="rotate(-166)"><path d="{d}" fill="none" stroke="{k.BLUE_T}" '
               f'stroke-width="{k.num(1.9 if mobile else 2.0)}" stroke-linecap="round" opacity="0.32"/></g>')
    orbit_sparks = (
        (-136, -2.0, 7.2 if mobile else 7.8, k.GREEN_T),
        (-54, -1.0, 6.0 if mobile else 6.6, k.AMBER_T),
        (18, 1.0, 6.8 if mobile else 7.2, k.BLUE_T),
    )
    for ang, dr, size, color in orbit_sparks:
        a = math.radians(ang)
        rr = radius + dr
        out.append(k.sparkle(rr * math.cos(a), rr * math.sin(a), size, color, 2.0))
    out.append("</g>")

    # 内层：杏色虚线弧，反向慢慢绕，填一点暖色又不抢戏
    out.append(f'<g><animateTransform attributeName="transform" attributeType="XML" type="rotate" '
               f'from="360" to="0" dur="{k.num(dur_b)}s" repeatCount="indefinite"/>')
    d2 = broken_ring(radius - (10 if mobile else 11), 138, seed=601 if not mobile else 611, wobble=wob * 0.9, step_deg=3.2)
    out.append(f'<g transform="rotate(18)"><path d="{d2}" fill="none" stroke="{k.AMBER_T}" '
               f'stroke-width="{k.num(1.75 if mobile else 1.85)}" stroke-linecap="round" opacity="0.46" '
               f'stroke-dasharray="2.4 8"/></g>')
    out.append("</g>")

    out.append("</g>")
    return "".join(out)


def dowel(x1: float, y1: float, x2: float, y2: float, mobile: bool = False) -> str:
    """雪人手里那根细木棍：墨线在外，浅木色在内。"""
    w1 = 5.4 if mobile else 6.2
    w2 = 2.8 if mobile else 3.2
    return (k.rough_line(x1, y1, x2, y2, amp=0.6, color=STICK_OUTER, width=w1, opacity=0.92, seed=81)
            + k.rough_line(x1, y1, x2, y2, amp=0.35, color=STICK_INNER, width=w2, opacity=1.0, seed=82))


def pinwheel(cx: float, cy: float, radius: float, hub_r: float, dur: float,
             seed: int = 401, mobile: bool = False) -> str:
    """纸风车：四片粉彩纸翼绕中心缓慢转动，中心只留一枚小小的奶油色钉扣。"""
    s = radius / 200.0
    f = lambda v: k.num(v * s)
    base = (f"M {f(-3)} 0 L {f(196)} {f(-34)} "
            f"C {f(206)} {f(36)} {f(158)} {f(130)} {f(86)} {f(174)} "
            f"C {f(84)} {f(118)} {f(48)} {f(46)} {f(-3)} 0 Z")
    shade = (f"M {f(196)} {f(-34)} C {f(206)} {f(36)} {f(158)} {f(130)} {f(86)} {f(174)} "
             f"C {f(130)} {f(118)} {f(168)} {f(58)} {f(196)} {f(-34)} Z")
    crease = f"M {f(196)} {f(-34)} Q {f(104)} {f(16)} {f(0)} {f(4)}"
    line_w = 1.85 if mobile else 2.05
    out: list[str] = [f'<g transform="translate({k.num(cx)} {k.num(cy)})">']

    # 转动的只有四片纸翼，中心的小钉扣保持正立
    out.append(f'<g><animateTransform attributeName="transform" attributeType="XML" type="rotate" '
               f'from="0" to="360" dur="{k.num(dur)}s" repeatCount="indefinite"/>')
    for i, (fill, sh, accent) in enumerate(BLADE_SETS):
        out.append(f'<g transform="rotate({i * 90})">')
        out.append(f'<path d="{base}" fill="{fill}" stroke="{k.INK}" stroke-width="{k.num(line_w)}" stroke-linejoin="round"/>')
        out.append(f'<path d="{shade}" fill="{sh}" opacity="0.52"/>')
        out.append(f'<path d="{crease}" fill="none" stroke="{k.INK}" stroke-width="{k.num(1.05 * s)}" '
                   f'opacity="0.32" stroke-linecap="round"/>')
        out.append("</g>")
    out.append("</g>")

    # 中心钉扣：小奶油圆钮 + 杏色圆钉头，不印任何文字
    hub_edge = 1.95 if mobile else 2.1
    out.append(f'<path d="{k.rough_circle(0, 0, hub_r, amp=0.5, n=24, seed=seed + 3)}" fill="#FFFDF6" '
               f'stroke="{k.INK}" stroke-width="{k.num(hub_edge)}" stroke-linejoin="round"/>')
    out.append(f'<circle r="{k.num(hub_r * 0.44)}" fill="{k.AMBER}" stroke="{k.INK}" '
               f'stroke-width="{k.num(1.1 if mobile else 1.2)}"/>')
    out.append(f'<circle cx="{k.num(-hub_r * 0.15)}" cy="{k.num(-hub_r * 0.16)}" r="{k.num(hub_r * 0.12)}" '
               f'fill="#FFFDF6" opacity="0.9"/>')
    out.append("</g>")
    return "".join(out)


def render_desktop() -> str:
    k.reset()
    W, H = 1440, 500
    rx = 26
    title = "lanlanLZ · GitHub 个人主页封面"
    desc = ("纸墨手绘风封面：米色纸上写着 lanlanLZ 和三枚标签——Steam 汉化、小工具、Agent 技能，"
            "下面是一句“一边拆，一边记。”；右边一只大雪人举着粉彩纸风车，纸风车缓缓转动，"
            "外圈的风线和星芒慢慢绕行。")
    out: list[str] = []
    out.append(k.open_svg(W, H, title, desc))
    out.append(f'<defs><clipPath id="paperClip"><rect x="2.6" y="2.6" width="{W - 5.2}" height="{H - 5.2}" rx="{rx}"/></clipPath></defs>')
    out.append(k.paper_base(W, H, seed=11, rx=rx))

    out.append('<g clip-path="url(#paperClip)">')
    # 淡淡的纸张底晕，仍是纸墨手账里的粉彩
    out.append(k.wash(1100, 256, 250, 186, k.BLUE, 0.12, seed=22))
    out.append(k.wash(1308, 446, 112, 38, k.GREEN, 0.11, seed=24))
    out.append(k.wash(892, 478, 158, 34, k.AMBER, 0.12, seed=23))

    # 右侧场景：雪人举着纸风车
    HX, HY = 1170, 232
    SNX, SNY, SNS = 900, 384, 1.36
    out.append(wind_halo(HX, HY, 164))
    hand_x, hand_y = SNX + 53 * SNS, SNY + 13 * SNS
    out.append(dowel(hand_x, hand_y, HX, HY))
    out.append(pinwheel(HX, HY, radius=136, hub_r=11, dur=24, seed=401))
    out.append(snowman(SNX, SNY, SNS))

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

    # 四周几粒轻轻飘动的雪花与星芒，像冬日里随手点上去的
    flakes = (
        (792, 108, 8.0, k.GREEN_T, 0.58, 2.2, 4.5, 5.6, 0.4, 61),
        (1348, 76, 8.5, k.BLUE_T, 0.55, -2.0, 4.0, 6.4, 1.3, 62),
        (1322, 452, 7.0, k.AMBER_T, 0.62, 2.4, -4.0, 5.8, 0.9, 63),
        (778, 318, 6.5, k.BLUE_T, 0.55, -2.0, 3.5, 5.0, 2.1, 64),
    )
    for (fx, fy, fr, fc, fo, dx, dy, fdur, fbegin, fseed) in flakes:
        out.append(drift(snowflake(fx, fy, fr, fc, width=1.9, opacity=fo, seed=fseed), dx, dy, fdur, fbegin))
    out.append(drift(k.sparkle(1362, 318, 7.5, k.PINK_T, 2.1), 2.0, -4.0, 6.0, 1.6))
    out.append(drift(k.sparkle(884, 186, 8.5, k.BLUE_T, 2.2), -2.2, 3.2, 5.4, 0.6))
    out.append("</g>")

    # 重新描一遍纸边，让场景自然收进圆角纸页
    out.append(f'<path d="{k.rough_rect(3.2, 3.2, W - 6.4, H - 6.4, rx, 1.3, 11)}" fill="none" '
               f'stroke="{k.INK}" stroke-width="2.4" stroke-linejoin="round"/>')
    out.append(k.glyph_defs())
    out.append("</svg>")
    return "".join(out)


def render_mobile() -> str:
    k.reset(clear_missing=False)
    W, H = 680, 790
    rx = 22
    title = "lanlanLZ · GitHub 个人主页封面 · 手机版"
    desc = ("纸墨手绘风手机封面：上方是 lanlanLZ 的名字和三枚标签——Steam 汉化、小工具、Agent 技能，"
            "下面是一句“一边拆，一边记。”；下半部一只大雪人举着粉彩纸风车，纸风车缓缓转动，"
            "外圈的风线和星芒慢慢绕行。")
    out: list[str] = []
    out.append(k.open_svg(W, H, title, desc))
    out.append(f'<defs><clipPath id="paperClip"><rect x="2.6" y="2.6" width="{W - 5.2}" height="{H - 5.2}" rx="{rx}"/></clipPath></defs>')
    out.append(k.paper_base(W, H, seed=13, rx=rx))

    out.append('<g clip-path="url(#paperClip)">')
    out.append(k.wash(600, 58, 128, 50, k.BLUE, 0.10, seed=22))
    out.append(k.wash(446, 548, 208, 178, k.BLUE, 0.12, seed=23))
    out.append(k.wash(72, 740, 128, 42, k.GREEN, 0.11, seed=24))
    out.append(k.wash(622, 730, 108, 42, k.AMBER, 0.12, seed=25))

    # 下半部：一只大雪人举着纸风车，风车轻轻转动
    HX, HY = 432, 540
    SNX, SNY, SNS = 196, 650, 1.28
    out.append(wind_halo(HX, HY, 148, mobile=True))
    hand_x, hand_y = SNX + 53 * SNS, SNY + 13 * SNS
    out.append(dowel(hand_x, hand_y, HX, HY, mobile=True))
    out.append(pinwheel(HX, HY, radius=120, hub_r=10, dur=18, seed=411, mobile=True))
    out.append(snowman(SNX, SNY, SNS))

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

    # 页脚空白处的小雪花与星芒
    flakes = (
        (92, 400, 7.0, k.GREEN_T, 0.58, 2.0, 4.0, 4.8, 0.3, 71),
        (630, 376, 6.5, k.BLUE_T, 0.55, -1.6, 3.4, 5.4, 1.2, 72),
        (620, 708, 6.0, k.AMBER_T, 0.62, 1.8, -3.4, 5.0, 0.8, 73),
        (128, 536, 5.5, k.BLUE_T, 0.55, -1.6, 3.0, 4.4, 1.8, 74),
    )
    for (fx, fy, fr, fc, fo, dx, dy, fdur, fbegin, fseed) in flakes:
        out.append(drift(snowflake(fx, fy, fr, fc, width=1.7, opacity=fo, seed=fseed), dx, dy, fdur, fbegin))
    out.append(drift(k.sparkle(100, 660, 7.5, k.PINK_T, 2.0), 1.6, -3.2, 5.2, 1.4))
    out.append(drift(k.sparkle(624, 486, 6.5, k.AMBER_T, 2.0), -1.6, 3.0, 4.8, 0.5))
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
