"""Respectful Advent of Code HTTP client, HTML parser, and state manager."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from . import MAX_DAYS, YEAR

AOC_TZ = ZoneInfo("America/New_York")
BASE_URL = "https://adventofcode.com"
REPO_ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = REPO_ROOT / ".cache" / f"year{YEAR}"
PROGRESS_PATH = REPO_ROOT / "progress.json"

_LAST_REQUEST_TS: float = 0.0
_MIN_REQUEST_INTERVAL_SEC = 2.0


def load_env(env_path: Path | None = None) -> dict[str, str]:
    """Load key=value pairs from .env without overriding existing environment variables."""
    path = env_path or (REPO_ROOT / ".env")
    values: dict[str, str] = {}
    if path.exists():
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            values[key] = val
    for k, v in values.items():
        os.environ.setdefault(k, v)
    return values


def get_session() -> str:
    load_env()
    session = os.environ.get("AOC_SESSION", "").strip()
    if not session:
        raise RuntimeError(
            "AOC_SESSION is not set. Add it to .env or export AOC_SESSION in your environment."
        )
    return session


def get_user_agent() -> str:
    load_env()
    return os.environ.get(
        "AOC_USER_AGENT",
        "github.com/rawatson/aoc20262 by reidawatson@gmail.com",
    ).strip()


def now_et() -> dt.datetime:
    return dt.datetime.now(tz=AOC_TZ)


def unlocked_days(reference: dt.datetime | None = None, max_days: int = MAX_DAYS) -> list[int]:
    """Return the list of AoC 2026 days currently unlocked based on Eastern Time."""
    current = reference or now_et()
    if current.year < YEAR or (current.year == YEAR and current.month < 12):
        return []
    if current.year > YEAR:
        return list(range(1, max_days + 1))
    return list(range(1, min(current.day, max_days) + 1))


def day_cache_dir(day: int) -> Path:
    d = CACHE_DIR / f"day{day:02d}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _polite_sleep() -> None:
    global _LAST_REQUEST_TS
    elapsed = time.monotonic() - _LAST_REQUEST_TS
    if _LAST_REQUEST_TS > 0 and elapsed < _MIN_REQUEST_INTERVAL_SEC:
        time.sleep(_MIN_REQUEST_INTERVAL_SEC - elapsed)
    _LAST_REQUEST_TS = time.monotonic()


def _http_request(url: str, data: dict[str, str] | None = None) -> str:
    _polite_sleep()
    session = get_session()
    headers = {
        "Cookie": f"session={session}",
        "User-Agent": get_user_agent(),
    }
    encoded: bytes | None = None
    if data is not None:
        encoded = urllib.parse.urlencode(data).encode("utf-8")
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=encoded, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        if exc.code == 400 or exc.code == 401:
            raise RuntimeError(
                f"AoC returned HTTP {exc.code} for {url}. Check that AOC_SESSION is valid."
            ) from exc
        if exc.code == 404:
            raise RuntimeError(
                f"AoC returned HTTP 404 for {url}. This puzzle may not be unlocked yet."
            ) from exc
        raise RuntimeError(f"AoC HTTP {exc.code} for {url}: {body[:300]}") from exc


class _ArticleMarkdownParser(HTMLParser):
    """Minimal, lossless HTML-to-Markdown converter for AoC puzzle articles."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._in_pre = False
        self._in_code = False
        self._in_em = False
        self._list_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "h2":
            self.parts.append("\n## ")
        elif tag == "p":
            self.parts.append("\n\n")
        elif tag == "pre":
            self._in_pre = True
            self.parts.append("\n\n```\n")
        elif tag == "code":
            self._in_code = True
            if not self._in_pre:
                self.parts.append("`")
        elif tag == "em":
            self._in_em = True
            if not self._in_pre:
                self.parts.append("**")
        elif tag == "ul":
            self._list_depth += 1
            self.parts.append("\n")
        elif tag == "li":
            indent = "  " * max(0, self._list_depth - 1)
            self.parts.append(f"\n{indent}- ")
        elif tag == "br":
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag == "h2":
            self.parts.append("\n")
        elif tag == "pre":
            if self.parts and not self.parts[-1].endswith("\n"):
                self.parts.append("\n")
            self.parts.append("```\n")
            self._in_pre = False
        elif tag == "code":
            if not self._in_pre:
                self.parts.append("`")
            self._in_code = False
        elif tag == "em":
            if not self._in_pre:
                self.parts.append("**")
            self._in_em = False
        elif tag == "ul":
            self._list_depth = max(0, self._list_depth - 1)
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._in_pre:
            self.parts.append(data)
        else:
            self.parts.append(data)

    def render(self) -> str:
        text = "".join(self.parts)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip() + "\n"


