#!/usr/bin/env python3
"""Generate project showcase SVGs and keep README project links in sync.

Data source of truth: config/projects.json.
Only verified https://github.com/ URLs are rendered as clickable links. Named
references without a public repository are listed transparently without fake URLs.
"""
from __future__ import annotations

import json
import re
import textwrap
from pathlib import Path

from theme import MONO, SANS, THEMES, esc, pill, rect, status_colors, svg_start, text, line, chips_row

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "projects.json"
README_PATH = ROOT / "README.md"
OUT_DIR = ROOT / "assets" / "projects"

START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"
PLACEHOLDER_RE = re.compile(r"(PUT_|YOUR_|YOUR-|example\.com|INSERT_|\[paste)", re.I)


def checked_lines(value: str, width: int, max_lines: int = 2) -> list[str]:
    lines = textwrap.wrap(value.strip(), width=width, break_long_words=False, break_on_hyphens=False)
    if len(lines) > max_lines:
        raise ValueError(f"Text too long for {max_lines} lines at width {width}: {value!r}")
    return lines


def validate_url(url: object, field: str) -> None:
    if url is None:
        return
    if not isinstance(url, str) or not url.startswith("https://github.com/") or PLACEHOLDER_RE.search(url):
        raise ValueError(f"Invalid {field} URL: {url!r}. Use a real https://github.com/... URL.")


