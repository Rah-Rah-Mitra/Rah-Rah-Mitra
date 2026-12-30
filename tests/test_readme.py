from __future__ import annotations

import math
import os
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import build  # noqa: E402
import github_profile_data as github  # noqa: E402
import lettering  # noqa: E402
import world  # noqa: E402

PROFILE = {"followers": 6, "repos": 18, "stars": 2}


def year(count) -> dict[str, int]:
    start = date(2025, 12, 28)
    return {(start + timedelta(i)).isoformat(): count(i) for i in range(368)}


def cell(row: int, day: str, tip: str) -> str:
    ident = f"contribution-day-component-{row}-1"
    return f'<td data-ix="1" data-date="{day}" id="{ident}" data-level="1"></td><tool-tip for="{ident}">{tip}</tool-tip>'


class Data(unittest.TestCase):
    def test_reads_counts_from_the_calendar(self) -> None:
        markup = cell(1, "2026-04-20", "1,234 contributions on April 20th.") + cell(2, "2026-04-21", "No contributions on April 21st.") + cell(3, "2026-04-22", "1 contribution on April 22nd.")
        self.assertEqual(github.parse_calendar(markup), {"2026-04-20": 1234, "2026-04-21": 0, "2026-04-22": 1})

    def test_unreadable_calendar_fails_instead_of_showing_zeros(self) -> None:
        for markup in ("<html></html>", cell(1, "2026-04-20", "5 contributions on April 20th.") + cell(2, "2026-04-21", "Five on April 21st.")):
            with self.assertRaises(ValueError):
                github.parse_calendar(markup)

    def test_a_day_counts_only_above_what_the_bot_put_there(self) -> None:
        self.assertEqual(github.worked_days({"a": 44, "b": 50, "c": 3}, Counter(a=44, b=44)), {"a": 0, "b": 6, "c": 3})

    def test_only_refreshes_credited_to_a_person_are_bot_commits(self) -> None:
        with tempfile.TemporaryDirectory() as repo:
            def commit(email: str, subject: str) -> None:
                env = os.environ | {"GIT_AUTHOR_DATE": "2026-08-15T23:30:00+0000", "GIT_AUTHOR_NAME": "x", "GIT_AUTHOR_EMAIL": email, "GIT_COMMITTER_NAME": "x", "GIT_COMMITTER_EMAIL": "x@x"}
                subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", subject], cwd=repo, env=env, check=True)

            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            commit("1+me@users.noreply.github.com", github.BOT_SUBJECT)
            commit("41898282+github-actions[bot]@users.noreply.github.com", github.BOT_SUBJECT)
            commit("1+me@users.noreply.github.com", "feat: real work")
            self.assertEqual(github.bot_commits(Path(repo)), Counter({"2026-08-15": 1}))


    def test_the_workflow_commits_as_rahul_with_the_message_the_build_looks_for(self) -> None:
        workflow = (build.ROOT / ".github/workflows/update-readme-stats.yml").read_text(encoding="utf-8")
        self.assertIn(f"git commit -m '{github.BOT_SUBJECT}'", workflow)
        self.assertIn("115509410+Rah-Rah-Mitra@users.noreply.github.com", workflow)
        self.assertNotIn("[bot]", workflow)


class Artwork(unittest.TestCase):
    def test_every_date_has_its_own_plot(self) -> None:
        days = [date(2024, 1, 1) + timedelta(i) for i in range(366)]
        self.assertEqual(len({world.plot(d.month, d.day - 1) for d in days}), 366)

    def test_same_input_same_bytes(self) -> None:
        days = year(lambda i: i * 7 % 23)
        self.assertEqual(build.render(days, days, PROFILE), build.render(days, days, PROFILE))

    def test_quiet_and_frantic_years_still_make_light_self_contained_svg(self) -> None:
        for days in (year(lambda i: 0), year(lambda i: 500)):
            files = build.render(days, days, PROFILE)
            for path in filter(lambda p: p.endswith(".svg"), files):
                svg = files[path]
                ET.fromstring(svg)
                self.assertNotRegex(svg, r"<script|<foreignObject|<animate|(href|src)=\"http|url\(http|nan")
                self.assertLess(len(svg), 900_000, path)
            self.assertIn(f"{sum(days.values()):,} contributions", files["README.md"])
            self.assertIn('href="https://rahul-mitra.com"', files["README.md"])
            self.assertNotIn("vercel", "".join(files.values()).lower())
            for path in re.findall(r'src="([^?"]+)', files["README.md"]):
                self.assertIn(path, files)

    def test_links_keep_their_length_and_impossible_linkages_are_refused(self) -> None:
        for side in (-1, 1):
            joint = lettering.meet((0, 0), 95, (96, 7), 80, side)
            self.assertAlmostEqual(math.dist((0, 0), joint), 95)
            self.assertAlmostEqual(math.dist((96, 7), joint), 80)
        with self.assertRaises(ValueError):
            lettering.meet((0, 0), 10, (96, 0), 10, 1)

    def test_every_letter_moves_and_returns_to_its_start(self) -> None:
        name = [make("x") for make in lettering.NAME if make]
        self.assertEqual("".join(g.__doc__[0] if g.__doc__ else "" for g in filter(None, lettering.NAME)), "RAHULMITRA")
        for letter in name:  # Letter.move asserts that each motion closes
            self.assertGreaterEqual(letter.count, 1)
            self.assertIn("infinite", letter.css)

    def test_a_record_day_does_not_shrink_the_town(self) -> None:
        self.assertEqual([world.storeys(n) for n in (1, 9, 40, 92, 131, 9999)], [2, 4, 8, 12, 15, 16])


if __name__ == "__main__":
    unittest.main()