def html_fragment_to_markdown(fragment: str) -> str:
    parser = _ArticleMarkdownParser()
    parser.feed(fragment)
    parser.close()
    return parser.render()


@dataclass
class ParsedDayPage:
    title: str
    articles_md: list[str]
    solved_answers: list[str]
    form_level: int | None
    form_hidden_answer: str | None
    logged_in: bool
    both_complete: bool = False


def parse_day_page(page_html: str) -> ParsedDayPage:
    """Parse puzzle articles, title, verified answers, and active submission form."""
    logged_in = 'href="/2026/auth/login"' not in page_html and "To play, please identify yourself" not in page_html

    articles = re.findall(
        r'<article class="day-desc">(.*?)</article>',
        page_html,
        flags=re.DOTALL,
    )
    articles_md = [html_fragment_to_markdown(a) for a in articles]

    title = ""
    if articles:
        m_title = re.search(r"<h2>---\s*Day\s+\d+:\s*(.*?)\s*---</h2>", articles[0], flags=re.DOTALL)
        if m_title:
            title = html.unescape(m_title.group(1)).strip()

    # Extract already-accepted answers
    solved_answers = [
        html.unescape(ans).strip()
        for ans in re.findall(
            r"Your puzzle answer was <code>(.*?)</code>",
            page_html,
            flags=re.DOTALL,
        )
    ]

    # Inspect active answer form (handles normal text input AND Day 12 finale button-only form)
    form_level: int | None = None
    form_hidden_answer: str | None = None
    m_form = re.search(
        r'<form method="post" action="\d+/answer">(.*?)</form>',
        page_html,
        flags=re.DOTALL,
    )
    if not m_form:
        m_form = re.search(
            r'<form method="post" action="/\d+/day/\d+/answer">(.*?)</form>',
            page_html,
            flags=re.DOTALL,
        )
    if m_form:
        form_html = m_form.group(1)
        m_lvl = re.search(r'name="level"\s+value="(\d+)"', form_html)
        if m_lvl:
            form_level = int(m_lvl.group(1))
        m_hid = re.search(r'<input[^>]*type="hidden"[^>]*name="answer"[^>]*value="([^"]*)"', form_html)
        if m_hid:
            form_hidden_answer = html.unescape(m_hid.group(1))

    both_complete = 'class="day-success"' in page_html or "Both parts of this puzzle are complete" in page_html

    return ParsedDayPage(
        title=title,
        articles_md=articles_md,
        solved_answers=solved_answers,
        form_level=form_level,
        form_hidden_answer=form_hidden_answer,
        logged_in=logged_in,
        both_complete=both_complete,
    )


def load_day_state(day: int) -> dict[str, Any]:
    path = day_cache_dir(day) / "state.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "year": YEAR,
        "day": day,
        "title": "",
        "part1": {
            "solved": False,
            "answer": None,
            "wrong_answers": [],
            "too_low": None,
            "too_high": None,
            "runtime_ms": None,
            "solved_at": None,
        },
        "part2": {
            "solved": False,
            "answer": None,
            "wrong_answers": [],
            "too_low": None,
            "too_high": None,
            "runtime_ms": None,
            "solved_at": None,
        },
        "last_submit_at": 0.0,
    }


def save_day_state(day: int, state: dict[str, Any]) -> None:
    path = day_cache_dir(day) / "state.json"
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    sync_progress_from_state(day, state)


def load_progress() -> dict[str, Any]:
    if PROGRESS_PATH.exists():
        return json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    return {
        "year": YEAR,
        "max_days": MAX_DAYS,
        "days": {},
    }


