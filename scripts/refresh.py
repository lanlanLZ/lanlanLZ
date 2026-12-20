#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""根据 GitHub 公开数据生成个人主页的两张手账面板。

用法：
    GH_TOKEN=... python scripts/refresh.py

输出：
    assets/dashboard.svg         桌面版（1200×960）
    assets/dashboard-mobile.svg  手机版（680×1760）

只依赖 Python 标准库。贡献数据来自 GitHub GraphQL，仓库星标来自 REST API，
汉化工程库的数字来自 Steam-Game-Localization-Projects 的 index.json。
"""
from __future__ import annotations

import json
import os
import ssl
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import svg_kit as k

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
LOGIN = os.environ.get("PROFILE_LOGIN", "lanlanLZ")
PROJECT_INDEX_URL = (
    "https://raw.githubusercontent.com/lanlanLZ/"
    "Steam-Game-Localization-Projects/main/index.json"
)

# 放在主页上的三个公开项目：标题和介绍是人工写的，星标数每次刷新时取真实值。
# 如果以后新增了仓库，记得在 REPOS 里补一条；总数和星标会自动算进去。
REPOS = [
    {
        "name": "steam-patch-badge",
        "title": "Steam 汉化补丁角标",
        "tag": "油猴脚本",
        "color": "blue",
        "lines": ["在 Steam 商店页右下角，", "告诉你这款游戏有没有汉化补丁。"],
        "foot": "Greasy Fork · ScriptCat 可安装",
    },
    {
        "name": "Steam-Game-Localization-Projects",
        "title": "Steam 游戏汉化工程库",
        "tag": "工程档案",
        "color": "green",
        "lines": ["{total} 个汉化工程的译表、脚本", "和踩坑记录，都放在这里。"],
        "foot": "{B} 个 B 档 · {C} 个 C 档 · {releases} 个成品包",
    },
    {
        "name": "game-localization-reverse-skill",
        "title": "游戏汉化逆向技能",
        "tag": "Agent 技能",
        "color": "amber",
        "lines": ["给汉化主技能打配合的程序层技能，", "管 EXE、DLL、字库和运行时文本。"],
        "foot": "11 类程序层卡点 · MIT",
    },
]

COLOR_SETS = {
    "blue": (k.BLUE, k.BLUE_T, k.BLUE_BG),
    "amber": (k.AMBER, k.AMBER_T, k.AMBER_BG),
    "green": (k.GREEN, k.GREEN_T, k.GREEN_BG),
    "lav": (k.LAV, k.LAV_T, k.LAV_BG),
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      totalRepositoryContributions
    }
  }
}
"""


def _urlopen(req: urllib.request.Request, timeout: int = 30) -> bytes:
    """默认校验证书；只有本机证书链异常时才退回不校验（仅本机调试会用到）。"""
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except urllib.error.URLError as exc:
        reason = getattr(exc, "reason", None)
        if isinstance(reason, ssl.SSLCertVerificationError) or "CERTIFICATE_VERIFY_FAILED" in str(exc):
            ctx = ssl._create_unverified_context()
            print("note: 本地证书链校验失败，仅本次读取改用宽松 SSL", file=sys.stderr)
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                return resp.read()
        raise


def _get_json(url: str, token: str | None = None, data: dict | None = None) -> object:
    headers = {"User-Agent": "lanlanLZ-profile-readme", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = None
    if data is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers)
    return json.loads(_urlopen(req).decode("utf-8"))


def fetch_profile(token: str) -> dict:
    if not token:
        raise SystemExit("缺少 GH_TOKEN / GITHUB_TOKEN：请通过环境变量提供 GitHub Token。")
    raw = _get_json(
        "https://api.github.com/graphql",
        token=token,
        data={"query": GRAPHQL_QUERY, "variables": {"login": LOGIN}},
    )
    if not isinstance(raw, dict) or raw.get("errors") or not (raw.get("data") or {}).get("user"):
        raise SystemExit("GraphQL 查询失败：" + str((raw or {}).get("errors") if isinstance(raw, dict) else raw)[:500])
    user = raw["data"]["user"]
    repos_raw = _get_json(f"https://api.github.com/users/{LOGIN}/repos?type=owner&per_page=100", token=token)
    repos = [r for r in repos_raw if not r.get("fork") and not r.get("private")]
    return {"user": user, "repos": repos}


