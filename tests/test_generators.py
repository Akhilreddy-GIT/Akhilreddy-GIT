"""Unit tests for the profile SVG generators and cache fallback logic."""
from __future__ import annotations

import hashlib
import json
import sys
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import generate_projects as gp  # noqa: E402
import generate_static_assets as gs  # noqa: E402
import generate_stats as gstats  # noqa: E402


class ParsingAndStreakTests(unittest.TestCase):
    def test_contribution_html_parser(self) -> None:
        sample = """
        <h2 id="js-contribution-activity-description">15 contributions in the last year</h2>
        <table>
          <tr>
            <td class="ContributionCalendar-day" id="c-0" data-date="2026-12-24" data-level="0"></td>
            <td class="ContributionCalendar-day" id="c-1" data-date="2026-12-25" data-level="2"></td>
            <tool-tip for="c-0">No contributions on December 24th.</tool-tip>
            <tool-tip for="c-1">14 contributions on December 25th.</tool-tip>
          </tr>
        </table>
        """
        parser = gstats.ContributionParser()
        parser.feed(sample)
        self.assertEqual(len(parser.cells), 2)
        self.assertEqual(parser.cells["c-1"]["count"], 14)
        self.assertEqual(parser.cells["c-0"]["count"], 0)

    def test_compute_streaks_current_day_grace(self) -> None:
        counts = {
            "2026-12-20": 1,
            "2026-12-21": 2,
            "2026-12-22": 0,  # breaks longest streak
            "2026-12-26": 3,
            "2026-12-27": 2,
            # 2026-12-28 (today) not yet active — must not break current streak
        }
        current, longest, active = gstats.compute_streaks(counts, date(2026, 12, 28))
        self.assertEqual(current, 2)
        self.assertEqual(longest, 2)
        self.assertEqual(active, 4)


class CacheResilienceTests(unittest.TestCase):
    def test_transient_failure_keeps_last_known_good_data(self) -> None:
        snap = {"version": 1, "sources": {
            "leetcode": {"data": {"solved": 99}, "verified_at": "2026-12-20", "stale": False}
        }}
        with mock.patch("sys.stderr"):
            ok, _ = gstats.update_source(snap, "leetcode", lambda: (_ for _ in ()).throw(TimeoutError()), "LeetCode", False)
        self.assertFalse(ok)
        entry = snap["sources"]["leetcode"]
        self.assertEqual(entry["data"], {"solved": 99})
        self.assertEqual(entry["verified_at"], "2026-12-20")
        self.assertTrue(entry["stale"])

    def test_missing_cache_never_fabricates_numbers(self) -> None:
        snap = {"version": 1, "sources": {}}
        ok, _ = gstats.update_source(snap, "codeforces", lambda: (_ for _ in ()).throw(RuntimeError("HTTP 403")), "Codeforces", False)
        self.assertFalse(ok)
        self.assertIsNone(snap["sources"]["codeforces"]["data"])


class GeometryAndConfigTests(unittest.TestCase):
    def test_snake_motion_invariants(self) -> None:
        base = gstats.build_snake_points(10, 20, 20, 19, 13)
        loop = base + base[-2:0:-1]
        ox, oy, dpath, kt = gstats.compressed_loop_path(loop, 5)
        keys = kt.split(";")
        self.assertEqual(keys[0], "0")
        self.assertEqual(keys[-1], "1")
        self.assertTrue(dpath.startswith("M 0 0"))
        self.assertTrue(dpath.endswith("L 0 0"))
        self.assertGreater(len(keys), 20)
        vals = [float(k) for k in keys]
        self.assertTrue(all(vals[i] < vals[i + 1] for i in range(len(vals) - 1)))

    def test_project_url_validation_blocks_placeholders(self) -> None:
        gp.validate_url(None, "reference")
        gp.validate_url("https://github.com/Akhilreddy-GIT/CareerAI", "repo_url")
        for bad in ["https://github.com/YOUR_USERNAME/repo", "https://github.com/PUT_REPO", "http://github.com/a/b"]:
            with self.assertRaises(ValueError):
                gp.validate_url(bad, "repo_url")

    def test_project_cards_render_full_text_without_ellipsis(self) -> None:
        cfg = json.loads((ROOT / "config" / "projects.json").read_text(encoding="utf-8"))
        for p in cfg["featured"]:
            svg = gp.build_card(p, gs.THEMES["dark"], "dark")
            self.assertNotIn("…", svg)
            self.assertIn(p["name"], svg)
            self.assertIn("Inspect code", svg)


class IdempotencyTests(unittest.TestCase):
    @staticmethod
    def hashes() -> dict[str, str]:
        files = sorted((ROOT / "assets").rglob("*.svg")) + [ROOT / "README.md"]
        return {str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}

    def test_static_and_project_generators_are_idempotent(self) -> None:
        gs.main()
        gp.main()
        before = self.hashes()
        gs.main()
        gp.main()
        self.assertEqual(before, self.hashes())


if __name__ == "__main__":
    unittest.main()