def save_progress(progress: dict[str, Any]) -> None:
    PROGRESS_PATH.write_text(json.dumps(progress, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def sync_progress_from_state(day: int, state: dict[str, Any]) -> None:
    progress = load_progress()
    key = f"{day:02d}"
    existing = progress.setdefault("days", {}).get(key, {})
    p1 = state["part1"]
    p2 = state["part2"]
    progress["days"][key] = {
        "day": day,
        "title": state.get("title") or existing.get("title", ""),
        "part1_solved": bool(p1.get("solved")),
        "part2_solved": bool(p2.get("solved")),
        "part1_ms": p1.get("runtime_ms") if p1.get("runtime_ms") is not None else existing.get("part1_ms"),
        "part2_ms": p2.get("runtime_ms") if p2.get("runtime_ms") is not None else existing.get("part2_ms"),
        "part1_solved_at": p1.get("solved_at") or existing.get("part1_solved_at"),
        "part2_solved_at": p2.get("solved_at") or existing.get("part2_solved_at"),
    }
    # Keep days sorted numerically
    progress["days"] = dict(sorted(progress["days"].items(), key=lambda kv: int(kv[0])))
    save_progress(progress)


def fetch_input(day: int, force: bool = False) -> Path:
    """Download and cache the personal puzzle input for a given day."""
    input_path = day_cache_dir(day) / "input.txt"
    if input_path.exists() and not force:
        return input_path
    url = f"{BASE_URL}/{YEAR}/day/{day}/input"
    content = _http_request(url)
    input_path.write_text(content, encoding="utf-8")
    return input_path


def fetch_day_page(day: int, refresh: bool = False) -> ParsedDayPage:
    """Download (or load cached) puzzle HTML, write local puzzle.md, and update state."""
    cdir = day_cache_dir(day)
    html_path = cdir / "page.html"
    md_path = cdir / "puzzle.md"

    if html_path.exists() and not refresh:
        page_html = html_path.read_text(encoding="utf-8")
    else:
        url = f"{BASE_URL}/{YEAR}/day/{day}"
        page_html = _http_request(url)
        html_path.write_text(page_html, encoding="utf-8")

    parsed = parse_day_page(page_html)
    if not parsed.logged_in:
        raise RuntimeError(
            "Advent of Code session appears unauthenticated (login prompt detected). "
            "Update AOC_SESSION in .env."
        )

    md_text = "\n---\n\n".join(parsed.articles_md)
    md_path.write_text(md_text, encoding="utf-8")

    state = load_day_state(day)
    if parsed.title:
        state["title"] = parsed.title

    now_iso = dt.datetime.now(dt.timezone.utc).isoformat()
    if len(parsed.solved_answers) >= 1:
        state["part1"]["solved"] = True
        state["part1"]["answer"] = parsed.solved_answers[0]
        state["part1"]["solved_at"] = state["part1"]["solved_at"] or now_iso
    if len(parsed.solved_answers) >= 2 or parsed.both_complete:
        state["part2"]["solved"] = True
        if len(parsed.solved_answers) >= 2:
            state["part2"]["answer"] = parsed.solved_answers[1]
        elif state["part2"]["answer"] is None:
            state["part2"]["answer"] = "★"
        state["part2"]["solved_at"] = state["part2"]["solved_at"] or now_iso

    save_day_state(day, state)
    return parsed


def _parse_wait_seconds(text: str) -> int | None:
    m_ms = re.search(r"You have (\d+)m\s+(\d+)s left to wait", text)
    if m_ms:
        return int(m_ms.group(1)) * 60 + int(m_ms.group(2))
    m_s = re.search(r"You have (\d+)s left to wait", text)
    if m_s:
        return int(m_s.group(1))
    m_min = re.search(r"wait (\d+|one|five|ten) minute", text, flags=re.IGNORECASE)
    if m_min:
        word = m_min.group(1).lower()
        mapping = {"one": 1, "five": 5, "ten": 10}
        mins = mapping.get(word) or int(word)
        return mins * 60
    return None


@dataclass
class SubmitResult:
    status: str  # CORRECT | ALREADY_SOLVED | WRONG | RATE_LIMITED | BLOCKED_DUPLICATE | BLOCKED_BOUNDS | UNKNOWN
    message: str
    wait_seconds: int | None = None
    hint: str | None = None  # "too_high" | "too_low" | None


def submit_answer(day: int, part: int, answer: str | int, wait_on_rate_limit: bool = False) -> SubmitResult:
    """Validate and submit an answer to Advent of Code with local safety checks."""
    if part not in (1, 2):
        raise ValueError("part must be 1 or 2")

    ans_str = str(answer).strip()
    if not ans_str:
        raise ValueError("Cannot submit an empty answer")

    state = load_day_state(day)
    pkey = f"part{part}"
    pstate = state[pkey]

    if pstate.get("solved"):
        return SubmitResult(
            status="ALREADY_SOLVED",
            message=f"Day {day} Part {part} is already solved (accepted answer: {pstate.get('answer')}).",
        )

    if ans_str in pstate.get("wrong_answers", []):
        return SubmitResult(
            status="BLOCKED_DUPLICATE",
            message=f"Blocked duplicate submission: '{ans_str}' was already rejected for Day {day} Part {part}.",
        )

    # Numeric bounds guard
    try:
        num = int(ans_str)
    except ValueError:
        num = None

    if num is not None:
        too_low = pstate.get("too_low")
        too_high = pstate.get("too_high")
        if too_low is not None and num <= too_low:
            return SubmitResult(
                status="BLOCKED_BOUNDS",
                message=f"Blocked submission: {num} <= known too-low bound ({too_low}).",
            )
        if too_high is not None and num >= too_high:
            return SubmitResult(
                status="BLOCKED_BOUNDS",
                message=f"Blocked submission: {num} >= known too-high bound ({too_high}).",
            )

    url = f"{BASE_URL}/{YEAR}/day/{day}/answer"
    resp_html = _http_request(url, data={"level": str(part), "answer": ans_str})
    state["last_submit_at"] = time.time()

    m_article = re.search(r"<article>(.*?)</article>", resp_html, flags=re.DOTALL)
    raw_msg = html_fragment_to_markdown(m_article.group(1)).strip() if m_article else resp_html[:500]
    lower = raw_msg.lower()

    if "that's the right answer" in lower or "you've finished every puzzle" in lower or "congratulations!" in lower:
        pstate["solved"] = True
        pstate["answer"] = ans_str
        pstate["solved_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
        save_day_state(day, state)
        # Refresh page so Part 2 unlocks immediately
        try:
            fetch_day_page(day, refresh=True)
        except Exception:
            pass
        return SubmitResult(status="CORRECT", message=raw_msg)

    if "did you already complete it" in lower or "you don't seem to be solving the right level" in lower:
        try:
            fetch_day_page(day, refresh=True)
        except Exception:
            pass
        refreshed = load_day_state(day)[pkey]
        return SubmitResult(
            status="ALREADY_SOLVED",
            message=f"{raw_msg} (cached answer: {refreshed.get('answer')})",
        )

    if "you gave an answer too recently" in lower:
        wait_sec = _parse_wait_seconds(raw_msg)
        save_day_state(day, state)
        if wait_on_rate_limit and wait_sec is not None and wait_sec <= 300:
            time.sleep(wait_sec + 2)
            return submit_answer(day, part, ans_str, wait_on_rate_limit=False)
        return SubmitResult(status="RATE_LIMITED", message=raw_msg, wait_seconds=wait_sec)

    if "that's not the right answer" in lower:
        if ans_str not in pstate["wrong_answers"]:
            pstate["wrong_answers"].append(ans_str)
        hint: str | None = None
        if "too high" in lower:
            hint = "too_high"
            if num is not None:
                prev = pstate.get("too_high")
                pstate["too_high"] = min(prev, num) if prev is not None else num
        elif "too low" in lower:
            hint = "too_low"
            if num is not None:
                prev = pstate.get("too_low")
                pstate["too_low"] = max(prev, num) if prev is not None else num
        wait_sec = _parse_wait_seconds(raw_msg)
        save_day_state(day, state)
        return SubmitResult(status="WRONG", message=raw_msg, wait_seconds=wait_sec, hint=hint)

    save_day_state(day, state)
    return SubmitResult(status="UNKNOWN", message=raw_msg)
