"""GitHub data for the README: the public contribution calendar, the profile and its repositories.

Two rules keep the numbers honest (see README history, December 2026, for what happens without them):

* One source. The public calendar is what visitors see on the profile, private work included. The
  GraphQL API answers with whatever its token may see, which was a quietly smaller number. If the
  calendar cannot be read the build fails and the last good artwork stays up.
* A refresh does not count as work. The workflow commits under Rahul's name, by choice, so every
  refresh is a contribution on his calendar. The headline total includes them, as GitHub's does;
  `bot_commits` counts them per day, and a day is only built on when it holds more than that.
"""

from __future__ import annotations

import json
import re
import subprocess
import urllib.parse
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

API = "https://api.github.com"
CALENDAR = "https://github.com/users/{}/contributions"
AGENT = {"User-Agent": "rah-rah-mitra-readme-generator"}
# The refresh workflow's commit message. Changing it there without changing it here puts refreshes in the town.
BOT_SUBJECT = "chore(readme): refresh generated profile assets"


class _Calendar(HTMLParser):
    """Day cells carry a date and an id; the count is in the <tool-tip> that points at the id."""

    def __init__(self) -> None:
        super().__init__()
        self.dates: dict[str, str] = {}
        self.days: dict[str, int] = {}
        self.tip: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if tag == "td" and a.get("data-date") and a.get("id"):
            self.dates[a["id"]] = a["data-date"]
        elif tag == "tool-tip":
            self.tip = self.dates.get(a.get("for") or "")

    def handle_data(self, data: str) -> None:
        match = re.match(r"\s*(No|[\d,]+) contributions? on ", data)
        if self.tip and match:
            self.days[self.tip] = 0 if match[1] == "No" else int(match[1].replace(",", ""))

    def handle_endtag(self, tag: str) -> None:
        if tag == "tool-tip":
            self.tip = None


def parse_calendar(markup: str) -> dict[str, int]:
    """ISO date -> contributions. Raises if any day has no count, so a markup change cannot pass as zeros."""
    parser = _Calendar()
    parser.feed(markup)
    missing = set(parser.dates.values()) - set(parser.days)
    if len(parser.days) < 2 or missing:
        raise ValueError(f"contribution calendar not understood: {len(parser.days)} days read, {len(missing)} without a count")
    return dict(sorted(parser.days.items()))


def fetch_calendar(username: str) -> dict[str, int]:
    return parse_calendar(_get(CALENDAR.format(urllib.parse.quote(username))).decode("utf-8"))


def bot_commits(repo: Path) -> Counter[str]:
    """Refresh commits credited to a person, per day, in the time zone they were authored in (as GitHub counts them)."""
    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, encoding="utf-8").stdout

    if git("rev-parse", "--is-shallow-repository").strip() == "true":
        raise RuntimeError("bot_commits needs the full history: check out with fetch-depth: 0")
    log = (line.split("\t", 2) for line in git("log", "--date=short", "--format=%ad%x09%ae%x09%s").splitlines())
    return Counter(day for day, email, subject in log if subject == BOT_SUBJECT and "[bot]" not in email)


def worked_days(calendar: dict[str, int], bot: Counter[str]) -> dict[str, int]:
    """Contributions above each day's own threshold: what the bot alone put on the calendar that day."""
    return {day: max(0, count - bot[day]) for day, count in calendar.items()}


def fetch_profile(username: str, token: str | None = None) -> dict[str, Any]:
    """Followers, and counts over public, non-fork repositories other than the profile README itself."""
    user = urllib.parse.quote(username)
    repos: list[dict[str, Any]] = []
    while len(repos) % 100 == 0:
        page = json.loads(_get(f"{API}/users/{user}/repos?type=owner&per_page=100&page={len(repos) // 100 + 1}", token))
        repos += page
        if not page:
            break
    own = [r for r in repos if not r["fork"] and r["name"].casefold() != username.casefold()]
    return {
        "followers": json.loads(_get(f"{API}/users/{user}", token))["followers"],
        "repos": len(own),
        "stars": sum(r["stargazers_count"] for r in own),
    }


def _get(url: str, token: str | None = None) -> bytes:
    headers = AGENT | ({"Authorization": f"Bearer {token}"} if token else {})
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return response.read()
