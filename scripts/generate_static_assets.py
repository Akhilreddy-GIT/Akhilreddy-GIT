#!/usr/bin/env python3
"""Generate deterministic custom SVG assets (dark + light variants).

Uses only the Python standard library and SMIL motion that GitHub supports inside
<img> tags. Re-running the script produces byte-identical files.
"""
from __future__ import annotations

import math
from pathlib import Path

from theme import MONO, SANS, THEMES, esc, pill, rect, svg_start, text, line, wrap_lines

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def write_pair(name: str, builder) -> None:
    for mode, theme in THEMES.items():
        svg = builder(theme, mode)
        (ASSETS / f"{name}-{mode}.svg").write_text(svg, encoding="utf-8")


def build_hero(t: dict[str, str], mode: str) -> str:
    out = [svg_start(1200, 360, "Akhil — engineering portfolio banner",
                     "Akhil, B.Tech Computer Science student graduating in 2029. Backend systems, AI-native applications, and algorithms.",
                     t, grid=True)]
    out.append(f'<rect x="1" y="1" width="1198" height="358" rx="22" fill="url(#s-glow)"/>')
    out.append(rect(1, 1, 1198, 358, "none", t["border"], rx=22, sw=2))
    out.append(rect(64, 34, 10, 10, t["mint"], rx=3))
    out.append(text(84, 44, "AKHILREDDY-GIT  /  ENGINEERING PROFILE", 15, t["mint"], 600, spacing=1.4))
    out.append(text(1152, 44, "B.TECH CSE ’29  ·  INDIA", 14, t["muted"], 600, anchor="end", spacing=1.2))
    out.append(text(62, 182, "Akhil", 96, t["text"], 750, family=SANS, spacing=-2.5))
    out.append('<rect x="340" y="108" width="16" height="78" rx="3" fill="' + t["mint"] + '" opacity="1"><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;0.45;0.5;0.95;1" dur="2.4s" repeatCount="indefinite"/></rect>')
    out.append(text(64, 240, "BUILD WITH INTENT. TRACE EVERY LAYER.", 23, t["mint"], 700, spacing=0.6))
    out.append(text(64, 279, "Backend systems  ·  AI-native applications  ·  Algorithms & data", 20, t["secondary"], 400, family=SANS))
    out.append(text(64, 324, "Learning by building  —  interfaces, data models, failure modes, and feedback loops.", 16, t["muted"], 400, family=SANS))

    # Right-side system topology card
    out.append(rect(786, 66, 366, 258, t["surface"], t["border"], rx=18, sw=1.5))
    out.append(text(810, 98, "SYSTEM TOPOLOGY", 13, t["muted"], 600, spacing=1.4))
    out.append(text(1128, 98, "TRACE", 12, t["mint"], 700, anchor="end", spacing=1.2))
    hub_x, hub_y = 969, 205
    nodes = [(818, 124, "API", "REST"), (1032, 124, "AI", "LLM"), (818, 238, "SQL", "DATA"), (1032, 238, "CI", "TEST")]
    # Links from hub to nodes
    for nx, ny, label, sub in nodes:
        cx, cy = nx + 52, ny + 25
        out.append(line(hub_x, hub_y, cx, cy, t["border"], 2))
        path = f"M {hub_x} {hub_y} L {cx:.0f} {cy:.0f}"
        out.append(f'<circle r="3.5" fill="{t["mint"]}"><animateMotion dur="3.6s" begin="-{(nx % 7) * 0.4:.1f}s" repeatCount="indefinite" path="{path}"/></circle>')
        out.append(rect(nx, ny, 104, 50, t["elevated"], t["border"], rx=11))
        out.append(text(nx + 52, ny + 23, label, 18, t["text"], 700, anchor="middle"))
        out.append(text(nx + 52, ny + 40, sub, 11, t["muted"], 600, anchor="middle", spacing=1))
    out.append(f'<circle cx="{hub_x}" cy="{hub_y}" r="31" fill="{t["mint_soft"]}" stroke="{t["mint"]}" stroke-width="2"/>')
    out.append(f'<circle cx="{hub_x}" cy="{hub_y}" r="39" fill="none" stroke="{t["mint"]}" stroke-opacity="0.3" stroke-width="1.5"><animate attributeName="r" values="32;46;32" dur="4s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values="0.4;0;0.4" dur="4s" repeatCount="indefinite"/></circle>')
    out.append(text(hub_x, hub_y + 7, "PY", 20, t["mint"], 800, anchor="middle"))
    out.append("</svg>\n")
    return "\n".join(out)


