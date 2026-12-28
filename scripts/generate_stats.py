#!/usr/bin/env python3
"""Fetch real GitHub, LeetCode, and Codeforces data and render local SVG cards.

Design goals:
- Zero runtime external image hosts in README.md (all SVGs live in assets/generated).
- Standard library only (Python 3.11+).
- Per-source fault isolation and last-known-good caching in data/stats-snapshot.json.
  Transient API or Cloudflare failures never replace real numbers with error strings.
- Light + dark SVG variants and an animated SMIL contribution snake.

Usage:
  python3 scripts/generate_stats.py              # fetch live + fall back to cache
  python3 scripts/generate_stats.py --cache-only # offline render from snapshot only
  python3 scripts/generate_stats.py --strict     # exit non-zero if any source fails
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

from theme import MONO, SANS, THEMES, CONTRIBUTION_LEVELS, rect, svg_start, text, line

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "generated"
SNAPSHOT_PATH = ROOT / "data" / "stats-snapshot.json"
CONFIG_PATH = ROOT / "stats-config.json"
USER_AGENT = "Akhil-Profile-Stats/2.0 (+https://github.com/Akhilreddy-GIT/Akhilreddy-GIT)"


# ---------------------------------------------------------------------------
# HTTP and parsing helpers
# ---------------------------------------------------------------------------

def request_bytes(url: str, payload: bytes | None = None, headers: dict[str, str] | None = None,
                  timeout: int = 25, retries: int = 3) -> bytes:
    merged = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    if url.startswith("https://api.github.com/"):
        merged["Accept"] = "application/vnd.github+json"
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            merged["Authorization"] = f"Bearer {token}"
    if headers:
        merged.update(headers)
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=payload, headers=merged)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            last_error = exc
            # 4xx other than 429 is unlikely to succeed on immediate retry
            if 400 <= exc.code < 500 and exc.code != 429:
                raise RuntimeError(f"HTTP {exc.code}") from exc
            time.sleep(2 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            last_error = exc
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Request failed ({type(last_error).__name__})")


def request_json(url: str, payload: bytes | None = None, headers: dict[str, str] | None = None) -> dict | list:
    raw = request_bytes(url, payload=payload, headers=headers)
    try:
        return json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError("Non-JSON response from upstream") from exc


class ContributionParser(HTMLParser):
    """Parse GitHub's public contribution calendar cells and tooltip counts."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.cells: dict[str, dict] = {}
        self.tooltip_for: str | None = None

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        attrs = {k: (v or "") for k, v in attrs_list}
        if tag == "td" and "ContributionCalendar-day" in attrs.get("class", ""):
            cell_id = attrs.get("id", "")
            if cell_id and "data-date" in attrs:
                self.cells[cell_id] = {"date": attrs["data-date"], "level": int(attrs.get("data-level") or 0), "count": 0}
        elif tag == "tool-tip" and attrs.get("for") in self.cells:
            self.tooltip_for = attrs["for"]

    def handle_data(self, data: str) -> None:
        if self.tooltip_for:
            m = re.search(r"([\d,]+)\s+contribution", data, re.I)
            if m:
                self.cells[self.tooltip_for]["count"] = int(m.group(1).replace(",", ""))

    def handle_endtag(self, tag: str) -> None:
        if tag == "tool-tip":
            self.tooltip_for = None


def compute_streaks(counts: dict[str, int], today: date) -> tuple[int, int, int]:
    """Return (current_streak, longest_streak, active_days) with current-day grace."""
    if not counts:
        return 0, 0, 0
    dates = sorted(date.fromisoformat(d) for d in counts)
    start, end = dates[0], dates[-1]
    longest = run = 0
    cur = start
    while cur <= end:
        if counts.get(cur.isoformat(), 0) > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
        cur += timedelta(days=1)
    cursor = today
    if counts.get(cursor.isoformat(), 0) == 0:
        cursor -= timedelta(days=1)
    current = 0
    while cursor >= start and counts.get(cursor.isoformat(), 0) > 0:
        current += 1
        cursor -= timedelta(days=1)
    active = sum(1 for v in counts.values() if v > 0)
    return current, longest, active