def fetch_project_facts() -> dict:
    fallback = {"total": 12, "A": 0, "B": 9, "C": 3, "releases": 10}
    try:
        req = urllib.request.Request(PROJECT_INDEX_URL, headers={"User-Agent": "lanlanLZ-profile-readme"})
        payload = json.loads(_urlopen(req, timeout=20).decode("utf-8"))
        projects = payload.get("projects") or []
        counts = {"A": 0, "B": 0, "C": 0}
        for p in projects:
            tier = p.get("tier")
            if tier in counts:
                counts[tier] += 1
        releases = sum(1 for p in projects if p.get("release_tag"))
        if projects:
            return {"total": len(projects), **counts, "releases": releases}
    except Exception as exc:  # 工程库暂时读不到时用上次已知值，并在日志里说明
        print(f"note: 读取工程库 index.json 失败，沿用已知数字（{exc}）", file=sys.stderr)
    return fallback


def heat_level(count: int) -> int:
    if count <= 0:
        return 0
    if count <= 2:
        return 1
    if count <= 7:
        return 2
    if count <= 20:
        return 3
    return 4


def fmt_date(iso: str, sep: str = ".") -> str:
    return iso.replace("-", sep)


def build_view_model(data: dict, facts: dict) -> dict:
    user = data["user"]
    repos = data["repos"]
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal.get("weeks") or []
    days = [d for w in weeks for d in (w.get("contributionDays") or [])]
    active_days = sum(1 for d in days if int(d.get("contributionCount") or 0) > 0)
    total = int(cal.get("totalContributions") or 0)
    non_profile = [r for r in repos if r.get("name") != LOGIN]
    by_name = {r.get("name"): r for r in repos}
    cards = []
    for cfg in REPOS:
        live = by_name.get(cfg["name"]) or {}
        cards.append({
            **cfg,
            "stars": int(live.get("stargazers_count") or 0),
            "lines": [line.format(**facts) for line in cfg["lines"]],
            "foot": cfg["foot"].format(**facts),
        })
    parts = [
        ("代码提交", int(cc.get("totalCommitContributions") or 0), "blue"),
        ("发起 Issue", int(cc.get("totalIssueContributions") or 0), "amber"),
        ("创建仓库", int(cc.get("totalRepositoryContributions") or 0), "green"),
    ]
    known = sum(v for _, v, _ in parts)
    other = max(0, total - known)
    if other:
        parts.append(("其他贡献", other, "lav"))
    # 把日历里可能出现的空周补齐成 7 行
    norm_weeks = []
    for w in weeks:
        row = list(w.get("contributionDays") or [])
        row += [{"date": "", "contributionCount": 0}] * (7 - len(row))
        norm_weeks.append(row[:7])
    start = days[0]["date"] if days else ""
    end = days[-1]["date"] if days else ""
    return {
        "login": LOGIN,
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "projects": len(non_profile),
        "stars": sum(int(r.get("stargazers_count") or 0) for r in non_profile),
        "contrib_total": total,
        "active_days": active_days,
        "weeks": norm_weeks,
        "start": fmt_date(start),
        "end": fmt_date(end),
        "parts": parts,
        "cards": cards,
        "facts": facts,
    }


def _right_pill(x_right: float, y: float, label: str, **kw) -> str:
    _, w = k.pill(0, y, label, **kw)
    return k.pill(x_right - w, y, label, **kw)[0]


def _month_labels(weeks: list[list[dict]], grid_x: float, step_x: float, baseline_y: float,
                  size: float) -> list[str]:
    """在周列上方标月份；跳过紧挨着的第一个残月。"""
    changes: list[tuple[int, int]] = []
    prev = None
    for ci, week in enumerate(weeks):
        first = week[0] if week else None
        date = (first or {}).get("date") or ""
        if len(date) < 7:
            continue
        month = int(date[5:7])
        if month != prev:
            changes.append((ci, month))
            prev = month
    if len(changes) >= 2 and changes[0][0] == 0 and changes[1][0] < 4:
        changes = changes[1:]
    out = []
    for ci, month in changes:
        out.append(k.text(grid_x + ci * step_x, baseline_y, f"{month}月", size, k.SUB))
    return out