def build_identity(t: dict[str, str], mode: str) -> str:
    out = [svg_start(1200, 390, "Engineering identity terminal and focus areas",
                     "Terminal whoami summary: Akhil, CSE undergraduate graduating 2029, focusing on backend APIs, databases, applied AI, and algorithms.",
                     t)]
    # Terminal panel
    out.append(rect(28, 28, 684, 334, t["surface"], t["border"], rx=18))
    out.append(rect(28, 28, 684, 44, t["elevated"], t["border"], rx=18, sw=1))
    out.append(rect(28, 54, 684, 18, t["elevated"]))
    for i, col in enumerate(["#E06C75", "#E5C07B", "#98C379"]):
        out.append(f'<circle cx="{52 + i * 20}" cy="50" r="5" fill="{col}" opacity="0.85"/>')
    out.append(text(122, 56, "akhil@github: ~/profile", 14, t["muted"], 500))

    out.append(text(52, 112, "$", 20, t["mint"], 700))
    out.append(text(74, 112, "whoami", 20, t["text"], 700))
    out.append(f'<rect x="142" y="95" width="10" height="21" fill="{t["mint"]}"><animate attributeName="opacity" values="1;0;1" dur="1.2s" repeatCount="indefinite"/></rect>')
    out.append(text(52, 144, "Akhil · CSE undergraduate · GVPCDPGC · 2029", 18, t["secondary"], 500))

    out.append(text(52, 192, "$", 20, t["mint"], 700))
    out.append(text(74, 192, "cat engineering-focus.conf", 19, t["text"], 700))
    rows = [
        ("backend", "FastAPI · REST APIs · Python services"),
        ("data", "SQL · PostgreSQL · SQLAlchemy models"),
        ("ai_ml", "LLM applications · RAG · ML foundations"),
        ("logic", "DSA · C++ · competitive programming"),
        ("systems", "System design · database internals"),
        ("loop", "learn · build · test · debug · refine"),
    ]
    y = 232
    for key, val in rows:
        out.append(text(54, y, key.ljust(8), 18, t["mint"], 600))
        out.append(text(196, y, "=  " + val, 17, t["secondary"], 400))
        y += 29

    # Focus cards right
    out.append(rect(736, 28, 436, 334, t["surface"], t["border"], rx=18))
    out.append(text(764, 70, "CURRENT DIRECTION", 14, t["mint"], 700, spacing=1.5))
    focus = [
        ("01", "Backend Engineering", "API contracts, services, persistence"),
        ("02", "AI-Native Applications", "Retrieval, tools, model workflows"),
        ("03", "Data & Query Layers", "Schema design, SQL, ORM trade-offs"),
        ("04", "Problem Solving", "Algorithms, complexity, contest practice"),
    ]
    y = 94
    for idx, title, sub in focus:
        out.append(rect(762, y, 384, 54, t["elevated"], t["border"], rx=11, sw=1))
        out.append(text(778, y + 33, idx, 15, t["mint"], 700))
        out.append(text(816, y + 23, title, 17, t["text"], 700, family=SANS))
        out.append(text(816, y + 43, sub, 13.5, t["muted"], 400, family=SANS))
        y += 62
    out.append("</svg>\n")
    return "\n".join(out)