# ---------------------------------------------------------------------------
# Source fetchers
# ---------------------------------------------------------------------------

def fetch_github(username: str) -> dict:
    user = request_json(f"https://api.github.com/users/{urllib.parse.quote(username)}")
    repos = request_json(f"https://api.github.com/users/{urllib.parse.quote(username)}/repos?per_page=100&type=owner&sort=updated")
    if not isinstance(repos, list):
        raise RuntimeError("Unexpected GitHub repositories payload")

    html_text = request_bytes(
        f"https://github.com/users/{urllib.parse.quote(username)}/contributions",
        headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"},
    ).decode("utf-8", errors="replace")
    parser = ContributionParser()
    parser.feed(html_text)
    if len(parser.cells) < 300:
        raise RuntimeError(f"Contribution calendar parse incomplete ({len(parser.cells)} cells)")

    missing = [c["date"] for c in parser.cells.values() if c["level"] > 0 and c["count"] == 0]
    if missing:
        # A genuinely zero-count tooltip on a non-zero level is not expected; do not guess counts.
        raise RuntimeError(f"Missing tooltip counts for {len(missing)} active days")

    days = {c["date"]: [c["count"], c["level"]] for c in parser.cells.values()}
    counts = {d: v[0] for d, v in days.items()}
    today = datetime.now(timezone.utc).date()
    cur_streak, longest_streak, active_days = compute_streaks(counts, today)

    lang_bytes: dict[str, int] = {}
    non_fork_count = 0
    for repo in repos:
        if repo.get("fork"):
            continue
        non_fork_count += 1
        try:
            langs = request_json(f"https://api.github.com/repos/{repo['full_name']}/languages")
            if isinstance(langs, dict):
                for lang, size in langs.items():
                    lang_bytes[lang] = lang_bytes.get(lang, 0) + int(size)
        except RuntimeError:
            continue

    total_lang = sum(lang_bytes.values())
    top_langs = [(k, v) for k, v in sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True) if total_lang and v * 100.0 / total_lang >= 0.2][:5]
    languages = [{"name": k, "pct": round(v * 100.0 / total_lang, 1)} for k, v in top_langs] if total_lang else []

    return {
        "total_contributions": sum(counts.values()),
        "current_streak": cur_streak,
        "longest_streak": longest_streak,
        "active_days": active_days,
        "public_repos": int(user.get("public_repos", non_fork_count)),
        "stars": sum(int(r.get("stargazers_count", 0)) for r in repos if not r.get("fork")),
        "languages": languages,
        "days": days,
    }


def fetch_leetcode(username: str) -> dict:
    query = """query userPublicProfile($username: String!) {
      matchedUser(username: $username) {
        username
        submitStatsGlobal { acSubmissionNum { difficulty count } }
      }
    }"""
    payload = json.dumps({"query": query, "variables": {"username": username}}).encode()
    data = request_json("https://leetcode.com/graphql", payload=payload, headers={
        "Content-Type": "application/json",
        "Origin": "https://leetcode.com",
        "Referer": f"https://leetcode.com/u/{urllib.parse.quote(username)}/",
    })
    if not isinstance(data, dict):
        raise RuntimeError("Unexpected LeetCode payload")
    if data.get("errors"):
        raise RuntimeError("LeetCode GraphQL error")
    user = (data.get("data") or {}).get("matchedUser")
    if not user:
        raise RuntimeError("LeetCode user not found")
    counts = {row["difficulty"]: int(row["count"]) for row in user["submitStatsGlobal"]["acSubmissionNum"]}

    year = datetime.now(timezone.utc).year
    q2 = """query userCalendar($username: String!, $year: Int) {
      matchedUser(username: $username) { userCalendar(year: $year) { streak totalActiveDays } }
      userContestRanking(username: $username) { attendedContestsCount rating }
    }"""
    calendar_streak, active_days, contests, contest_rating = None, None, None, None
    try:
        d2 = request_json("https://leetcode.com/graphql",
                          payload=json.dumps({"query": q2, "variables": {"username": username, "year": year}}).encode(),
                          headers={"Content-Type": "application/json", "Referer": "https://leetcode.com/"})
        mu = (d2.get("data") or {}).get("matchedUser") or {}
        cal = mu.get("userCalendar") or {}
        calendar_streak = cal.get("streak")
        active_days = cal.get("totalActiveDays")
        cr = d2.get("data", {}).get("userContestRanking") or {}
        contests = cr.get("attendedContestsCount")
        contest_rating = round(cr["rating"]) if cr.get("rating") is not None else None
    except RuntimeError:
        pass

    return {
        "solved": counts.get("All", sum(counts.values())),
        "easy": counts.get("Easy", 0),
        "medium": counts.get("Medium", 0),
        "hard": counts.get("Hard", 0),
        "streak": calendar_streak,
        "active_days": active_days,
        "contests": contests,
        "contest_rating": contest_rating,
    }