def build_card(project: dict, t: dict[str, str], mode: str) -> str:
    name = project["name"]
    status = project["status"]
    accent = status_colors(status, t)
    repo = project["repo_url"]
    short_repo = repo.replace("https://github.com/", "") if repo else "repository not publicly linked"

    out = [svg_start(1200, 316, f"{name} project card",
                     f"{name}. Status: {status}. {project['problem']} Stack: {', '.join(project['stack'])}.", t)]

    # Left accent bar and header
    out.append(rect(1, 28, 5, 46, accent, rx=2))
    out.append(text(34, 58, name, 31, t["text"], 750, family=SANS, spacing=-0.3))

    status_w = max(196, len(status) * 8.4 + 38)
    sx = 1164 - status_w
    out.append(rect(sx, 32, status_w, 32, t["elevated"], t["border"], rx=16, sw=1.2))
    out.append(f'<circle cx="{sx + 18:.1f}" cy="48" r="4.5" fill="{accent}"/>')
    out.append(text(sx + 30, 53, status, 13.5, accent, 700))

    # Left column: problem and decision
    out.append(text(36, 103, "WHAT IT SOLVES", 12.5, t["mint"], 700, spacing=1.2))
    for i, ln in enumerate(checked_lines(project["problem"], 62, 2)):
        out.append(text(36, 131 + i * 25, ln, 19, t["text"], 500, family=SANS))

    out.append(text(36, 203, "ENGINEERING DECISION", 12.5, t["cyan"], 700, spacing=1.2))
    for i, ln in enumerate(checked_lines(project["decision"], 68, 2)):
        out.append(text(36, 230 + i * 24, ln, 17, t["secondary"], 400, family=SANS))

    # Right column: architecture flow
    rx0, rw = 716, 448
    out.append(text(rx0, 103, "ARCHITECTURE FLOW", 12.5, t["mint"], 700, spacing=1.2))
    flow = project["flow"][:4]
    if len(flow) != 4:
        raise ValueError(f"{name}: flow must contain exactly 4 short labels")
    nw, ngap = 98.5, 18.0
    for i, label in enumerate(flow):
        if len(label) > 10:
            raise ValueError(f"{name}: flow label {label!r} exceeds 10 characters")
        nx = rx0 + i * (nw + ngap)
        out.append(rect(nx, 114, nw, 44, t["surface"], t["border"], rx=10, sw=1.2))
        out.append(text(nx + nw / 2, 141, label, 13.5, t["text"], 700, anchor="middle"))
        if i < 3:
            ax1 = nx + nw + 2
            ax2 = nx + nw + ngap - 3
            ay = 136
            out.append(line(ax1, ay, ax2, ay, t["mint"], 1.4, opacity=0.85))
            out.append(f'<path d="M {ax2 - 3:.1f} {ay - 3.2:.1f} L {ax2 + 2:.1f} {ay:.1f} L {ax2 - 3:.1f} {ay + 3.2:.1f} Z" fill="{t["mint"]}"/>')

    out.append(text(rx0, 190, "STACK", 12.5, t["cyan"], 700, spacing=1.2))
    cx, rows_used = rx0, 1
    for item in project["stack"]:
        est = max(58.0, len(item) * (13.5 * 0.62) + 26)
        if cx + est > 1164 and cx > rx0:
            rows_used += 1
            cx = rx0
        cx += est + 8
    if rows_used > 2:
        raise ValueError(f"{name}: stack chips exceed two rows")
    out.append(chips_row(rx0, 201, project["stack"], t, max_x=1164, font_size=13.5, height=28, gap=8))

    # Footer
    out.append(line(36, 280, 1164, 280, t["border"], 1.2))
    out.append(text(36, 305, f"repo: {short_repo}", 14, t["muted"], 500))
    out.append(text(1112, 305, "Inspect code", 14, accent, 700, anchor="end", family=SANS))
    out.append(f'<path d="M 1124 305 L 1134 295 M 1127 295 L 1134 295 L 1134 302" fill="none" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    out.append("</svg>\n")
    return "\n".join(out)


def render_markdown(cfg: dict) -> str:
    raw_base = cfg["raw_base"].rstrip("/")
    blocks: list[str] = []
    for p in cfg["featured"]:
        repo = p["repo_url"]
        validate_url(repo, "repo_url")
        if not repo:
            raise ValueError(f"Featured project {p['name']} requires a verified repo_url. Move unlinked references to 'references'.")
        slug, name = p["slug"], p["name"]
        blocks.append(f'''<div align="center">
  <a href="{repo}">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="{raw_base}/assets/projects/{slug}-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="{raw_base}/assets/projects/{slug}-light.svg">
      <img src="./assets/projects/{slug}-light.svg" width="100%" alt="{name}: problem, architecture flow, stack, and engineering decision">
    </picture>
  </a>
  <p>
    <a href="{repo}"><strong>Repository: {esc(repo.removeprefix("https://github.com/"))}</strong></a>{f' &nbsp;·&nbsp; <a href="{p["demo_url"]}"><strong>Live demo</strong></a>' if p.get("demo_url") else ''}
  </p>
</div>
{f'> <sub>Note: {p["demo_note"]}</sub>' if p.get("demo_note") else ''}''')
    refs = [r for r in cfg.get("references", []) if r.get("name")]
    ref_section = ""
    if refs:
        rows = []
        for r in refs:
            url = r.get("repo_url")
            validate_url(url, f"references[{r['name']}].repo_url")
            link_cell = f"[View repository]({url})" if url else "`Not publicly linked`"
            rows.append(f"| **{r['name']}** | {r['track']} | {r['status']} | {link_cell} |")
        ref_section = """
<details>
<summary><strong>Referenced tracks whose public repository links are not yet listed</strong> (5)</summary>

<br>

| Project | Track / scope status | Verification | Code |
|:---|:---|:---|:---|
""" + "\n".join(rows) + "\n\n</details>"
    return START + "\n\n" + "\n\n".join(blocks) + "\n" + ref_section + "\n\n" + END


def main() -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    slugs = set()
    for project in cfg["featured"]:
        slug = project["slug"]
        if not re.fullmatch(r"[a-z0-9-]+", slug) or slug in slugs:
            raise ValueError(f"Invalid or duplicate slug: {slug}")
        slugs.add(slug)
        for mode, theme in THEMES.items():
            (OUT_DIR / f"{slug}-{mode}.svg").write_text(build_card(project, theme, mode), encoding="utf-8")

    if README_PATH.exists():
        readme = README_PATH.read_text(encoding="utf-8")
        if START in readme and END in readme:
            pre, rest = readme.split(START, 1)
            _, post = rest.split(END, 1)
            README_PATH.write_text(pre + render_markdown(cfg) + post, encoding="utf-8")
            print("Updated README.md project showcase block.")
    print(f"Generated {len(cfg['featured'])} project cards (dark + light).")


if __name__ == "__main__":
    main()