def build_architecture(t: dict[str, str], mode: str) -> str:
    out = [svg_start(1200, 352, "Conceptual backend request lifecycle",
                     "Request lifecycle: client, API layer, validation schemas, domain services, data access layer, and storage, with cross-cutting testing and observability.",
                     t)]
    out.append(text(36, 48, "REQUEST LIFECYCLE", 15, t["mint"], 700, spacing=1.6))
    out.append(text(36, 74, "How I reason about boundaries when building backend features", 18, t["secondary"], 400, family=SANS))
    out.append(text(1164, 48, "CONCEPTUAL MODEL", 12, t["muted"], 600, anchor="end", spacing=1.2))

    stages = [
        ("01", "Client", ["Web app · CLI", "API consumer"], "HTTP request"),
        ("02", "API Layer", ["FastAPI / Flask", "Routes & errors"], "Router dispatch"),
        ("03", "Schemas", ["Pydantic models", "Type checks"], "Validated input"),
        ("04", "Services", ["Business rules", "Transactions"], "Domain logic"),
        ("05", "Data Layer", ["SQLAlchemy", "SQL queries"], "ORM / SQL"),
        ("06", "Storage", ["PostgreSQL", "SQLite"], "Persisted rows"),
    ]
    w, gap, x0, y = 160, 24, 28, 102
    for i, (num, title, lines, foot) in enumerate(stages):
        x = x0 + i * (w + gap)
        out.append(rect(x, y, w, 148, t["surface"], t["border"], rx=15))
        out.append(rect(x + 14, y + 14, 34, 24, t["mint_soft"], rx=6))
        out.append(text(x + 31, y + 31, num, 13, t["mint"], 700, anchor="middle"))
        out.append(text(x + 16, y + 72, title, 19, t["text"], 700, family=SANS))
        out.append(text(x + 16, y + 99, lines[0], 14, t["secondary"], 400))
        out.append(text(x + 16, y + 121, lines[1], 13, t["muted"], 400))
        if i < len(stages) - 1:
            ax1, ax2 = x + w + 2, x + w + gap - 2
            ay = y + 74
            out.append(line(ax1, ay, ax2 - 4, ay, t["mint"], 1.6, opacity=0.75))
            out.append(f'<path d="M {ax2 - 5:.1f} {ay - 4:.1f} L {ax2 + 1:.1f} {ay:.1f} L {ax2 - 5:.1f} {ay + 4:.1f} Z" fill="{t["mint"]}"/>')
            out.append(f'<circle r="2.6" fill="{t["text"]}"><animateMotion dur="2.8s" begin="-{i * 0.46:.2f}s" repeatCount="indefinite" path="M {ax1:.1f} {ay:.1f} L {ax2:.1f} {ay:.1f}"/></circle>')

    # Bottom feedback & quality strip
    out.append(rect(28, 274, 1144, 52, t["surface"], t["border"], rx=12))
    principles = [("VALIDATE AT EDGES", 52), ("KEEP RULES IN SERVICES", 392), ("MAKE QUERIES EXPLICIT", 752)]
    for label, x in principles:
        out.append(f'<circle cx="{x}" cy="300" r="4" fill="{t["cyan"]}"/>')
        out.append(text(x + 14, 305, label, 14, t["secondary"], 600, spacing=0.8))
    out.append("</svg>\n")
    return "\n".join(out)


def build_philosophy(t: dict[str, str], mode: str) -> str:
    out = [svg_start(1200, 340, "Engineering build loop",
                     "Iterative engineering loop: understand, architect, implement, test, debug, refine, and document, guided by correctness, legibility, and evidence.",
                     t)]
    cx, cy, rx, ry = 278, 176, 152, 114
    out.append(text(278, 32, "ITERATION LOOP", 13, t["mint"], 700, anchor="middle", spacing=1.5))
    path_d = f"M {cx} {cy - ry} A {rx} {ry} 0 1 1 {cx - 0.1} {cy - ry}"
    out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{t["border"]}" stroke-width="2.5"/>')
    out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx - 18}" ry="{ry - 14}" fill="none" stroke="{t["grid"]}" stroke-width="1" stroke-dasharray="4 6"/>')
    labels = ["Understand", "Architect", "Implement", "Test", "Debug", "Refine", "Document"]
    boxes = []
    for i, label in enumerate(labels):
        ang = math.radians(-90 + i * (360 / 7))
        bx, by = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        boxes.append((bx - 54, by - 16, bx + 54, by + 16))
        out.append(rect(bx - 54, by - 16, 108, 32, t["surface"], t["mint"] if i in (0, 3) else t["border"], rx=16, sw=1.4))
        out.append(text(bx, by + 5, label, 13.5, t["text"], 600, anchor="middle", family=SANS))
    # Verify label boxes do not overlap
    for a in range(len(boxes)):
        for b in range(a + 1, len(boxes)):
            x1, y1, x2, y2 = boxes[a]
            u1, v1, u2, v2 = boxes[b]
            overlap = max(0, min(x2, u2) - max(x1, u1)) * max(0, min(y2, v2) - max(y1, v1))
            assert overlap == 0, f"Philosophy node overlap: {labels[a]} / {labels[b]}"
    out.append(f'<circle r="6" fill="{t["mint"]}"><animateMotion dur="12s" repeatCount="indefinite" path="{path_d}"/></circle>')
    out.append(f'<circle r="3" fill="{t["cyan"]}" opacity="0.75"><animateMotion dur="12s" begin="-1.1s" repeatCount="indefinite" path="{path_d}"/></circle>')
    out.append(text(cx, cy - 6, "BUILD", 20, t["text"], 800, anchor="middle", spacing=1.5))
    out.append(text(cx, cy + 20, "WITH EVIDENCE", 12, t["mint"], 700, anchor="middle", spacing=1.2))

    cards = [
        ("01 / CORRECTNESS FIRST", "Understand constraints and edge cases before reaching for abstractions.", "Reproduce  /  isolate  /  fix  /  regression check"),
        ("02 / LEGIBLE SYSTEMS", "Prefer explicit schemas, small modules, and boundaries a reader can trace.", "Clear naming · predictable errors · real docs"),
        ("03 / HONEST TRADE-OFFS", "Every shortcut has a cost. Document limitations instead of hiding them.", "Measure assumptions · note what comes next"),
    ]
    y = 44
    for tag, line1, line2 in cards:
        out.append(rect(548, y, 616, 80, t["surface"], t["border"], rx=14))
        out.append(text(572, y + 25, tag, 13, t["mint"], 700, spacing=1))
        out.append(text(572, y + 49, line1, 16.5, t["text"], 600, family=SANS))
        out.append(text(572, y + 69, line2, 13.5, t["muted"], 400, family=SANS))
        y += 94
    out.append("</svg>\n")
    return "\n".join(out)