def fetch_codeforces(handle: str) -> dict:
    info = request_json("https://codeforces.com/api/user.info?handles=" + urllib.parse.quote(handle))
    if not isinstance(info, dict) or info.get("status") != "OK" or not info.get("result"):
        raise RuntimeError("Codeforces user.info failed")
    u = info["result"][0]

    solved: set[tuple] = set()
    start = 1
    for page in range(10):
        if page > 0:
            time.sleep(2.0)  # respect Codeforces rate guidance
        st = request_json(f"https://codeforces.com/api/user.status?handle={urllib.parse.quote(handle)}&from={start}&count=1000")
        if not isinstance(st, dict) or st.get("status") != "OK":
            raise RuntimeError("Codeforces user.status failed")
        batch = st.get("result", [])
        for item in batch:
            if item.get("verdict") == "OK":
                p = item.get("problem", {})
                key = (p.get("contestId"), p.get("index"), p.get("name"))
                solved.add(key)
        if len(batch) < 1000:
            break
        start += 1000

    contests = None
    try:
        rt = request_json("https://codeforces.com/api/user.rating?handle=" + urllib.parse.quote(handle))
        if isinstance(rt, dict) and rt.get("status") == "OK":
            contests = len(rt.get("result", []))
    except RuntimeError:
        pass

    return {
        "rating": u.get("rating"),
        "max_rating": u.get("maxRating"),
        "rank": u.get("rank") or "unrated",
        "max_rank": u.get("maxRank") or "unrated",
        "solved": len(solved),
        "contests": contests,
        "country": u.get("country") or "—",
    }


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def status_footer(snap_entry: dict, t: dict[str, str]) -> tuple[str, str]:
    if snap_entry.get("verified_at") and snap_entry.get("stale"):
        return f"Cached snapshot · last verified {snap_entry['verified_at']}", t["amber"]
    return f"Verified {snap_entry.get('verified_at', '—')} · automated refresh", t["muted"]


def unavailable_card(width: int, height: int, title_text: str, handle: str, label: str, t: dict[str, str]) -> str:
    out = [svg_start(width, height, title_text, f"{label} unavailable temporarily. Open profile for current values.", t)]
    out.append(text(36, 56, title_text.upper(), 16, t["mint"], 700, spacing=1.2))
    out.append(text(36, 126, label, 22, t["text"], 600, family=SANS))
    out.append(text(36, 164, f"Profile: {handle}", 17, t["secondary"], 400))
    out.append(text(36, height - 28, "Live fetch unavailable — open profile for current numbers.", 14, t["amber"], 500))
    out.append("</svg>\n")
    return "\n".join(out)


