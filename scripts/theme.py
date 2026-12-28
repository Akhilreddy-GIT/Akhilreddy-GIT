"""Shared visual design system for all GitHub profile SVG assets.

Palette: deep charcoal + emerald/mint + restrained cyan highlights.
Typography: system UI sans for prose, system monospace for engineering labels.
Motion: SMIL only (works inside GitHub <img> tags; no JavaScript or foreignObject).
"""
from __future__ import annotations

import html
import textwrap
from typing import Iterable

MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',monospace"
SANS = "'Inter','Segoe UI',system-ui,-apple-system,BlinkMacSystemFont,sans-serif"

THEMES = {
    "dark": {
        "canvas": "#0B0F14",
        "surface": "#101720",
        "elevated": "#16212D",
        "border": "#243242",
        "grid": "#182330",
        "text": "#EDF3F5",
        "secondary": "#B2C1CE",
        "muted": "#8A9BAA",
        "mint": "#58E6C4",
        "emerald": "#34D399",
        "cyan": "#38BDF8",
        "amber": "#F5C451",
        "mint_soft": "#153A35",
        "cyan_soft": "#122F40",
        "glow_opacity": "0.18",
        "cell_empty": "#16202B",
    },
    "light": {
        "canvas": "#FFFFFF",
        "surface": "#F6F8FA",
        "elevated": "#EBF0F5",
        "border": "#D5DEE8",
        "grid": "#E8EEF4",
        "text": "#0E1722",
        "secondary": "#344454",
        "muted": "#556676",
        "mint": "#087A5B",
        "emerald": "#0B8A63",
        "cyan": "#0369A1",
        "amber": "#8A5A00",
        "mint_soft": "#DDF7EE",
        "cyan_soft": "#E0F2FE",
        "glow_opacity": "0.14",
        "cell_empty": "#E6ECF2",
    },
}

CONTRIBUTION_LEVELS = {
    "dark": ["#16202B", "#123B32", "#1B6B54", "#2BB388", "#58E6C4"],
    "light": ["#E6ECF2", "#B9E8D6", "#6FD1AF", "#28B386", "#087A5B"],
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def wrap_lines(value: str, width: int, max_lines: int = 2) -> list[str]:
    """Wrap text by character budget without dropping content silently on overflow."""
    lines = textwrap.wrap(value.strip(), width=width, break_long_words=False, break_on_hyphens=False)
    if len(lines) > max_lines:
        head = lines[: max_lines - 1]
        tail = " ".join(lines[max_lines - 1 :])
        while len(tail) > width and " " in tail:
            tail = tail[: tail.rfind(" ")]
        lines = head + [tail.rstrip(" .,;:") + "…"]
    return lines


def defs(name: str, t: dict[str, str]) -> str:
    return f'''<defs>
  <pattern id="{name}-grid" width="32" height="32" patternUnits="userSpaceOnUse">
    <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{t['grid']}" stroke-width="1"/>
  </pattern>
  <linearGradient id="{name}-glow" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['mint']}" stop-opacity="{t['glow_opacity']}"/>
    <stop offset="55%" stop-color="{t['cyan']}" stop-opacity="0.05"/>
    <stop offset="100%" stop-color="{t['canvas']}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="{name}-accent" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{t['mint']}"/>
    <stop offset="100%" stop-color="{t['cyan']}"/>
  </linearGradient>
</defs>'''


def svg_start(width: int, height: int, title: str, desc: str, t: dict[str, str], grid: bool = False) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">{esc(title)}</title>
<desc id="desc">{esc(desc)}</desc>
{defs("s", t)}
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="22" fill="{t['canvas']}" stroke="{t['border']}" stroke-width="2"/>
{f'<rect x="2" y="2" width="{width - 4}" height="{height - 4}" rx="21" fill="url(#s-grid)"/>' if grid else ''}
'''


def rect(x: float, y: float, w: float, h: float, fill: str, stroke: str | None = None,
         rx: float = 14, opacity: float | None = None, dash: str | None = None, sw: float = 1.5) -> str:
    attrs = f'x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"'
    if stroke:
        attrs += f' stroke="{stroke}" stroke-width="{sw}"'
    if opacity is not None:
        attrs += f' opacity="{opacity}"'
    if dash:
        attrs += f' stroke-dasharray="{dash}"'
    return f"<rect {attrs}/>"


def text(x: float, y: float, value: object, size: float = 20, fill: str = "#FFFFFF",
         weight: int | str = 400, family: str = MONO, anchor: str = "start",
         spacing: float | None = None, opacity: float | None = None) -> str:
    attrs = (f'x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-family="{family}" '
             f'font-size="{size}" font-weight="{weight}"')
    if anchor != "start":
        attrs += f' text-anchor="{anchor}"'
    if spacing is not None:
        attrs += f' letter-spacing="{spacing}"'
    if opacity is not None:
        attrs += f' opacity="{opacity}"'
    return f"<text {attrs}>{esc(value)}</text>"


def line(x1: float, y1: float, x2: float, y2: float, stroke: str, width: float = 1.5,
         dash: str | None = None, opacity: float = 1.0) -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-width="{width}" opacity="{opacity}"{d} stroke-linecap="round"/>')


def pill(x: float, y: float, label: str, t: dict[str, str], accent: str | None = None,
         font_size: float = 15, height: float = 30) -> tuple[str, float]:
    """Render a left-aligned chip and return (svg, width)."""
    width = max(58.0, len(str(label)) * (font_size * 0.62) + 26)
    accent = accent or t["mint"]
    parts = [rect(x, y, width, height, t["elevated"], t["border"], rx=8, sw=1.2)]
    parts.append(text(x + 13, y + height / 2 + font_size * 0.35, label, font_size, accent, 600))
    return "".join(parts), width


def chips_row(x: float, y: float, labels: Iterable[str], t: dict[str, str], max_x: float,
              font_size: float = 15, height: float = 30, gap: float = 10) -> str:
    out, cx, cy = [], x, y
    for label in labels:
        estimated = max(58.0, len(str(label)) * (font_size * 0.62) + 26)
        if cx + estimated > max_x and cx > x:
            cx = x
            cy += height + 10
        chunk, w = pill(cx, cy, label, t, font_size=font_size, height=height)
        out.append(chunk)
        cx += w + gap
    return "".join(out)


def status_colors(status: str, t: dict[str, str]) -> str:
    s = status.lower()
    if "early" in s or "learning" in s or "reference" in s:
        return t["cyan"]
    if "roadmap" in s or "planned" in s:
        return t["amber"]
    return t["mint"]


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    vals = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    linear = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in vals]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)