def _heatmap(weeks: list[list[dict]], grid_x: float, grid_y: float, cell: float,
             step_x: float, step_y: float, rx: float) -> list[str]:
    out = []
    for ci, week in enumerate(weeks):
        for di, day in enumerate(week):
            count = int((day or {}).get("contributionCount") or 0)
            level = heat_level(count)
            x = grid_x + ci * step_x
            y = grid_y + di * step_y
            edge = "#B8AB90" if level == 0 else "#4D7B5C"
            out.append(
                f'<rect x="{k.num(x)}" y="{k.num(y)}" width="{k.num(cell)}" height="{k.num(cell)}" '
                f'rx="{k.num(rx)}" fill="{k.HEAT[level]}" stroke="{edge}" stroke-width="0.6" '
                f'opacity="{0.85 if level == 0 else 0.96}"/>'
            )
    return out


def _legend(x_right: float, y_mid: float, size: float, cell: float) -> list[str]:
    gap = 3.0 if size > 13 else 2.4
    total_w = 15 + 5 * cell + 4 * gap + 8 + 15
    x = x_right - total_w
    out = [k.text(x, y_mid + size * 0.36, "少", size, k.SUB)]
    sx = x + 18
    for i, color in enumerate(k.HEAT):
        out.append(f'<rect x="{k.num(sx + i * (cell + gap))}" y="{k.num(y_mid - cell / 2)}" '
                   f'width="{k.num(cell)}" height="{k.num(cell)}" rx="{k.num(cell * 0.26)}" '
                   f'fill="{color}" stroke="#B8AB90" stroke-width="0.6"/>')
    out.append(k.text(sx + 5 * cell + 4 * gap + 8, y_mid + size * 0.36, "多", size, k.SUB))
    return out