def render_github_overview(data: dict | None, entry: dict, t: dict[str, str], mode: str) -> str:
    if not data:
        return unavailable_card(1200, 266, "GitHub overview", "Akhilreddy-GIT", "GitHub metrics", t)
    out = [svg_start(1200, 266, "GitHub public overview and language mix",
                     f"Public contributions in last 12 months: {data['total_contributions']}. Current streak {data['current_streak']} days, longest streak {data['longest_streak']} days.",
                     t)]
    kpis = [
        (f"{data['total_contributions']:,}", "PUBLIC CONTRIBUTIONS · 12 MO"),
        (f"{data['current_streak']} d", "CURRENT STREAK"),
        (f"{data['longest_streak']} d", "LONGEST STREAK"),
        (f"{data['public_repos']}", "PUBLIC REPOSITORIES"),
    ]
    col_w = 282
    for i, (val, lbl) in enumerate(kpis):
        x = 36 + i * col_w
        if i > 0:
            out.append(line(x - 20, 34, x - 20, 126, t["border"], 1.5))
        out.append(text(x, 84, val, 46, t["mint"] if i == 0 else t["text"], 800, family=SANS))
        out.append(text(x, 116, lbl, 12, t["muted"], 700, spacing=0.8))

    out.append(line(36, 146, 1164, 146, t["border"], 1.2))
    out.append(text(36, 176, "LANGUAGE MIX · PUBLIC NON-FORK REPOSITORIES BY BYTES", 12, t["cyan"], 700, spacing=0.9))
    colors = [t["mint"], t["cyan"], t["emerald"], t["amber"], t["secondary"]]
    langs = data.get("languages", [])
    bx, by, bw = 36, 190, 1128
    out.append(rect(bx, by, bw, 16, t["cell_empty"], rx=8))
    cursor = bx
    for i, item in enumerate(langs):
        seg = bw * item["pct"] / 100.0
        if seg > 0.5:
            out.append(rect(cursor, by, max(1.0, seg), 16, colors[i % len(colors)], rx=0))
            cursor += seg
    lx = 36
    for i, item in enumerate(langs[:5]):
        label = f"{item['name']} {item['pct']:.1f}%"
        out.append(f'<circle cx="{lx + 5}" cy="238" r="4.5" fill="{colors[i % len(colors)]}"/>')
        out.append(text(lx + 16, 243, label, 13.5, t["secondary"], 600))
        lx += max(140, len(label) * 9 + 46)
    ftxt, fcol = status_footer(entry, t)
    out.append(text(1164, 176, ftxt, 12, fcol, 500, anchor="end"))
    out.append("</svg>\n")
    return "\n".join(out)


