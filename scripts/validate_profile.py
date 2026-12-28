#!/usr/bin/env python3
"""Strict offline quality control for the GitHub profile repository.

Checks README references, SVG syntax/accessibility/SMIL invariants, placeholders,
personal-claim guardrails, WCAG AA token contrast, stats snapshot integrity, and
GitHub Actions least-privilege configuration. Exits non-zero on any failure.
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from theme import THEMES, contrast_ratio

ROOT = Path(__file__).resolve().parents[1]
OWNER_REPO = "Akhilreddy-GIT/Akhilreddy-GIT"
RAW_PREFIX = f"https://raw.githubusercontent.com/{OWNER_REPO}/main/"

PLACEHOLDER_PATTERNS = [
    r"PUT_", r"YOUR_USERNAME", r"YOUR[_-]TOKEN", r"PASTE MY", r"\[PASTE",
    r"\bTODO:", r"\bTBD\b", r"example\.com", r"INSERT_HERE",
]

INFLATED_CLAIM_PATTERNS = [
    r"\b(senior|staff|principal)\s+(software\s+)?engineer\b",
    r"\byears of (professional )?experience\b",
    r"\bexpert\s+in\s+all\b",
    r"\bworked\s+at\s+(Google|Meta|Amazon|Microsoft)\b",
]


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def validate_svgs(errors: list[str]) -> int:
    svgs = sorted((ROOT / "assets").rglob("*.svg"))
    total_bytes = 0
    for path in svgs:
        size = path.stat().st_size
        total_bytes += size
        rel = path.relative_to(ROOT)
        if size > 200_000:
            errors.append(f"{rel}: exceeds 200 KB budget ({size} bytes)")
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as exc:
            errors.append(f"{rel}: invalid XML ({exc})")
            continue
        if local_name(root.tag) != "svg":
            errors.append(f"{rel}: root element is not <svg>")
        if root.get("role") != "img":
            errors.append(f"{rel}: missing role=\"img\"")
        if not (root.get("aria-label") or root.get("aria-labelledby")):
            errors.append(f"{rel}: missing aria-label/aria-labelledby")
        tags = {local_name(el.tag) for el in root.iter()}
        if "script" in tags or "foreignObject" in tags:
            errors.append(f"{rel}: forbidden script or foreignObject element")
        if "title" not in tags:
            errors.append(f"{rel}: missing <title>")
        text_blob = "".join(root.itertext())
        for pat in PLACEHOLDER_PATTERNS:
            if re.search(pat, text_blob, re.I):
                errors.append(f"{rel}: placeholder-like string matches {pat}")
        for el in root.iter():
            if local_name(el.tag) == "animateMotion" and "keyTimes" in el.attrib and "keyPoints" in el.attrib:
                kt = el.attrib["keyTimes"].split(";")
                kp = el.attrib["keyPoints"].split(";")
                if len(kt) != len(kp):
                    errors.append(f"{rel}: animateMotion keyTimes ({len(kt)}) != keyPoints ({len(kp)})")
                if abs(float(kp[0]) - 0.0) > 1e-9 or abs(float(kp[-1]) - 1.0) > 1e-9:
                    errors.append(f"{rel}: animateMotion keyPoints must span 0 to 1")
    if total_bytes > 1_500_000:
        errors.append(f"Total SVG payload {total_bytes} exceeds 1.5 MB budget")
    return total_bytes


def validate_readme(errors: list[str]) -> None:
    readme_path = ROOT / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    lower = readme.lower()
    for forbidden in ("<script", "<style", "javascript:", "onerror="):
        if forbidden in lower:
            errors.append(f"README contains GitHub-unsafe HTML: {forbidden}")
    for pat in PLACEHOLDER_PATTERNS + INFLATED_CLAIM_PATTERNS:
        if re.search(pat, readme, re.I):
            errors.append(f"README matches forbidden pattern: {pat}")

    if readme.count("<!-- PROJECTS:START -->") != 1 or readme.count("<!-- PROJECTS:END -->") != 1:
        errors.append("README project markers missing or duplicated")

    # Every local image reference must exist.
    for m in re.finditer(r'(?:src|srcset)="\./([^"]+)"', readme):
        target = ROOT / m.group(1)
        if not target.is_file():
            errors.append(f"Broken local asset reference: ./{m.group(1)}")

    # Raw absolute URLs are used only for GitHub dark/light <source> selection.
    for m in re.finditer(r'srcset="https://raw\.githubusercontent\.com/([^"]+)"', readme):
        full = m.group(1)
        if not full.startswith(f"{OWNER_REPO}/main/"):
            errors.append(f"Unexpected external raw srcset: {full}")
            continue
        rel = full[len(f"{OWNER_REPO}/main/"):]
        if not (ROOT / rel).is_file():
            errors.append(f"Raw srcset maps to missing file in repo: {rel}")

    # Zero third-party <img src="https://..."> hosts allowed.
    for m in re.finditer(r'<img\b[^>]*\bsrc="https?://([^/"]+)', readme):
        errors.append(f"External image host found in <img src>: {m.group(1)}")

    # Every <img> must carry non-empty alt text.
    for tag in re.findall(r"<img\b[^>]*>", readme):
        alt = re.search(r'\balt="([^"]*)"', tag)
        if not alt or not alt.group(1).strip():
            errors.append(f"<img> missing non-empty alt: {tag[:80]}")

    cfg = json.loads((ROOT / "stats-config.json").read_text(encoding="utf-8"))
    for required_link in [
        f"https://github.com/{cfg['github']}",
        f"https://leetcode.com/u/{cfg['leetcode']}/",
        f"https://codeforces.com/profile/{cfg['codeforces']}",
        "https://www.linkedin.com/in/karumuru-nagasai-akhil-reddy-3a3b24414",
        "mailto:kns.akhilreddy@gmail.com",
    ]:
        if required_link not in readme:
            errors.append(f"README missing verified profile/contact link: {required_link}")

    for href in re.findall(r'href="([^"]+)"', readme):
        if not (href.startswith("https://") or href.startswith("mailto:")):
            errors.append(f"Non-HTTPS or malformed href: {href}")


def validate_projects_and_snapshot(errors: list[str]) -> None:
    cfg = json.loads((ROOT / "config" / "projects.json").read_text(encoding="utf-8"))
    for p in cfg.get("featured", []):
        url = p.get("repo_url") or ""
        if not url.startswith("https://github.com/"):
            errors.append(f"Featured project {p['name']} lacks verified GitHub repo_url")
        for mode in ("dark", "light"):
            card = ROOT / "assets" / "projects" / f"{p['slug']}-{mode}.svg"
            if not card.is_file():
                errors.append(f"Missing project card: {card.relative_to(ROOT)}")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        if f"./assets/projects/{p['slug']}-light.svg" not in readme:
            errors.append(f"README missing project card reference for {p['slug']}")

    snap_path = ROOT / "data" / "stats-snapshot.json"
    if not snap_path.is_file():
        errors.append("Missing seeded data/stats-snapshot.json")
        return
    snap = json.loads(snap_path.read_text(encoding="utf-8"))
    for source in ("github", "leetcode", "codeforces"):
        entry = snap.get("sources", {}).get(source, {})
        if not entry.get("data"):
            errors.append(f"Snapshot has no usable {source} data")


def validate_contrast(errors: list[str]) -> None:
    for mode, t in THEMES.items():
        for fg in ("text", "secondary", "muted", "mint", "cyan", "amber"):
            for bg in ("canvas", "surface", "elevated"):
                ratio = contrast_ratio(t[fg], t[bg])
                if ratio < 4.5:
                    errors.append(f"Contrast {mode} {fg} on {bg} = {ratio:.2f} (< 4.5 WCAG AA)")


def validate_workflow(errors: list[str]) -> None:
    wf_dir = ROOT / ".github" / "workflows"
    files = sorted(wf_dir.glob("*.yml")) + sorted(wf_dir.glob("*.yaml"))
    if not files:
        errors.append("No GitHub Actions workflow found")
    for wf in files:
        raw = wf.read_text(encoding="utf-8")
        try:
            import yaml  # type: ignore
            parsed = yaml.safe_load(raw)
            trigger = parsed.get("on", parsed.get(True, {})) if isinstance(parsed, dict) else {}
            if isinstance(parsed, dict) and parsed.get("permissions") != {"contents": "write"}:
                errors.append(f"{wf.name}: permissions must be least-privilege contents: write")
            if "workflow_dispatch" not in trigger or not trigger.get("schedule"):
                errors.append(f"{wf.name}: missing workflow_dispatch or schedule trigger")
        except ImportError:
            if "contents: write" not in raw or "workflow_dispatch:" not in raw:
                errors.append(f"{wf.name}: basic workflow checks failed (PyYAML unavailable)")
        if "secrets.PAT" in raw or "GH_PAT" in raw:
            errors.append(f"{wf.name}: requires a personal access token unnecessarily")


def main() -> int:
    errors: list[str] = []
    total_bytes = validate_svgs(errors)
    validate_readme(errors)
    validate_projects_and_snapshot(errors)
    validate_contrast(errors)
    validate_workflow(errors)
    svg_count = len(list((ROOT / "assets").rglob("*.svg")))
    if errors:
        print("PROFILE VALIDATION FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"PROFILE VALIDATION PASSED: {svg_count} valid SVGs ({total_bytes / 1024:.1f} KiB total), "
          "all local/remote asset mappings verified, zero external image hosts, WCAG AA contrast OK, "
          "no placeholders, least-privilege workflow OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