def build_roadmap(t: dict[str, str], mode: str) -> str:
    out = [svg_start(1200, 424, "Engineering learning trajectory",
                     "Roadmap across computer science, backend engineering, databases, AI/ML, system design, and infrastructure with honest stage labels.",
                     t)]
    out.append(text(32, 46, "ENGINEERING TRAJECTORY", 15, t["mint"], 700, spacing=1.5))
    out.append(text(32, 72, "Direction of travel — stage labels describe current learning, not claimed mastery.", 16, t["secondary"], 400, family=SANS))

    tracks = [
        ("CS & Algorithms", "Current focus", 0.00, 0.46, t["mint"], "Complexity · C++ · problem patterns"),
        ("Backend APIs", "Current focus", 0.00, 0.42, t["mint"], "FastAPI · REST contracts · testing"),
        ("Databases", "Building depth", 0.06, 0.36, t["cyan"], "SQL · ORM · PostgreSQL indexing"),
        ("AI / ML", "Building depth", 0.04, 0.32, t["cyan"], "ML math · from-scratch models · RAG"),
        ("System Design", "Exploring next", 0.00, 0.20, t["amber"], "Caching · queues · reliability trade-offs"),
        ("Infrastructure", "Building depth", 0.00, 0.28, t["cyan"], "Docker · GitHub Actions · CI hygiene"),
    ]
    x_bar, bar_w = 286, 728
    phases = ["FOUNDATIONS", "BUILD", "APPLY", "DEEPEN"]
    for i, ph in enumerate(phases):
        px = x_bar + i * (bar_w / 4)
        out.append(text(px + 8, 110, ph, 12, t["muted"], 700, spacing=1.2))
    out.append(line(x_bar, 120, x_bar + bar_w, 120, t["border"], 1.5))
    y = 130
    for label, stage, start, end, col, note in tracks:
        out.append(text(32, y + 21, label, 18, t["text"], 700, family=SANS))
        out.append(text(32, y + 40, note, 12.5, t["muted"], 400, family=SANS))
        out.append(rect(x_bar, y + 8, bar_w, 28, t["surface"], t["border"], rx=8, sw=1))
        # Quarter markers
        for q in (1, 2, 3):
            qx = x_bar + q * (bar_w / 4)
            out.append(line(qx, y + 12, qx, y + 32, t["border"], 1, opacity=0.7))
        sx = x_bar + start * bar_w
        ex = x_bar + end * bar_w
        out.append(rect(sx, y + 12, ex - sx, 20, col, rx=5, opacity=0.85))
        out.append(rect(ex - 4, y + 7, 4, 30, t["text"], rx=2))
        out.append(text(x_bar + bar_w + 16, y + 28, stage, 13, col, 700))
        y += 43
    # Legend (placed cleanly at bottom)
    lx = 32
    for lbl, col in [("Current focus", t["mint"]), ("Building depth", t["cyan"]), ("Exploring next", t["amber"])]:
        out.append(rect(lx, 402, 10, 10, col, rx=3))
        out.append(text(lx + 18, 412, lbl, 13, t["secondary"], 600))
        lx += 190
    out.append("</svg>\n")
    return "\n".join(out)