def render_cp(data: dict[str, dict | None], entries: dict[str, dict], t: dict[str, str], mode: str) -> str:
    out = [svg_start(1200, 344, "Competitive programming statistics",
                     "LeetCode and Codeforces statistics fetched from official public endpoints.", t)]
    panels = [(24, "leetcode", "LEETCODE"), (612, "codeforces", "CODEFORCES")]
    handles = data.get("_handles", {})
    for x0, key, label in panels:
        entry = entries[key]
        d = data.get(key)
        out.append(rect(x0, 22, 564, 300, t["surface"], t["border"], rx=18))
        accent = t["mint"] if key == "leetcode" else t["cyan"]
        out.append(text(x0 + 28, 58, label, 15, accent, 800, spacing=1.6))
        handle = handles.get(key, "")
        out.append(text(x0 + 536, 58, f"@{handle}", 14, t["muted"], 600, anchor="end"))

        if not d:
            out.append(text(x0 + 28, 146, "Live numbers temporarily unavailable", 21, t["text"], 600, family=SANS))
            out.append(text(x0 + 28, 184, f"Open the {label.title()} profile for current stats.", 16, t["secondary"], 400, family=SANS))
            out.append(text(x0 + 28, 296, "No fabricated fallback values shown.", 14, t["amber"], 600))
            continue

        ftxt, fcol = status_footer(entry, t)
        if key == "leetcode":
            out.append(text(x0 + 28, 126, f"{d['solved']}", 54, t["text"], 800, family=SANS))
            out.append(text(x0 + 28, 152, "PROBLEMS SOLVED", 12, t["muted"], 700, spacing=1))
            # Secondary KPIs top right
            out.append(text(x0 + 338, 106, str(d.get("streak") if d.get("streak") is not None else "—"), 30, accent, 800, family=SANS))
            out.append(text(x0 + 338, 130, "STREAK (DAYS)", 11, t["muted"], 700))
            out.append(text(x0 + 452, 106, str(d.get("active_days") if d.get("active_days") is not None else "—"), 30, t["text"], 800, family=SANS))
            out.append(text(x0 + 452, 130, "ACTIVE DAYS", 11, t["muted"], 700))

            total = max(1, d["easy"] + d["medium"] + d["hard"])
            bx, bw = x0 + 28, 508
            out.append(rect(bx, 174, bw, 12, t["elevated"], rx=6))
            cx = bx
            for val, col in [(d["easy"], t["mint"]), (d["medium"], t["cyan"]), (d["hard"], t["amber"])]:
                seg = bw * val / total
                if seg > 0:
                    out.append(rect(cx, 174, max(2, seg), 12, col, rx=0))
                    cx += seg
            cols = [(f"{d['easy']}", "EASY", t["mint"]), (f"{d['medium']}", "MEDIUM", t["cyan"]), (f"{d['hard']}", "HARD", t["amber"])]
            for i, (val, lbl, col) in enumerate(cols):
                xx = x0 + 28 + i * 174
                out.append(text(xx, 234, val, 27, col, 800, family=SANS))
                out.append(text(xx, 258, lbl, 11.5, t["muted"], 700, spacing=1))
        else:
            rating_txt = str(d["rating"]) if d.get("rating") is not None else "Unrated"
            out.append(text(x0 + 28, 126, rating_txt, 54, t["text"], 800, family=SANS))
            out.append(text(x0 + 28, 152, "CURRENT RATING", 12, t["muted"], 700, spacing=1))
            out.append(text(x0 + 338, 106, str(d["max_rating"] or "—"), 30, accent, 800, family=SANS))
            out.append(text(x0 + 338, 130, "MAX RATING", 11, t["muted"], 700))
            out.append(text(x0 + 452, 106, str(d["contests"] if d.get("contests") is not None else "—"), 30, t["text"], 800, family=SANS))
            out.append(text(x0 + 452, 130, "CONTESTS", 11, t["muted"], 700))

            stats = [(d.get("rank") or "unrated", "CURRENT RANK"), (d.get("country") or "—", "COUNTRY"), (str(d["solved"]), "PROBLEMS SOLVED")]
            for i, (val, lbl) in enumerate(stats):
                xx = x0 + 28 + i * 174
                out.append(text(xx, 230, val, 24 if len(val) < 10 else 19, accent if i == 2 else t["text"], 800, family=SANS))
                out.append(text(xx, 258, lbl, 11.5, t["muted"], 700, spacing=1))

        out.append(line(x0 + 28, 276, x0 + 536, 276, t["border"], 1.2))
        out.append(text(x0 + 28, 302, ftxt, 12.5, fcol, 600))
    out.append("</svg>\n")
    return "\n".join(out)


def build_snake_points(cols: int, x0: float, y0: float, pitch: float, size: float) -> list[tuple[float, float]]:
    pts = []
    for c in range(cols):
        rows = range(7) if c % 2 == 0 else range(6, -1, -1)
        for r in rows:
            pts.append((x0 + c * pitch + size / 2, y0 + r * pitch + size / 2))
    return pts


def compressed_loop_path(loop_pts: list[tuple[float, float]], offset: int) -> tuple[float, float, str, str]:
    """Return (start_x, start_y, relative_path, key_times) with constant pixel speed.

    Collinear intermediate grid cells are removed, and keyPoints/keyTimes keep
    timing proportional to distance along each axis-aligned segment.
    """
    n = len(loop_pts)
    pts = [loop_pts[(offset + j) % n] for j in range(n)]
    dirs: list[tuple[int, int]] = []
    for k in range(n):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % n]
        dx, dy = round(x1 - x0), round(y1 - y0)
        norm = (0 if dx == 0 else (1 if dx > 0 else -1), 0 if dy == 0 else (1 if dy > 0 else -1))
        dirs.append(norm)
    compressed: list[tuple[float, float]] = [pts[0]]
    for k in range(1, n):
        if dirs[k] != dirs[k - 1]:
            compressed.append(pts[k])
    compressed.append(pts[0])
    dists = [0.0]
    for i in range(1, len(compressed)):
        x0, y0 = compressed[i - 1]
        x1, y1 = compressed[i]
        dists.append(dists[-1] + ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)
    total = dists[-1] or 1.0
    ox, oy = compressed[0]
    rel_d = "M " + " L ".join(f"{x - ox:.0f} {y - oy:.0f}" for x, y in compressed)
    key_times = ";".join("1" if i == len(dists) - 1 else f"{d / total:.6f}".rstrip("0").rstrip(".") for i, d in enumerate(dists))
    return ox, oy, rel_d, key_times


