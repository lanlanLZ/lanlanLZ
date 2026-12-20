#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 GitHub 个人主页的纸墨风封面（桌面 + 手机两张 SVG）。

用法：
    python scripts/build_cover.py

输出：
    assets/cover.svg         桌面版（1200×460）
    assets/cover-mobile.svg  手机版（680×716）
"""
from __future__ import annotations

from pathlib import Path

import svg_kit as k

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

ROWS = [
    ("蓝", "补", "Steam 补丁角标", "油猴脚本", "blue"),
    ("绿", "库", "汉化工程库", "12 个工程", "green"),
    ("黄", "逆", "汉化逆向技能", "11 类卡点", "amber"),
]
COLORS = {
    "blue": (k.BLUE, k.BLUE_T, k.BLUE_BG),
    "green": (k.GREEN, k.GREEN_T, k.GREEN_BG),
    "amber": (k.AMBER, k.AMBER_T, k.AMBER_BG),
}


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
    for i, (bx, by) in enumerate(((-1, 34), (0, 50))):
        px, py = P(bx, by)
        out.append(f'<circle cx="{k.num(px)}" cy="{k.num(py)}" r="{3.0 * s:.2f}" fill="#E39A8B" stroke="{k.INK}" stroke-width="{1.1 * s:.2f}"/>')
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
    smile_pts = [(x, y) for x, y in ((-9, -4), (-4, 2), (2, 3), (8, -3))]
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
    out.append(f'<line x1="{band.split()[0]}" y1="{band.split()[1]}" x2="{band.split()[2]}" y2="{band.split()[3]}" '
               f'stroke="{k.AMBER}" stroke-width="{5.2 * s:.2f}" stroke-linecap="round" opacity="0.95"/>')
    brim = " ".join(f"{k.num(P(x, y)[0])} {k.num(P(x, y)[1])}" for x, y in ((-27, -31), (28, -30)))
    out.append(f'<line x1="{brim.split()[0]}" y1="{brim.split()[1]}" x2="{brim.split()[2]}" y2="{brim.split()[3]}" '
               f'stroke="{k.INK}" stroke-width="{4.0 * s:.2f}" stroke-linecap="round"/>')
    return "".join(out)


def _workbench(x: float, y: float, w: float, h: float, mobile: bool = False) -> list[str]:
    out: list[str] = []
    base, dark, light = k.CARD, k.INK, k.INK
    out.append(k.card(x, y, w, h, fill=base, r=16 if not mobile else 14, seed=101, sw=2.2, amp=1.4))
    # 纸胶带
    tw = 92 if not mobile else 86
    out.append(f'<rect x="{k.num(x + w * 0.29)}" y="{k.num(y - 10)}" width="{tw}" height="19" rx="2" '
               f'fill="{k.AMBER}" opacity="0.58" transform="rotate(-4 {k.num(x + w * 0.29 + tw / 2)} {k.num(y + 1)})"/>')
    tx = x + (32 if not mobile else 28)
    out.append(k.text(tx, y + (42 if not mobile else 42), "工位上的小项目", 26 if not mobile else 25, k.INK, "bold"))
    sub = "都放在 GitHub 上，点开就能看" if not mobile else "都放在 GitHub 上，点开就能看"
    out.append(k.text(tx, y + (66 if not mobile else 66), sub, 14.5 if not mobile else 15.5, k.SUB))
    rx = x + (24 if not mobile else 24)
    rw = w - (48 if not mobile else 48)
    rh = 58 if not mobile else 62
    gap = 10 if not mobile else 13
    top = y + (84 if not mobile else 88)
    for i, (_cname, glyph, title, tag, col) in enumerate(ROWS):
        base_c, dark_c, light_c = COLORS[col]
        ry = top + i * (rh + gap)
        out.append(k.card(rx, ry, rw, rh, fill=light_c, r=10, seed=120 + i, sw=1.6, amp=0.9))
        ccx, ccy = rx + (31 if not mobile else 34), ry + rh / 2
        out.append(f'<circle cx="{k.num(ccx)}" cy="{k.num(ccy)}" r="{16 if not mobile else 18}" fill="{base_c}" '
                   f'stroke="{k.INK}" stroke-width="1.7"/>')
        gs = 18 if not mobile else 20
        out.append(k.text(ccx - k.text_w(glyph, gs) / 2, ccy + gs * 0.36, glyph, gs, k.INK, "bold"))
        title_size = 20.5 if not mobile else 22
        out.append(k.text(rx + (58 if not mobile else 64), ry + rh / 2 + title_size * 0.36, title, title_size, k.INK, "bold"))
        tag_size = 14.2 if not mobile else 15.5
        out.append(k.text(rx + rw - (15 if not mobile else 17), ry + rh / 2 + tag_size * 0.36, tag, tag_size, dark_c, "medium", anchor="end"))
    return out


def render_desktop() -> str:
    k.reset()
    W, H = 1200, 460
    title = "lanlanLZ · GitHub 个人主页封面"
    desc = "纸墨手账风封面：你好，我是 lanlanLZ。用 Agent 做汉化，也做一些让自己少走弯路的小工具。"
    out: list[str] = []
    out.append(k.open_svg(W, H, title, desc))
    out.append(k.paper_base(W, H, seed=11, rx=24))
    out.append(k.wash(640, 60, 150, 60, k.BLUE, 0.12, seed=22))
    out.append(k.wash(1040, 380, 150, 90, k.AMBER, 0.12, seed=23))
    out.append(k.wash(60, 400, 130, 56, k.GREEN, 0.11, seed=24))

    out.append(k.pill(48, 34, "GITHUB · lanlanLZ", 15, k.CARD, k.INK, 1.6, 13, 30, k.SUB, dot=k.AMBER_T)[0])

    prefix = "你好，我是 "
    name = "lanlanLZ"
    head_size = 64
    px = 48
    py = 148
    prefix_w = k.text_w(prefix, head_size)
    name_w = k.text_w(name, head_size)
    out.append(f'<path d="{k.rough_rect(px + prefix_w - 5, py - 52, name_w + 12, 58, r=9, amp=2.0, seed=77)}" '
               f'fill="{k.BLUE}" opacity="0.42"/>')
    out.append(k.text(px, py, prefix, head_size, k.INK, "bold"))
    out.append(k.text(px + prefix_w, py, name, head_size, k.INK, "heavy"))
    out.append(k.sparkle(px + prefix_w + name_w + 16, py - 44, 11, k.AMBER_T, 2.6))
    out.append(k.sparkle(px + 6, py - 40, 7, k.BLUE_T, 2.2))

    out.append(k.text(48, 204, "用 Agent 做汉化，也做一些让自己少走弯路的小工具。", 22.5, k.INK))
    out.append(k.text(48, 258, "不是科班出身的程序员，喜欢把玩不懂的东西一点点拆开。", 16.5, k.SUB))
    out.append(k.text(48, 288, "试通了就把过程记下来：汉化、脚本、技能，都是这么攒出来的。", 16.5, k.SUB))

    tags = [("游戏汉化", k.BLUE, k.BLUE_T, k.BLUE_BG), ("小工具", k.AMBER, k.AMBER_T, k.AMBER_BG), ("Agent 技能", k.GREEN, k.GREEN_T, k.GREEN_BG)]
    x = 48.0
    for label, base, dark, light in tags:
        svg, pw = k.pill(x, 350, label, 16, light, k.INK, 1.6, 15, 34, k.SUB, dot=base)
        out.append(svg)
        x += pw + 12
    out.append(k.text(48, 424, "很高兴认识你，欢迎随便逛逛。", 18, k.SUB))
    out.append(k.rough_line(48 + k.text_w("很高兴认识你，欢迎随便逛逛。", 18) + 8, 420, 420, 420,
                            amp=1.2, color=k.AMBER_T, width=2.0, opacity=0.7, seed=9))

    out.extend(_workbench(742, 104, 418, 316))
    out.append(snowman(1112, 58, 0.62))
    out.append(k.sparkle(1040, 50, 9, k.BLUE_T, 2.2))
    out.append(k.sparkle(1164, 136, 7.5, k.AMBER_T, 2.0))
    out.append(k.sparkle(1042, 392, 7, k.GREEN_T, 2.0))
    out.append(k.glyph_defs())
    out.append("</svg>")
    return "".join(out)


def render_mobile() -> str:
    k.reset()
    W, H = 680, 716
    title = "lanlanLZ · GitHub 个人主页封面 · 手机版"
    desc = "纸墨手账风封面：你好，我是 lanlanLZ。用 Agent 做汉化，也做一些让自己少走弯路的小工具。"
    out: list[str] = []
    out.append(k.open_svg(W, H, title, desc))
    out.append(k.paper_base(W, H, seed=13, rx=22))
    out.append(k.wash(604, 52, 130, 60, k.BLUE, 0.12, seed=22))
    out.append(k.wash(620, 640, 130, 70, k.AMBER, 0.12, seed=23))

    out.append(k.pill(32, 28, "GITHUB · lanlanLZ", 14, k.CARD, k.INK, 1.6, 12, 28, k.SUB, dot=k.AMBER_T)[0])
    prefix, name, hs = "你好，我是 ", "lanlanLZ", 48
    px, py = 32, 110
    prefix_w = k.text_w(prefix, hs)
    name_w = k.text_w(name, hs)
    out.append(f'<path d="{k.rough_rect(px + prefix_w - 4, py - 40, name_w + 10, 44, r=8, amp=1.8, seed=77)}" '
               f'fill="{k.BLUE}" opacity="0.42"/>')
    out.append(k.text(px, py, prefix, hs, k.INK, "bold"))
    out.append(k.text(px + prefix_w, py, name, hs, k.INK, "heavy"))
    out.append(k.sparkle(px + prefix_w + name_w + 18, py - 34, 10, k.AMBER_T, 2.4))

    out.append(k.text(32, 156, "用 Agent 做汉化，也做一些让自己少走弯路的小工具。", 19.5, k.INK))
    out.append(k.text(32, 196, "不是科班出身的程序员，喜欢把玩不懂的东西一点点拆开。", 16, k.SUB))
    out.append(k.text(32, 224, "试通了就把过程记下来：汉化、脚本、技能，都是这么攒出来的。", 16, k.SUB))
    tags = [("游戏汉化", k.BLUE, k.BLUE_T, k.BLUE_BG), ("小工具", k.AMBER, k.AMBER_T, k.AMBER_BG), ("Agent 技能", k.GREEN, k.GREEN_T, k.GREEN_BG)]
    x = 32.0
    for label, base, dark, light in tags:
        svg, pw = k.pill(x, 250, label, 15.5, light, k.INK, 1.6, 14, 32, k.SUB, dot=base)
        out.append(svg)
        x += pw + 11
    out.append(k.text(32, 320, "很高兴认识你，欢迎随便逛逛。", 17.5, k.SUB))

    out.extend(_workbench(32, 350, 616, 336, mobile=True))
    out.append(snowman(606, 302, 0.62))
    out.append(k.sparkle(540, 288, 9, k.BLUE_T, 2.2))
    out.append(k.sparkle(640, 680, 7, k.GREEN_T, 2.0))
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
