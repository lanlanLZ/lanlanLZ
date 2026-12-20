#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从霞鹜文楷里抽取本仓库 SVG 用到的字形，生成 scripts/wenkai_glyphs.py。

只在修改了面板文字、需要补字形时运行：
    python scripts/build_glyphs.py

字体来源：LXGW WenKai Regular（SIL Open Font License 1.1）。仓库只保存
抽出来的矢量轮廓子集，不随仓库分发字体文件。
"""
from __future__ import annotations

import ast
import string
import sys
from pathlib import Path

import glyph_extract as ge

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
FONT = Path(r"D:\DeepSeekWork\游戏汉化\02_工具与依赖\字体\04_楷体\LXGWWenKai-Regular.ttf")
OUT = SCRIPTS / "wenkai_glyphs.py"

EXTRA = "·—…‘’“”《》【】（）：；，。！？、↑↓→←—–"


def used_chars() -> set[str]:
    chars: set[str] = set(string.printable[:95]) | set(EXTRA)
    for path in sorted(SCRIPTS.glob("*.py")):
        if path.name in ("wenkai_glyphs.py", "build_glyphs.py"):
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                chars.update(node.value)
    return {c for c in chars if c >= " " and c != "\x7f"}


def advance_width(font: ge.Font, gid: int) -> float:
    hhea = font.tab["hhea"][0]
    nhm = ge.u16(font.b, hhea + 34)
    hmtx = font.tab["hmtx"][0]
    glyph = min(gid, nhm - 1)
    return ge.u16(font.b, hmtx + glyph * 4)


def main() -> int:
    font = ge.Font(str(FONT))
    scale = 1000.0 / font.upem
    chars = used_chars()
    glyphs: dict[str, tuple[str, float]] = {}
    missing: list[str] = []
    for ch in sorted(chars):
        gid = font.map.get(ord(ch))
        if gid is None:
            missing.append(ch)
            continue
        contours = font.glyph_contours(gid)
        d = ge.contours_to_path(contours, scale=scale, ox=0.0, oy=0.0, upem=font.upem) if contours else ""
        glyphs[ch] = (d, round(advance_width(font, gid) * scale, 2))

    lines = [
        "# -*- coding: utf-8 -*-",
        '"""霞鹜文楷（LXGW WenKai Regular）字形子集，由 scripts/build_glyphs.py 生成。',
        "",
        "每个字符映射到 (SVG path, 前进宽度)，坐标单位按 1000 UPM 归一。",
        "字体版权归原作者，SIL Open Font License 1.1；这里只存用到的轮廓路径。",
        '"""',
        "GLYPHS = {",
    ]
    for ch, (d, adv) in glyphs.items():
        d_repr = repr(d)
        lines.append(f"    {ch!r}: ({d_repr}, {adv}),")
    lines.append("}")
    lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"glyphs={len(glyphs)} missing={len(missing)} file={OUT.name} bytes={OUT.stat().st_size:,}")
    if missing:
        print("missing: " + "".join(missing))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