def render_snake(data: dict | None, t: dict[str, str], mode: str) -> str:
    out = [svg_start(1200, 268, "Public contribution calendar with animated trace",
                     "Animated snake moving through the public GitHub contribution calendar.", t, grid=False)]
    if not data:
        return unavailable_card(1200, 268, "Contribution snake", "Akhilreddy-GIT", "Contribution trace", t)
    days = data.get("days") or {}
    dates = sorted(date.fromisoformat(d) for d in days) if days else [date.today() - timedelta(days=364), date.today()]
    start_sunday = dates[0] - timedelta(days=(dates[0].weekday() + 1) % 7)
    cols = (dates[-1] - start_sunday).days // 7 + 1
    pitch, size = 19, 13
    grid_w = (cols - 1) * pitch + size
    x0 = (1200 - grid_w) / 2
    y0 = 64
    total_c = int(data.get("total_contributions", 0))
    active_c = int(data.get("active_days", 0))
    out.append(text(32, 36, "PUBLIC CONTRIBUTION CALENDAR", 14, t["mint"], 700, spacing=1.3))
    out.append(text(1168, 36, f"{total_c:,} contributions · {active_c} active days", 14, t["secondary"], 600, anchor="end"))
    prev_month = start_sunday.month
    for c in range(1, cols):
        col_date = start_sunday + timedelta(days=c * 7)
        if col_date.month != prev_month and col_date <= dates[-1]:
            out.append(text(x0 + c * pitch, 56, col_date.strftime("%b"), 11, t["muted"], 600))
            prev_month = col_date.month
    for r, lbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        out.append(text(x0 - 10, y0 + r * pitch + 11, lbl, 10.5, t["muted"], 500, anchor="end"))
    palette = CONTRIBUTION_LEVELS[mode]
    for c in range(cols):
        for r in range(7):
            iso = (start_sunday + timedelta(days=c * 7 + r)).isoformat()
            if iso in days:
                lvl = max(0, min(4, int(days[iso][1])))
                out.append(rect(x0 + c * pitch, y0 + r * pitch, size, size, palette[lvl], rx=3))

    base_pts = build_snake_points(cols, x0, y0, pitch, size)
    loop_pts = base_pts + base_pts[-2:0:-1]
    # Verify every step in loop is adjacent Manhattan movement
    for i in range(len(loop_pts)):
        x1, y1 = loop_pts[i]
        x2, y2 = loop_pts[(i + 1) % len(loop_pts)]
        assert abs(abs(x2 - x1) + abs(y2 - y1) - pitch) < 0.01, "Snake loop has non-adjacent step"

    segments = 14
    for i in range(segments - 1, -1, -1):
        frac = i / (segments - 1)
        opacity = 1.0 - frac * 0.78
        radius = 5.8 - frac * 2.4
        col = t["mint"] if i == 0 else t["emerald"]
        offset = (-i * 2) % len(loop_pts)
        ox, oy, dpath, kt = compressed_loop_path(loop_pts, offset)
        glow = f' stroke="{t["canvas"]}" stroke-width="1.5"' if i == 0 else ""
        out.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{radius:.2f}" fill="{col}" opacity="{opacity:.2f}"{glow}>'
                   f'<animateMotion dur="84s" repeatCount="indefinite" calcMode="linear" keyTimes="{kt}" keyPoints="{kt}" path="{dpath}"/></circle>')
    ly = 242
    out.append(text(32, ly + 4, "Less", 11.5, t["muted"], 500))
    for i, col in enumerate(palette):
        out.append(rect(66 + i * 18, ly - 6, 12, 12, col, rx=3))
    out.append(text(158, ly + 4, "More", 11.5, t["muted"], 500))
    out.append(text(1168, ly + 4, "Self-hosted calendar + SMIL trace · no external API at view time", 11.5, t["muted"], 500, anchor="end"))
    out.append("</svg>\n")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Orchestration and cache management