def render_desktop(v: dict) -> str:
    k.reset()
    W, H = 1200, 960
    out: list[str] = []
    title = f"{v['login']} 的 GitHub 手账"
    desc = (f"{v['login']} 的 GitHub 公开数据手账：{v['projects']} 个公开项目，{v['stars']} 颗 Star，"
            f"今年 {v['contrib_total']} 次贡献，{v['active_days']} 天有记录。")
    out.append(k.open_svg(W, H, title, desc))
    out.append(k.paper_base(W, H, seed=7, rx=24))
    out.append(k.wash(1040, 74, 220, 96, k.BLUE, 0.13, seed=21))
    out.append(k.wash(110, 36, 250, 92, k.AMBER, 0.11, seed=22))

    # 页眉
    out.append(k.pill(48, 36, "GITHUB 手账 · 公开数据", 14.5, k.CARD, k.INK, 1.6, 13, 29, k.SUB, dot=k.GREEN_T)[0])
    out.append(k.text(46, 118, title, 44, k.INK, "bold"))
    out.append(k.text(48, 148, "公开仓库、贡献足迹，还有正在维护的几个小项目。", 18, k.SUB))
    out.append(_right_pill(1152, 44, f"更新于 {v['updated']}", size=14.5, fill=k.CARD, stroke=k.INK,
                           sw=1.6, pad_x=14, h=30, color=k.SUB, dot=k.AMBER_T))
    out.append(k.rough_line(48, 170, 1152, 170, amp=0.8, color=k.RULE, width=1.6, opacity=0.95,
                            seed=5, dash="2 6"))

    # 四格关键数字
    kpis = [
        ("公开项目", v["projects"], "个", "不含这个主页仓库", k.BLUE_T, k.BLUE),
        ("收获 Star", v["stars"], "颗", "来自公开的汉化项目", k.AMBER_T, k.AMBER),
        ("今年贡献", v["contrib_total"], "次", "代码、Issue 与建仓", k.GREEN_T, k.GREEN),
        ("活跃天数", v["active_days"], "天", "有留下记录的日子", k.INK, k.LAV),
    ]
    for i, (label, value, unit, note, num_color, dot_color) in enumerate(kpis):
        x, y, w, h = 48 + i * 280, 184, 264, 122
        out.append(k.card(x, y, w, h, fill=k.CARD, r=12, seed=31 + i))
        out.append(f'<circle cx="{x + 23}" cy="{y + 29}" r="3.4" fill="{dot_color}" stroke="{k.INK}" stroke-width="1.2"/>')
        out.append(k.text(x + 34, y + 34, label, 15.5, k.SUB))
        out.append(k.text(x + 20, y + 88, str(value), 44, num_color, "bold"))
        out.append(k.text(x + 20 + k.text_w(str(value), 44) + 9, y + 88, unit, 14.5, k.SUB))
        out.append(k.sparkle(x + w - 28, y + 30, 7.5, dot_color, 2.0))
        out.append(k.text(x + 21, y + 110, note, 13, k.SUB))

    # 左：贡献日历
    py, ph = 328, 250
    out.append(k.card(48, py, 720, ph, fill=k.CARD, r=12, seed=41))
    out.append(k.text(70, py + 36, "贡献足迹", 22, k.INK, "bold"))
    out.append(k.text(70, py + 58, f"过去一年 · {v['start']} 至 {v['end']}", 13.5, k.SUB))
    ncols = max(1, len(v["weeks"]))
    gx, gy = 70.0, py + 96.0
    cell = 9.0
    step_x = min(12.2, (676.0 - cell) / max(1, ncols - 1))
    step_y = 12.2
    out.extend(_month_labels(v["weeks"], gx, step_x, py + 86, 11.5))
    out.extend(_heatmap(v["weeks"], gx, gy, cell, step_x, step_y, 2.3))
    out.append(k.text(70, py + 224, f"{v['active_days']} 天有贡献 · 共 {v['contrib_total']} 次", 14.5, k.SUB))
    out.extend(_legend(740, py + 218, 12.5, cell))

    # 右：贡献构成
    bx, by, bw, bh = 784, 328, 368, 250
    out.append(k.card(bx, by, bw, bh, fill=k.CARD, r=12, seed=42))
    out.append(k.text(bx + 22, by + 36, "贡献构成", 22, k.INK, "bold"))
    out.append(k.text(bx + 22, by + 58, "按贡献类型拆分", 13.5, k.SUB))
    bar_x, bar_w = bx + 22, bw - 44
    max_val = max([val for _, val, _ in v["parts"]] + [1])
    for i, (label, val, col) in enumerate(v["parts"]):
        base, dark, _ = COLOR_SETS[col]
        row_top = by + 84 + i * 36
        out.append(f'<circle cx="{bar_x + 5}" cy="{row_top + 9}" r="3" fill="{base}" stroke="{k.INK}" stroke-width="1.1"/>')
        out.append(k.text(bar_x + 16, row_top + 14, label, 15.5, k.INK))
        out.append(k.text(bar_x + bar_w, row_top + 14, str(val), 17, k.INK, "bold", anchor="end"))
        out.append(k.card(bar_x, row_top + 22, bar_w, 9, fill=k.TRACK, r=4.5, seed=300 + i, sw=1.0,
                          stroke=k.RULE, amp=0.35))
        fw = max(6.0, bar_w * val / max_val)
        out.append(k.card(bar_x, row_top + 22, fw, 9, fill=base, r=4.5, seed=320 + i, sw=1.2,
                          stroke=dark, amp=0.35))

    # 仓库卡片
    out.append(k.text(46, 620, "公开仓库", 26, k.INK, "bold"))
    out.append(k.text(1152, 618, f"放在 GitHub 上的 {v['projects']} 个小项目", 13.5, k.SUB, anchor="end"))
    for i, repo in enumerate(v["cards"]):
        x, y, w, h = 48 + i * 373, 638, 358, 236
        base, dark, light = COLOR_SETS[repo["color"]]
        out.append(k.card(x, y, w, h, fill=k.CARD, r=12, seed=51 + i))
        out.append(k.pill(x + 18, y + 18, repo["tag"], 14, light, k.INK, 1.5, 12, 28, k.INK, dot=base)[0])
        count = str(repo["stars"])
        cw = k.text_w(count, 19)
        out.append(k.text(x + w - 20, y + 40, count, 19, k.INK, "bold", anchor="end"))
        star_cx = x + w - 20 - cw - 16
        out.append(k.star(star_cx, y + 32, 8.8, k.AMBER, k.INK, 1.5))
        out.append(k.text(x + 20, y + 82, repo["title"], 25, k.INK, "bold"))
        out.append(k.text(x + 20, y + 104, repo["name"], 13, k.SUB))
        out.append(k.text(x + 20, y + 140, repo["lines"][0], 15.5, k.INK))
        out.append(k.text(x + 20, y + 166, repo["lines"][1], 15.5, k.INK))
        out.append(k.rough_line(x + 20, y + 188, x + w - 20, y + 188, amp=0.6, color=k.RULE,
                                width=1.5, opacity=0.95, seed=61 + i, dash="2 5"))
        out.append(k.text(x + 20, y + 214, repo["foot"], 13.5, k.SUB))
        out.append(k.sparkle(x + w - 30, y + 78, 8.5, base, 2.0))

    # 页脚
    out.append(k.rough_line(48, 902, 1152, 902, amp=0.7, color=k.RULE, width=1.6, opacity=0.95,
                            seed=8, dash="2 6"))
    out.append(k.text(48, 932, f"{v['login']} · GitHub 个人主页", 13.5, k.SUB))
    out.append(k.text(1152, 932, f"数据来自 GitHub 与工程库 index.json · 更新于 {v['updated']} UTC", 13, k.SUB, anchor="end"))
    out.append(k.glyph_defs())
    out.append("</svg>")
    return "".join(out)


