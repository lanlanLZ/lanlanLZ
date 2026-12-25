#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从霞鹜文楷里抽取本仓库 SVG 用到的字形，生成 scripts/wenkai_glyphs.py。

只在修改了面板文字、需要补字形时运行：
    python scripts/build_glyphs.py --font <LXGWWenKai-Regular.ttf 路径>
    WENKAI_FONT=<ttf 路径> python scripts/build_glyphs.py

字体来源：LXGW WenKai Regular（SIL Open Font License 1.1）。仓库只保存
抽出来的矢量轮廓子集，不随仓库分发字体文件。
"""
from __future__ import annotations

import argparse
import ast
import os
import string
from pathlib import Path

import glyph_extract as ge

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
OUT = SCRIPTS / "wenkai_glyphs.py"

EXTRA = "·—…‘’“”《》【】（）：；，。！？、↑↓→←—–"


def resolve_font(cli_font: str | None = None) -> Path:
    raw = cli_font or os.environ.get("WENKAI_FONT") or ""
    if not raw.strip():
        raise SystemExit("缺少字体路径：请传入 --font <LXGWWenKai-Regular.ttf> 或设置 WENKAI_FONT 环境变量。")
    path = Path(raw).expanduser()
    if not path.is_file():
        raise SystemExit(f"字体文件不存在：{path}")
    return path


class _UsedStrings(ast.NodeVisitor):
    """只收集会用于 SVG 文本的字符串，跳过 docstring、日志和异常文案。"""

    def __init__(self) -> None:
        self.chars: set[str] = set()

    @staticmethod
    def _is_docstring(stmt: ast.stmt) -> bool:
        return (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant)
                and isinstance(stmt.value.value, str))

    def _visit_body(self, body: list[ast.stmt]) -> None:
        for i, stmt in enumerate(body):
            if i == 0 and self._is_docstring(stmt):
                continue
            self.visit(stmt)

    def visit_Module(self, node: ast.Module) -> None:
        self._visit_body(node.body)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_body(node.body)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_body(node.body)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self._visit_body(node.body)

    def visit_Call(self, node: ast.Call) -> None:
        func = node.func
        if isinstance(func, ast.Name) and func.id in {"print", "open", "SystemExit"}:
            return
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name) and func.value.id in {"sys", "os", "logging", "warnings"}:
            return
        self.generic_visit(node)

    def visit_Raise(self, node: ast.Raise) -> None:
        return

    def visit_Constant(self, node: ast.Constant) -> None:
        if isinstance(node.value, str):
            self.chars.update(c for c in node.value if c >= " " and c != "\x7f")


def used_chars() -> set[str]:
    chars: set[str] = set(string.printable[:95]) | set(EXTRA)
    for path in sorted(SCRIPTS.glob("*.py")):
        if path.name in ("wenkai_glyphs.py", "build_glyphs.py"):
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        visitor = _UsedStrings()
        visitor.visit(tree)
        chars.update(visitor.chars)
    return {c for c in chars if c >= " " and c != "\x7f"}


def advance_width(font: ge.Font, gid: int) -> float:
    hhea = font.tab["hhea"][0]
    nhm = ge.u16(font.b, hhea + 34)
    hmtx = font.tab["hmtx"][0]
    glyph = min(gid, nhm - 1)
    return ge.u16(font.b, hmtx + glyph * 4)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="从霞鹜文楷抽取 SVG 用到的字形。")
    parser.add_argument("--font", help="LXGW WenKai Regular TTF 路径；不传时读取 WENKAI_FONT 环境变量")
    args = parser.parse_args(argv)
    font_path = resolve_font(args.font)
    font = ge.Font(str(font_path))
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