# ---------------------------------------------------------------------------

def load_snapshot() -> dict:
    if SNAPSHOT_PATH.exists():
        try:
            snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
            if isinstance(snap.get("sources"), dict):
                return snap
        except (json.JSONDecodeError, OSError):
            pass
    return {"version": 1, "sources": {}}


def save_snapshot(snap: dict) -> None:
    SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = SNAPSHOT_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(snap, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(SNAPSHOT_PATH)


def update_source(snap: dict, key: str, fetcher, label: str, strict: bool) -> tuple[bool, str]:
    today = datetime.now(timezone.utc).date().isoformat()
    previous = snap["sources"].get(key, {})
    try:
        data = fetcher()
        snap["sources"][key] = {"data": data, "verified_at": today, "stale": False}
        return True, f"{label}: refreshed ({today})"
    except Exception as exc:  # fault isolation per source
        if previous.get("data"):
            previous["stale"] = True
            previous["last_error"] = type(exc).__name__
            snap["sources"][key] = previous
            msg = f"{label}: upstream failed ({type(exc).__name__}); using cached data from {previous.get('verified_at')}"
        else:
            snap["sources"][key] = {"data": None, "verified_at": None, "stale": True, "last_error": type(exc).__name__}
            msg = f"{label}: upstream failed ({type(exc).__name__}) and no cache exists; rendered honest fallback card"
        print(msg, file=sys.stderr)
        return False, msg


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-only", action="store_true", help="Do not make network requests")
    parser.add_argument("--strict", action="store_true", help="Fail exit code if any source fails")
    args = parser.parse_args()

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    gh_user = cfg["github"]
    lc_user = cfg["leetcode"]
    cf_user = cfg["codeforces"]
    snap = load_snapshot()

    statuses: list[str] = []
    all_ok = True
    if not args.cache_only:
        jobs = [
            ("github", lambda: fetch_github(gh_user), "GitHub"),
            ("leetcode", lambda: fetch_leetcode(lc_user), "LeetCode"),
            ("codeforces", lambda: fetch_codeforces(cf_user), "Codeforces"),
        ]
        for key, fn, label in jobs:
            ok, msg = update_source(snap, key, fn, label, args.strict)
            statuses.append(msg)
            all_ok = all_ok and ok
        save_snapshot(snap)
    else:
        statuses.append("Rendered from local snapshot (--cache-only)")

    ASSETS.mkdir(parents=True, exist_ok=True)
    sources = snap["sources"]
    for mode, theme in THEMES.items():
        (ASSETS / f"github-overview-{mode}.svg").write_text(
            render_github_overview(sources.get("github", {}).get("data"), sources.get("github", {}), theme, mode), encoding="utf-8")
        cp_payload = {
            "leetcode": sources.get("leetcode", {}).get("data"),
            "codeforces": sources.get("codeforces", {}).get("data"),
            "_handles": {"leetcode": lc_user, "codeforces": cf_user},
        }
        cp_entries = {"leetcode": sources.get("leetcode", {}), "codeforces": sources.get("codeforces", {})}
        (ASSETS / f"cp-stats-{mode}.svg").write_text(render_cp(cp_payload, cp_entries, theme, mode), encoding="utf-8")
        (ASSETS / f"snake-{mode}.svg").write_text(
            render_snake(sources.get("github", {}).get("data"), theme, mode), encoding="utf-8")

    summary = "\n".join(f"- {s}" for s in statuses)
    print("\nProfile asset generation summary:\n" + summary)
    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as fh:
            fh.write("### Profile SVG refresh\n" + summary + "\n")
    return 1 if (args.strict and not all_ok) else 0


if __name__ == "__main__":
    raise SystemExit(main())