def render_mobile(v: dict) -> str:
    k.reset()
    W, H = 680, 1760
    out: list[str] = []
    title = f"{v['login']} 的 GitHub 手账 · 手机版"
    desc = (f"{v['login']} 的 GitHub 公开数据手账：{v['projects']} 个公开项目，{v['stars']} 颗 Star，"
            f"今年 {v['contrib_total']} 次贡献，{v['active_days']} 天有记录。")
    out.append(k.open_svg(W, H, title, desc))
    out.append(k.paper_base(W, H, seed=9, rx=22))
    out.append(k.wash(590, 60, 160, 80, k.BLUE, 0.13, seed=21))

    # 页眉
    out.append(k.pill(36, 28, "GITHUB 手账 · 公开数据", 14, k.CARD, k.INK, 1.6, 12, 28, k.SUB, dot=k.GREEN_T)[0])
    out.append(k.text(34, 96, title.replace(" · 手机版", ""), 42, k.INK, "bold"))
    out.append(k.text(36, 130, "公开仓库、贡献足迹，还有正在维护的小项目。", 19, k.SUB))
    out.append(k.text(36, 156, f"更新于 {v['updated']} UTC · 数据来自 GitHub", 14.5, k.SUB))
    out.append(k.rough_line(36, 172, 644, 172, amp=0.7, color=k.RULE, width=1.5, opacity=0.95,
                            seed=5, dash="2 6"))

    # 2×2 关键数字
    kpis = [
        ("公开项目", v["projects"], "个", "不含这个主页仓库", k.BLUE_T, k.BLUE),
        ("收获 Star", v["stars"], "颗", "来自公开的汉化项目", k.AMBER_T, k.AMBER),
        ("今年贡献", v["contrib_total"], "次", "代码、Issue 与建仓", k.GREEN_T, k.GREEN),
        ("活跃天数", v["active_days"], "天", "有留下记录的日子", k.INK, k.LAV),
    ]
    for i, (label, value, unit, note, num_color, dot_color) in enumerate(kpis):
        x = 36 + (i % 2) * 310
        y = 184 + (i // 2) * 128
        w, h = 298, 116
        out.append(k.card(x, y, w, h, fill=k.CARD, r=11, seed=31 + i))
        out.append(f'<circle cx="{x + 24}" cy="{y + 29}" r="4" fill="{dot_color}" stroke="{k.INK}" stroke-width="1.3"/>')
        out.append(k.text(x + 37, y + 35, label, 20, k.SUB))
        out.append(k.text(x + 20, y + 82, str(value), 48, num_color, "bold"))
        out.append(k.text(x + 20 + k.text_w(str(value), 48) + 9, y + 82, unit, 16, k.SUB))
        out.append(k.sparkle(x + w - 30, y + 30, 8.5, dot_color, 2.2))
        out.append(k.text(x + 21, y + 104, note, 15.5, k.SUB))

    # 贡献日历
    py, ph = 446, 252
    out.append(k.card(36, py, 608, ph, fill=k.CARD, r=12, seed=41))
    out.append(k.text(60, py + 36, "贡献足迹", 25, k.INK, "bold"))
    out.append(k.text(60, py + 60, f"过去一年 · {v['start']} 至 {v['end']}", 16, k.SUB))
    ncols = max(1, len(v["weeks"]))
    gx, gy = 60.0, py + 98.0
    cell = 8.2
    step_x = min(10.5, (560.0 - cell) / max(1, ncols - 1))
    step_y = 10.5
    out.extend(_month_labels(v["weeks"], gx, step_x, py + 88, 13.5))
    out.extend(_heatmap(v["weeks"], gx, gy, cell, step_x, step_y, 2.1))
    out.append(k.text(60, py + 224, f"{v['active_days']} 天有贡献 · 共 {v['contrib_total']} 次", 15.5, k.SUB))
    out.extend(_legend(624, py + 218, 14, cell))

    # 贡献构成
    bx, by, bw, bh = 36, 712, 608, 250
    out.append(k.card(bx, by, bw, bh, fill=k.CARD, r=12, seed=42))
    out.append(k.text(bx + 24, by + 36, "贡献构成", 25, k.INK, "bold"))
    out.append(k.text(bx + 24, by + 60, "按贡献类型拆分", 16, k.SUB))
    bar_x, bar_w = bx + 24, bw - 48
    max_val = max([val for _, val, _ in v["parts"]] + [1])
    for i, (label, val, col) in enumerate(v["parts"]):
        base, dark, _ = COLOR_SETS[col]
        row_top = by + 84 + i * 36
        out.append(f'<circle cx="{bar_x + 6}" cy="{row_top + 10}" r="4" fill="{base}" stroke="{k.INK}" stroke-width="1.2"/>')
        out.append(k.text(bar_x + 19, row_top + 16, label, 17, k.INK))
        out.append(k.text(bar_x + bar_w, row_top + 16, str(val), 19, k.INK, "bold", anchor="end"))
        out.append(k.card(bar_x, row_top + 24, bar_w, 10, fill=k.TRACK, r=5, seed=300 + i, sw=1.0,
                          stroke=k.RULE, amp=0.35))
        fw = max(7.0, bar_w * val / max_val)
        out.append(k.card(bar_x, row_top + 24, fw, 10, fill=base, r=5, seed=320 + i, sw=1.2,
                          stroke=dark, amp=0.35))

    # 仓库卡片（纵向）
    out.append(k.text(34, 1006, "公开仓库", 26, k.INK, "bold"))
    out.append(k.text(644, 1004, f"放在 GitHub 上的 {v['projects']} 个小项目", 15, k.SUB, anchor="end"))
    for i, repo in enumerate(v["cards"]):
        x, y, w, h = 36, 1024 + i * 218, 608, 204
        base, dark, light = COLOR_SETS[repo["color"]]
        out.append(k.card(x, y, w, h, fill=k.CARD, r=12, seed=51 + i))
        out.append(k.pill(x + 20, y + 16, repo["tag"], 15, light, k.INK, 1.5, 13, 28, k.INK, dot=base)[0])
        count = str(repo["stars"])
        cw = k.text_w(count, 21)
        out.append(k.text(x + w - 22, y + 38, count, 21, k.INK, "bold", anchor="end"))
        star_cx = x + w - 22 - cw - 17
        out.append(k.star(star_cx, y + 30, 9.5, k.AMBER, k.INK, 1.6))
        out.append(k.text(x + 22, y + 76, repo["title"], 28, k.INK, "bold"))
        out.append(k.text(x + 22, y + 100, repo["name"], 15, k.SUB))
        out.append(k.text(x + 22, y + 134, repo["lines"][0], 21, k.INK))
        out.append(k.text(x + 22, y + 160, repo["lines"][1], 21, k.INK))
        out.append(k.text(x + 22, y + 188, repo["foot"], 16, k.SUB))
        out.append(k.sparkle(x + w - 34, y + 74, 9.5, base, 2.2))

    # 页脚
    out.append(k.rough_line(36, 1690, 644, 1690, amp=0.7, color=k.RULE, width=1.5, opacity=0.95,
                            seed=8, dash="2 6"))
    out.append(k.text(36, 1718, f"{v['login']} · GitHub 个人主页", 15, k.SUB))
    out.append(k.text(644, 1718, f"更新于 {v['updated']} UTC", 14.5, k.SUB, anchor="end"))
    out.append(k.glyph_defs())
    out.append("</svg>")
    return "".join(out)


def main() -> int:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    data = fetch_profile(token)
    facts = fetch_project_facts()
    view = build_view_model(data, facts)
    ASSETS.mkdir(parents=True, exist_ok=True)
    desktop = render_desktop(view)
    mobile = render_mobile(view)
    for name, svg in (("dashboard.svg", desktop), ("dashboard-mobile.svg", mobile)):
        (ASSETS / name).write_text(svg, encoding="utf-8", newline="\n")
        print(f"wrote assets/{name}: {len(svg):,} chars")
    if k.MISSING:
        print("警告：以下字符不在字形子集里，已退回系统字体：" + "".join(sorted(k.MISSING)), file=sys.stderr)
        return 2
    print(f"updated={view['updated']} projects={view['projects']} stars={view['stars']} "
          f"contrib={view['contrib_total']} active_days={view['active_days']} parts={view['parts']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
