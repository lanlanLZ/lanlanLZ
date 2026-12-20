#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""纸墨手账风的 SVG 小工具：抖动墨线、纸片卡片、字形路径文字。

文字优先使用 scripts/wenkai_glyphs.py 里的霞鹜文楷轮廓（OFL 1.1 子集），
转成路径后在任意系统上显示一致；缺字时才退回系统楷体。
"""
from __future__ import annotations

import html
import math
import random
from xml.sax.saxutils import escape as xml_escape

try:
    from wenkai_glyphs import GLYPHS
except Exception:  # 字形子集还没生成时退回系统字体
    GLYPHS = {}

# 纸墨配色：与 Steam 汉化补丁角标的统计图、汉化工程库同一套
PAPER = "#FBF6EA"
CARD = "#FFFDF6"
INK = "#26221C"
SUB = "#6B6457"
RULE = "#D9CDB4"
TRACK = "#EEE4D0"
HILITE = "#FFF6DE"
BLUE = "#8FC7E8"
BLUE_T = "#2E7FB0"
BLUE_BG = "#E4F1FA"
AMBER = "#F5C46B"
AMBER_T = "#B98423"
AMBER_BG = "#FBF0D4"
GREEN = "#9BD7A8"
GREEN_T = "#3F8F5E"
GREEN_BG = "#E4F3E6"
PINK = "#F4A6B0"
PINK_T = "#B7525F"
PINK_BG = "#FBE4E7"
LAV = "#B9B4E8"
LAV_T = "#6460A8"
LAV_BG = "#ECEAF8"
HEAT = ["#EFE7D6", "#D6E8D0", "#B0D5AC", "#82BE8F", "#4F9568"]
FONT_FALLBACK = "KaiTi, STKaiti, 'LXGW WenKai', 'Kaiti SC', 'Noto Serif CJK SC', serif"

USED: set[str] = set()
MISSING: set[str] = set()


def reset() -> None:
    USED.clear()
    MISSING.clear()


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def num(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".")


def text(x: float, y: float, s: object, size: float = 16, color: str = INK,
         weight: str = "regular", opacity: float = 1.0, anchor: str = "start",
         rotate: float | None = None) -> str:
    """把文字画成字形路径（基线在 y）。anchor=start|middle|end。"""
    s = str(s)
    if not s:
        return ""
    if anchor in ("middle", "end"):
        w = text_w(s, size)
        x = x - w / 2 if anchor == "middle" else x - w
    if GLYPHS and all(ch in GLYPHS for ch in s):
        k = size / 1000.0
        strokes = {"regular": 0, "medium": 9, "bold": 20, "heavy": 30}
        stroke = strokes.get(weight, 0)
        group_attr = f' opacity="{num(opacity)}"' if opacity < 1 else ""
        if rotate is not None:
            group_attr += f' transform="translate({num(x)} {num(y)}) rotate({num(rotate)})"'
            x0, y0 = 0.0, 0.0
        else:
            x0, y0 = x, y
        head = (f'<g transform="translate({num(x0)} {num(y0)}) scale({k:.5f})" fill="{color}"'
                if rotate is None else
                f'<g transform="translate({num(x0)} {num(y0)}) scale({k:.5f})" fill="{color}"')
        if group_attr and rotate is not None:
            head = f'<g transform="translate({num(x)} {num(y)}) rotate({num(rotate)}) scale({k:.5f})" fill="{color}"'
        if stroke:
            head += f' stroke="{color}" stroke-width="{stroke}" stroke-linejoin="round"'
        if opacity < 1:
            head += f' opacity="{num(opacity)}"'
        head += ">"
        parts = [head]
        adv = 0.0
        for ch in s:
            d, a = GLYPHS[ch]
            USED.add(ch)
            if d:
                parts.append(f'<use href="#g{ord(ch):X}" x="{num(adv)}"/>')
            adv += a
        parts.append("</g>")
        return "".join(parts)
    for ch in s:
        if ch not in GLYPHS:
            MISSING.add(ch)
    # 缺字时退回本机字体；跨平台时可能出现少量字体差异
    attrs = [f'x="{num(x)}"', f'y="{num(y)}"', f'fill="{color}"', f'font-size="{num(size)}"',
             f'font-family="{FONT_FALLBACK}"', f'text-anchor="{anchor}"']
    if weight in ("bold", "heavy"):
        attrs.append('font-weight="700"')
    elif weight == "medium":
        attrs.append('font-weight="500"')
    if opacity < 1:
        attrs.append(f'opacity="{num(opacity)}"')
    if rotate is not None:
        attrs.append(f'transform="rotate({num(rotate)} {num(x)} {num(y)})"')
    return f'<text {" ".join(attrs)}>{xml_escape(s)}</text>'


def text_w(s: object, size: float) -> float:
    s = str(s)
    total = 0.0
    for ch in s:
        if ch in GLYPHS:
            total += GLYPHS[ch][1]
        else:
            total += 600 if ord(ch) > 0x2E7F else 520
    return total * size / 1000.0


def glyph_defs() -> str:
    """输出当前用到的字形 defs（放在 </svg> 前）。"""
    parts = ["<defs>"]
    for ch in sorted(USED):
        d = GLYPHS[ch][0]
        if d:
            parts.append(f'<path id="g{ord(ch):X}" d="{d}"/>')
    parts.append("</defs>")
    return "".join(parts)


def rough_rect(x: float, y: float, w: float, h: float, r: float = 10, amp: float = 1.2,
               seed: int = 1) -> str:
    """带确定性抖动的圆角矩形路径，模仿手绘墨线。"""
    rnd = random.Random(seed)
    pts: list[tuple[float, float]] = []

    def line(x1: float, y1: float, x2: float, y2: float, n: int) -> None:
        for i in range(n):
            t = i / n
            pts.append((x1 + (x2 - x1) * t + rnd.uniform(-amp, amp) * 0.25,
                        y1 + (y2 - y1) * t + rnd.uniform(-amp, amp) * 0.25))

    def arc(cx: float, cy: float, a0: float, a1: float, n: int) -> None:
        for i in range(n):
            a = a0 + (a1 - a0) * (i / n)
            rr = r + rnd.uniform(-amp, amp) * 0.35
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))

    line(x + r, y, x + w - r, y, max(6, int(w / 26)))
    arc(x + w - r, y + r, -1.5708, 0, 6)
    line(x + w, y + r, x + w, y + h - r, max(4, int(h / 22)))
    arc(x + w - r, y + h - r, 0, 1.5708, 6)
    line(x + w - r, y + h, x + r, y + h, max(6, int(w / 26)))
    arc(x + r, y + h - r, 1.5708, 3.1416, 6)
    line(x, y + h - r, x, y + r, max(4, int(h / 22)))
    arc(x + r, y + r, 3.1416, 4.7124, 6)
    pts.append(pts[0])
    return "M " + " L ".join(f"{p[0]:.2f} {p[1]:.2f}" for p in pts) + " Z"


def card(x: float, y: float, w: float, h: float, fill: str = CARD, r: float = 11,
         seed: int = 1, sw: float = 1.8, stroke: str = INK, amp: float = 1.1) -> str:
    return (f'<path d="{rough_rect(x, y, w, h, r, amp, seed)}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')


def pill(x: float, y: float, label: str, size: float = 15, fill: str = CARD,
         stroke: str = INK, sw: float = 1.6, pad_x: float = 14, h: float = 30,
         color: str = INK, dot: str | None = None, weight: str = "regular",
         rx: float | None = None) -> tuple[str, float]:
    """画一枚胶囊标签，返回 (svg, 宽度)。传入 y 为胶囊顶部。"""
    tw = text_w(label, size)
    dot_w = (size * 0.52 + 8) if dot else 0
    w = pad_x * 2 + dot_w + tw
    r = h / 2 if rx is None else rx
    parts = [f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="{num(r)}" '
             f'fill="{fill}" stroke="{stroke}" stroke-width="{num(sw)}"/>']
    tx = x + pad_x
    if dot:
        parts.append(f'<circle cx="{num(tx + size * 0.26)}" cy="{num(y + h / 2)}" r="{num(size * 0.24)}" '
                     f'fill="{dot}" stroke="{stroke}" stroke-width="1.2"/>')
        tx += dot_w
    parts.append(text(tx, y + h / 2 + size * 0.36, label, size, color, weight))
    return "".join(parts), w


def wavy_line(x1: float, y1: float, x2: float, y2: float, amp: float = 2.5,
              waves: float = 6, color: str = INK, width: float = 2.0,
              opacity: float = 1.0, seed: int = 1) -> str:
    """沿两点之间画一条轻轻起伏的手绘线。"""
    rnd = random.Random(seed)
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length, dx / length
    n = max(12, int(waves * 8))
    pts = []
    for i in range(n + 1):
        t = i / n
        off = math.sin(t * waves * math.pi * 2) * amp * (0.65 + 0.35 * math.sin(t * math.pi))
        off += rnd.uniform(-amp, amp) * 0.18
        pts.append((x1 + dx * t + nx * off, y1 + dy * t + ny * off))
    d = "M " + " L ".join(f"{p[0]:.2f} {p[1]:.2f}" for p in pts)
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{num(width)}" '
            f'stroke-linecap="round" opacity="{num(opacity)}"/>')


def rough_line(x1: float, y1: float, x2: float, y2: float, amp: float = 0.9,
               color: str = INK, width: float = 2.0, opacity: float = 1.0,
               seed: int = 1, dash: str | None = None) -> str:
    rnd = random.Random(seed)
    n = max(4, int(math.hypot(x2 - x1, y2 - y1) / 22))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x1 + (x2 - x1) * t + rnd.uniform(-amp, amp) * 0.35,
                    y1 + (y2 - y1) * t + rnd.uniform(-amp, amp) * 0.35))
    d = "M " + " L ".join(f"{p[0]:.2f} {p[1]:.2f}" for p in pts)
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{num(width)}" '
            f'stroke-linecap="round" opacity="{num(opacity)}"{extra}/>')


def rough_circle(cx: float, cy: float, r: float, amp: float = 1.2, n: int = 44,
                 seed: int = 1) -> str:
    rnd = random.Random(seed)
    pts = []
    for i in range(n + 1):
        a = i / n * math.tau
        rr = r + rnd.uniform(-amp, amp) * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return "M " + " L ".join(f"{p[0]:.2f} {p[1]:.2f}" for p in pts) + " Z"


def star_points(cx: float, cy: float, r_outer: float, r_inner: float,
                rotation: float = -90.0) -> list[tuple[float, float]]:
    pts = []
    for i in range(10):
        r = r_outer if i % 2 == 0 else r_inner
        a = math.radians(rotation + i * 36)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def star(cx: float, cy: float, r: float = 8.0, fill: str = AMBER, stroke: str = INK,
         sw: float = 1.5, rotation: float = -90.0) -> str:
    pts = star_points(cx, cy, r, r * 0.45, rotation)
    d = "M " + " L ".join(f"{p[0]:.2f} {p[1]:.2f}" for p in pts) + " Z"
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{num(sw)}" '
            f'stroke-linejoin="round"/>')


def sparkle(cx: float, cy: float, r: float = 10.0, color: str = AMBER_T,
            width: float = 2.4) -> str:
    """四角小星芒涂鸦。"""
    k = r * 0.28
    d = (f"M {num(cx)} {num(cy - r)} Q {num(cx + k)} {num(cy - k)} {num(cx + r)} {num(cy)} "
         f"Q {num(cx + k)} {num(cy + k)} {num(cx)} {num(cy + r)} "
         f"Q {num(cx - k)} {num(cy + k)} {num(cx - r)} {num(cy)} "
         f"Q {num(cx - k)} {num(cy - k)} {num(cx)} {num(cy - r)} Z")
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{num(width)}" stroke-linejoin="round"/>'


def check(cx: float, cy: float, size: float = 8.0, color: str = GREEN_T,
          width: float = 2.8) -> str:
    d = (f"M {num(cx - size)} {num(cy)} L {num(cx - size * 0.25)} {num(cy + size * 0.72)} "
         f"L {num(cx + size)} {num(cy - size * 0.68)}")
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{num(width)}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def open_svg(w: int, h: int, title: str, desc: str) -> str:
    return ("<svg xmlns=\"http://www.w3.org/2000/svg\" "
            "xmlns:xlink=\"http://www.w3.org/1999/xlink\" "
            f"viewBox=\"0 0 {w} {h}\" width=\"{w}\" height=\"{h}\" role=\"img\" "
            "aria-labelledby=\"title desc\">"
            f"<title id=\"title\">{esc(title)}</title><desc id=\"desc\">{esc(desc)}</desc>")


def paper_base(w: int, h: int, seed: int = 3, rx: int = 24) -> str:
    """整张纸底：圆角米色纸面 + 抖动墨线外框 + 轻微纸纤维点。"""
    rnd = random.Random(seed)
    parts = [f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="{rx}" fill="{PAPER}"/>']
    # 纸纤维 / 小墨点：数量少、颜色淡，缩小后基本只是很轻的纸感
    for _ in range(max(24, (w * h) // 26000)):
        x = rnd.uniform(18, w - 18)
        y = rnd.uniform(18, h - 18)
        r = rnd.choice([0.7, 0.8, 0.9, 1.0, 1.2])
        parts.append(f'<circle cx="{num(x)}" cy="{num(y)}" r="{num(r)}" fill="#D8C9AD" opacity="{num(rnd.uniform(0.22, 0.5))}"/>')
    parts.append(f'<path d="{rough_rect(3.2, 3.2, w - 6.4, h - 6.4, rx, 1.3, seed)}" fill="none" '
                 f'stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>')
    return "".join(parts)


def wash(cx: float, cy: float, rx: float, ry: float, color: str, opacity: float = 0.22,
         seed: int = 1) -> str:
    """不规则淡彩底纹，像彩铅 / 淡墨晕开。"""
    rnd = random.Random(seed)
    n = 28
    pts = []
    for i in range(n):
        a = i / n * math.tau
        rr = 1 + rnd.uniform(-0.06, 0.06)
        pts.append((cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a)))
    d = "M " + " L ".join(f"{p[0]:.2f} {p[1]:.2f}" for p in pts) + " Z"
    return f'<path d="{d}" fill="{color}" opacity="{num(opacity)}"/>'