def build_stack(t: dict[str, str], mode: str) -> str:
    out = [svg_start(1200, 384, "Technical ecosystem",
                     "Technologies grouped into languages, backend, databases, AI/ML, and infrastructure. Proficiency varies; tools are listed as used or studied.",
                     t, grid=False)]
    out.append(text(28, 42, "TECHNICAL ECOSYSTEM", 14, t["mint"], 700, spacing=1.5))
    out.append(text(1172, 42, "USED & IN ACTIVE LEARNING", 12, t["muted"], 600, anchor="end", spacing=1.2))
    groups = [
        ("01", "Languages", ["Python", "C++", "JavaScript", "TypeScript"]),
        ("02", "Backend", ["FastAPI", "Flask", "REST APIs", "SQLAlchemy"]),
        ("03", "Databases", ["PostgreSQL", "MySQL", "SQLite", "Redis"]),
        ("04", "AI / ML", ["PyTorch", "Hugging Face", "LangChain", "Groq", "LLMs / RAG"]),
        ("05", "Infra", ["Docker", "GitHub Actions"]),
    ]
    x, w, gap, y, h = 24, 216, 18, 64, 296
    for num, title, items in groups:
        out.append(rect(x, y, w, h, t["surface"], t["border"], rx=16))
        out.append(text(x + 18, y + 32, num, 13, t["mint"], 700))
        out.append(text(x + 18, y + 64, title, 21, t["text"], 700, family=SANS))
        out.append(line(x + 18, y + 80, x + w - 18, y + 80, t["border"], 1.2))
        cy = y + 96
        for item in items:
            out.append(rect(x + 16, cy, w - 32, 32, t["elevated"], t["border"], rx=8, sw=1))
            out.append(f'<circle cx="{x + 29}" cy="{cy + 16}" r="3" fill="{t["cyan"]}"/>')
            out.append(text(x + 41, cy + 21, item, 15, t["secondary"], 600))
            cy += 41
        x += w + gap
    out.append("</svg>\n")
    return "\n".join(out)


def build_link_pill(slug: str, label: str, tag: str, width: int) -> None:
    t = THEMES["dark"]
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="42" viewBox="0 0 {width} 42" role="img" aria-label="{esc(label)}">
<title>{esc(label)}</title>
<rect x="1" y="1" width="{width - 2}" height="40" rx="10" fill="#101720" stroke="#2A3949" stroke-width="1.5"/>
<rect x="12" y="10" width="24" height="22" rx="6" fill="#153A35"/>
<text x="24" y="25" text-anchor="middle" fill="#58E6C4" font-family="{MONO}" font-size="11" font-weight="700">{esc(tag)}</text>
<text x="46" y="26" fill="#EDF3F5" font-family="{SANS}" font-size="15" font-weight="600">{esc(label)}</text>
<path d="M {width - 22} 25 L {width - 14} 17 M {width - 19} 17 L {width - 14} 17 L {width - 14} 22" fill="none" stroke="#58E6C4" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
'''
    (ASSETS / "links" / f"{slug}.svg").write_text(s, encoding="utf-8")


def main() -> None:
    (ASSETS / "links").mkdir(parents=True, exist_ok=True)
    write_pair("hero", build_hero)
    write_pair("identity", build_identity)
    write_pair("engineering-architecture", build_architecture)
    write_pair("engineering-philosophy", build_philosophy)
    write_pair("learning-trajectory", build_roadmap)
    write_pair("tech-ecosystem", build_stack)
    for args in [
        ("github", "GitHub", "GH", 138),
        ("linkedin", "LinkedIn", "IN", 146),
        ("email", "Email", "@", 126),
        ("leetcode", "LeetCode", "LC", 152),
        ("codeforces", "Codeforces", "CF", 172),
    ]:
        build_link_pill(*args)
    print("Generated static dark/light SVG assets and link buttons.")


if __name__ == "__main__":
    main()
