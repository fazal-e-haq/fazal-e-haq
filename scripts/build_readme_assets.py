"""
Builds Fazal-e-Haq's GitHub Profile README SVG suite in his signature
Pencil-Sketch / Brutalist Sketchbook theme (#FDF0D5 paper, #1A1A1A charcoal ink,
hard offset sticker shadows, wobbly multi-pass pencil outlines, Patrick Hand font),
modeled 1-to-1 after the ZazaGdev bento + numbered 6-month contribution board.

Uses exact measured glyph advance metrics for Patrick Hand so text spacing,
highlights, pills, numbers, and columns never collide or clip.

Usage:
    python scripts/build_readme_assets.py
"""

from __future__ import annotations

import base64
import json
import math
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from html.parser import HTMLParser

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
OUT_DIR = os.path.join(ROOT_DIR, "assets", "readme")
FONT_PATH = os.path.join(SCRIPT_DIR, "patrick-hand.woff2")
STATE_PATH = os.path.join(SCRIPT_DIR, "state.json")

USERNAME = os.environ.get("GITHUB_USERNAME", "fazal-e-haq")
SINCE_YEAR = 2025

# ─── Design System Tokens (Fazal-Portfolio Pencil-Sketch + Sticker Studio) ──
PAPER = "#FDF0D5"         # Signature warm yellowish sketchbook paper
CARD = "#FFFDF7"          # Crisp ivory sketch card sheet
PAPER_DEEP = "#F5E2BC"    # Warm kraft parchment
CELL_EMPTY = "#F2E4C6"    # Quiet recessed paper cell for 0-contribution days

INK = "#1A1A1A"           # Primary charcoal ink & hard brutalist shadow
INK_SEC = "#3D3A33"       # Secondary charcoal body ink
INK_MUTED = "#6B6356"     # Muted caption / axis ink
INK_ZERO = "#9C917F"      # Quiet 0-count ink inside empty cells

# Harmonious muted sketchbook watercolor washes (>8.5:1 contrast with INK)
WASH_CORAL = "#F7CFC0"    # Highlight name box, tilted sticker, stars pill
WASH_BLUE = "#D5E5F7"     # Calendar card, LinkedIn badge, Flutter chip
WASH_SAGE = "#D6ECD8"     # Current streak flame card, Dart/Flutter pill
WASH_AMBER = "#F8E2B8"    # Longest streak trophy card, CopyFlutter badge
WASH_PLUM = "#E5DAF5"     # All-time chart card, Instagram badge
WASH_TEAL = "#CEEAE8"     # Public repos folder pill

# 5-level botanical ink greens for the numbered 6-month contribution heatmap
HEAT_LEVELS = [
    CELL_EMPTY,  # 0: 0 contributions
    "#D4ECCF",   # 1: light sage wash
    "#9BD896",   # 2: medium botanical green
    "#53B457",   # 3: rich leaf green
    "#23762E",   # 4: deep forest ink (white text)
]

FONT = "'Patrick Hand', 'Segoe Print', 'Bradley Hand', Chilanka, cursive, sans-serif"
MONO_FONT = "ui-monospace, SFMono-Regular, 'Cascadia Mono', Consolas, monospace"

# Exact measured glyph advance widths (% of font-size) for Patrick Hand in Chromium
GLYPH_ADV: dict[str, float] = {
    "0": 50.0, "1": 50.0, "2": 50.0, "3": 50.0, "4": 50.0,
    "5": 50.0, "6": 50.0, "7": 50.0, "8": 50.0, "9": 50.0,
    "A": 72.22, "B": 66.69, "C": 72.22, "D": 72.22, "E": 66.69,
    "F": 61.08, "G": 77.78, "H": 77.78, "I": 38.91, "J": 50.0,
    "K": 77.78, "L": 66.69, "M": 94.38, "N": 72.22, "O": 77.78,
    "P": 61.08, "Q": 77.78, "R": 72.22, "S": 55.61, "T": 66.69,
    "U": 72.22, "V": 72.22, "W": 100.0, "X": 72.22, "Y": 72.22, "Z": 66.69,
    "a": 50.0, "b": 55.61, "c": 44.38, "d": 55.61, "e": 44.38,
    "f": 33.3, "g": 50.0, "h": 55.61, "i": 27.78, "j": 33.3,
    "k": 55.61, "l": 27.78, "m": 83.3, "n": 55.61, "o": 50.0,
    "p": 55.61, "q": 55.61, "r": 44.38, "s": 38.91, "t": 33.3,
    "u": 55.61, "v": 50.0, "w": 72.22, "x": 50.0, "y": 50.0, "z": 44.38,
    " ": 25.0, "&": 83.3, "·": 33.34, ".": 25.0, ",": 25.0, ":": 33.3,
    "-": 33.3, "/": 27.78, "'": 27.78, "@": 93.02, "↗": 73.19, "+": 56.98,
    "(": 33.3, ")": 33.3, "<": 55.0, ">": 55.0,
}


def text_width(s: str, size: float, spacing: float = 0.2, bold_scale: float = 1.10) -> float:
    if not s:
        return 0.0
    # Digits in faux-bold 800/900 render ~62% of font-size in Chromium
    adv_sum = sum((62.0 if ch.isdigit() else GLYPH_ADV.get(ch, 58.0)) for ch in s)
    base = adv_sum * (size / 100.0) * bold_scale
    return base + max(0, len(s) - 1) * spacing


def pill_width(s: str, size: float, h_pad: float = 18.0, spacing: float = 0.2) -> int:
    return int(math.ceil(text_width(s, size, spacing) + h_pad * 2))


def _font_face_css() -> str:
    if not os.path.exists(FONT_PATH):
        return ""
    with open(FONT_PATH, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return (
        "@font-face {"
        "font-family: 'Patrick Hand';"
        "font-style: normal;"
        "font-weight: 400;"
        f"src: url('data:font/woff2;base64,{b64}') format('woff2');"
        "}"
    )


FONT_CSS = _font_face_css()


# ─── Pure-CSS Animations (100% Working inside GitHub <img> SVGs) ─────────────
BASE_ANIM_CSS = """
  .draw {
    stroke-dasharray: var(--len, 3600);
    stroke-dashoffset: var(--len, 3600);
    animation: sketchDraw var(--dur, 1.15s) cubic-bezier(.22, 1, .36, 1) var(--delay, 0s) forwards;
  }
  .float-slow {
    animation: logoFloat 4.0s ease-in-out infinite;
  }
  .float-soft {
    animation: floatSoft 3.6s ease-in-out var(--delay, 0s) infinite;
  }
  .bento-float {
    animation: bentoFloat 4.2s ease-in-out var(--delay, 0s) infinite;
  }
  .pencil-write {
    animation: pencilWrite 2.7s ease-in-out infinite;
  }
  .wave-drift {
    animation: waveDrift 2.8s linear infinite;
  }
  .sticker-wiggle {
    animation: stickerWiggle 4.0s ease-in-out infinite;
  }
  .spark-twinkle {
    animation: sparkTwinkle 3.0s ease-in-out var(--delay, 0s) infinite;
  }
  .flame-flicker {
    animation: flameFlicker 2.2s ease-in-out infinite;
  }
  .trophy-gleam {
    animation: trophyGleam 3.2s ease-in-out infinite;
  }
  .star-pulse {
    animation: starPulse 2.8s ease-in-out infinite;
  }
  .bar-pulse {
    animation: barPulse 2.6s ease-in-out var(--delay, 0s) infinite;
  }
  .cell-glow {
    animation: cellGlow 3.6s ease-in-out var(--delay, 0s) infinite;
  }
  .today-pulse {
    animation: todayPulse 2.2s ease-in-out infinite;
  }
  .arrow-nudge {
    animation: arrowNudge 2.8s ease-in-out var(--delay, 0s) infinite;
  }
  .icon-bob {
    animation: iconBob 3.0s ease-in-out var(--delay, 0s) infinite;
  }
  .snip-top {
    animation: snipTop 2.9s ease-in-out infinite;
  }
  .snip-bot {
    animation: snipBot 2.9s ease-in-out infinite;
  }
  .stitch-run {
    stroke-dasharray: 5 5;
    animation: stitchRun 1.7s linear infinite;
  }
  .ledger-write {
    stroke-dasharray: 28;
    stroke-dashoffset: 28;
    animation: ledgerWrite 3.4s ease-in-out var(--delay, 0s) infinite;
  }
  .card-back {
    animation: cardBack 3.2s ease-in-out infinite;
  }
  .card-front {
    animation: cardFront 3.2s ease-in-out infinite;
  }
  .dot-pulse {
    animation: dotPulse 3.2s ease-in-out var(--delay, 0s) infinite;
  }
  .dot-ring {
    animation: dotRing 3.2s ease-out var(--delay, 0s) infinite;
  }

  @keyframes sketchDraw {
    to { stroke-dashoffset: 0; }
  }
  @keyframes logoFloat {
    0%, 100% { transform: translateY(0px) rotate(0deg); }
    50%      { transform: translateY(-4px) rotate(-1.5deg); }
  }
  @keyframes floatSoft {
    0%, 100% { transform: translateY(0px); }
    50%      { transform: translateY(-2.5px); }
  }
  @keyframes bentoFloat {
    0%, 100% { transform: translateY(0px); }
    50%      { transform: translateY(-3px); }
  }
  @keyframes pencilWrite {
    0%, 100% { transform: translate(0px, 0px) rotate(18deg); }
    25%      { transform: translate(4px, -2.5px) rotate(22deg); }
    55%      { transform: translate(7px, 1px) rotate(14deg); }
    80%      { transform: translate(2.5px, -1.5px) rotate(20deg); }
  }
  @keyframes waveDrift {
    from { transform: translateX(0px); }
    to   { transform: translateX(-24px); }
  }
  @keyframes stickerWiggle {
    0%, 100% { transform: rotate(4.2deg) translateY(0px); }
    50%      { transform: rotate(2.2deg) translateY(-3px); }
  }
  @keyframes sparkTwinkle {
    0%, 100% { opacity: 0.28; transform: scale(0.82) rotate(0deg); }
    50%      { opacity: 0.95; transform: scale(1.18) rotate(15deg); }
  }
  @keyframes flameFlicker {
    0%, 100% { transform: scale(1) rotate(0deg); }
    35%      { transform: scale(1.10, 1.14) rotate(-4deg); }
    70%      { transform: scale(0.95, 1.06) rotate(4deg); }
  }
  @keyframes trophyGleam {
    0%, 100% { transform: rotate(0deg) scale(1); }
    50%      { transform: rotate(5deg) scale(1.07); }
  }
  @keyframes starPulse {
    0%, 100% { transform: scale(1) rotate(0deg); }
    50%      { transform: scale(1.14) rotate(8deg); }
  }
  @keyframes barPulse {
    0%, 100% { opacity: 0.78; transform: scaleY(1); }
    50%      { opacity: 1; transform: scaleY(1.12); }
  }
  @keyframes cellGlow {
    0%, 100% { opacity: 1; }
    50%      { opacity: 0.78; }
  }
  @keyframes todayPulse {
    0%, 100% { stroke-width: 2.2; opacity: 1; }
    50%      { stroke-width: 3.1; opacity: 0.75; }
  }
  @keyframes arrowNudge {
    0%, 48%, 100% { transform: translate(0px, 0px); }
    68%           { transform: translate(3.2px, -3.2px); }
    84%           { transform: translate(0px, 0px); }
  }
  @keyframes iconBob {
    0%, 100% { transform: translateY(0px); }
    50%      { transform: translateY(-1.8px); }
  }
  @keyframes snipTop {
    0%, 34%, 100% { transform: rotate(0deg); }
    50%           { transform: rotate(-14deg); }
    62%           { transform: rotate(2deg); }
    75%           { transform: rotate(-10deg); }
    88%           { transform: rotate(0deg); }
  }
  @keyframes snipBot {
    0%, 34%, 100% { transform: rotate(0deg); }
    50%           { transform: rotate(14deg); }
    62%           { transform: rotate(-2deg); }
    75%           { transform: rotate(10deg); }
    88%           { transform: rotate(0deg); }
  }
  @keyframes stitchRun {
    from { stroke-dashoffset: 20; }
    to   { stroke-dashoffset: 0; }
  }
  @keyframes ledgerWrite {
    0%        { stroke-dashoffset: 28; opacity: 0.38; }
    35%, 78%  { stroke-dashoffset: 0; opacity: 1; }
    92%, 100% { stroke-dashoffset: 28; opacity: 0.38; }
  }
  @keyframes cardBack {
    0%, 100% { transform: translate(0px, 0px); }
    50%      { transform: translate(-2.6px, -2.6px); }
  }
  @keyframes cardFront {
    0%, 100% { transform: translate(0px, 0px); }
    50%      { transform: translate(2.6px, 2.6px); }
  }
  @keyframes dotPulse {
    0%, 60%, 100% { transform: scale(1); opacity: 0.50; }
    30%           { transform: scale(1.38); opacity: 1; }
  }
  @keyframes dotRing {
    0%        { transform: scale(0.9); opacity: 0; }
    22%       { transform: scale(1.3); opacity: 0.60; }
    58%, 100% { transform: scale(2.4); opacity: 0; }
  }
"""


# ─── Live GitHub Data Fetching + Resilient Caching ───────────────────────────
class _CalendarParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.cells: list[tuple[str, str | None]] = []
        self.tips: dict[str, str] = {}
        self._tip_for: str | None = None
        self._tip_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if tag == "td" and a.get("data-date"):
            self.cells.append((a["data-date"] or "", a.get("id")))
        elif tag == "tool-tip" and a.get("for"):
            self._tip_for, self._tip_buf = a["for"], []

    def handle_data(self, data: str) -> None:
        if self._tip_for is not None:
            self._tip_buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "tool-tip" and self._tip_for is not None:
            self.tips[self._tip_for] = " ".join("".join(self._tip_buf).split())
            self._tip_for = None


def _http_json(url: str, token: str = "", method: str = "GET", body: bytes | None = None, timeout: int = 20) -> dict | list:
    headers = {
        "User-Agent": "fazal-e-haq-profile-builder",
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_calendar_graphql(username: str, token: str, today: date) -> dict[str, int] | None:
    if not token:
        return None
    days: dict[str, int] = {}
    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    try:
        for yr in range(SINCE_YEAR, today.year + 1):
            payload = json.dumps({
                "query": query,
                "variables": {
                    "login": username,
                    "from": f"{yr}-01-01T00:00:00Z",
                    "to": f"{yr}-12-31T23:59:59Z",
                },
            }).encode("utf-8")
            res = _http_json("https://api.github.com/graphql", token=token, method="POST", body=payload, timeout=20)
            weeks = (
                res.get("data", {})
                .get("user", {})
                .get("contributionsCollection", {})
                .get("contributionCalendar", {})
                .get("weeks", [])
            )
            if not weeks:
                return None
            for w in weeks:
                for d in w.get("contributionDays", []):
                    if d["date"] <= today.isoformat():
                        days[d["date"]] = int(d["contributionCount"])
        return days if days else None
    except Exception as e:
        print(f"  [info] GraphQL calendar unavailable ({e}); trying public sources...")
        return None


def _fetch_calendar_html(username: str, today: date) -> dict[str, int] | None:
    days: dict[str, int] = {}
    try:
        for yr in range(SINCE_YEAR, today.year + 1):
            url = f"https://github.com/users/{username}/contributions?from={yr}-01-01&to={yr}-12-31"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                html = resp.read().decode("utf-8", "ignore")
            p = _CalendarParser()
            p.feed(html)
            if not p.cells:
                return None
            for d_str, cid in p.cells:
                if d_str > today.isoformat():
                    continue
                tip = p.tips.get(cid or "", "")
                m = re.match(r"(No|[\d,]+)\s+contributions?\s+on", tip)
                cnt = 0 if (not m or m.group(1) == "No") else int(m.group(1).replace(",", ""))
                days[d_str] = cnt
        return days if days else None
    except Exception as e:
        print(f"  [info] Public HTML calendar unavailable ({e}); using cached/REST timeline...")
        return None


def _fetch_calendar_rest_commits(username: str, token: str, repos: list[dict], today: date) -> dict[str, int]:
    days: dict[str, int] = {}
    d_cur = date(SINCE_YEAR, 1, 1)
    while d_cur <= today:
        days[d_cur.isoformat()] = 0
        d_cur += timedelta(days=1)

    for r in repos:
        created = (r.get("created_at") or "")[:10]
        if created in days:
            days[created] += 1

    seen_shas: set[str] = set()
    for order in ("desc", "asc"):
        for page in range(1, 6):
            url = (
                f"https://api.github.com/search/commits?"
                f"q=author:{urllib.parse.quote(username)}&sort=author-date&order={order}&per_page=100&page={page}"
            )
            try:
                res = _http_json(url, token=token, timeout=20)
                items = res.get("items", []) if isinstance(res, dict) else []
                if not items:
                    break
                for item in items:
                    sha = item.get("sha", "")
                    if sha in seen_shas:
                        continue
                    seen_shas.add(sha)
                    dt_str = (
                        item.get("commit", {}).get("committer", {}).get("date")
                        or item.get("commit", {}).get("author", {}).get("date")
                        or ""
                    )[:10]
                    if dt_str in days:
                        days[dt_str] += 1
                if len(items) < 100:
                    break
                time.sleep(0.2)
            except Exception:
                break
    return days


def compute_streaks(days: dict[str, int], today: date) -> tuple[dict, dict, str | None]:
    sorted_items = [(d, c) for d, c in sorted(days.items()) if d <= today.isoformat()]
    best_len, best_start, best_end = 0, "", ""
    run_len, run_start = 0, ""
    prev_d: date | None = None
    last_active: str | None = None

    for d_str, cnt in sorted_items:
        d_obj = date.fromisoformat(d_str)
        if cnt > 0:
            last_active = d_str
            if prev_d and (d_obj - prev_d).days == 1 and run_len > 0:
                run_len += 1
            else:
                run_len = 1
                run_start = d_str
            if run_len >= best_len:
                best_len, best_start, best_end = run_len, run_start, d_str
        else:
            run_len = 0
        prev_d = d_obj

    cur_len, cur_start = 0, ""
    idx = len(sorted_items) - 1
    if idx >= 0 and sorted_items[idx][1] == 0:
        idx -= 1
    if idx >= 0 and sorted_items[idx][1] > 0:
        end_idx = idx
        while (
            idx > 0
            and sorted_items[idx - 1][1] > 0
            and (date.fromisoformat(sorted_items[idx][0]) - date.fromisoformat(sorted_items[idx - 1][0])).days == 1
        ):
            idx -= 1
        cur_len = end_idx - idx + 1
        cur_start = sorted_items[idx][0]

    return (
        {"days": cur_len, "start": cur_start},
        {"days": best_len, "start": best_start, "end": best_end},
        last_active,
    )


def fetch_github_data() -> dict:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    today = datetime.now(timezone.utc).astimezone().date()
    saved = {}
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                saved = json.load(f)
        except Exception:
            saved = {}

    # Fast reuse if state.json was already generated today and no GITHUB_TOKEN upgrade is present
    if not token and saved.get("today") == today.isoformat() and saved.get("days"):
        return saved

    try:
        user = _http_json(f"https://api.github.com/users/{USERNAME}", token=token)
        repos = _http_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated", token=token)
        assert isinstance(user, dict) and isinstance(repos, list)
        own_repos = [r for r in repos if not r.get("fork")]
        public_repos = int(user.get("public_repos") or len(own_repos))
        stars = sum(int(r.get("stargazers_count", 0)) for r in own_repos)
        dart_repos = sum(1 for r in own_repos if r.get("language") == "Dart")
        downloads = 0
        for r in own_repos:
            if r.get("has_downloads"):
                try:
                    rels = _http_json(f"https://api.github.com/repos/{USERNAME}/{r['name']}/releases", token=token)
                    if isinstance(rels, list):
                        for rel in rels:
                            for asset in rel.get("assets", []):
                                downloads += int(asset.get("download_count", 0))
                except Exception:
                    pass
    except Exception as e:
        print(f"  [warn] User/repo API fallback to saved state: {e}")
        own_repos = []
        public_repos = saved.get("public_repos", 25)
        stars = saved.get("stars", 10)
        dart_repos = saved.get("dart_repos", 18)
        downloads = saved.get("downloads", 0)

    cal_source = "graphql"
    days = _fetch_calendar_graphql(USERNAME, token, today)
    if days is None:
        cal_source = "html"
        days = _fetch_calendar_html(USERNAME, today)
    if days is None:
        if own_repos:
            cal_source = "rest_commits"
            days = _fetch_calendar_rest_commits(USERNAME, token, own_repos, today)
            old_days = saved.get("days", {})
            for k, v in old_days.items():
                if k <= today.isoformat() and int(v) > days.get(k, 0):
                    days[k] = int(v)
        elif saved.get("days"):
            cal_source = "cached"
            days = saved["days"]
        else:
            days = {today.isoformat(): 0}

    full_days: dict[str, int] = {}
    d_iter = date(SINCE_YEAR, 1, 1)
    while d_iter <= today:
        iso = d_iter.isoformat()
        full_days[iso] = int(days.get(iso, 0))
        d_iter += timedelta(days=1)

    cur_streak, best_streak, last_active = compute_streaks(full_days, today)
    one_yr_ago = (today - timedelta(days=364)).isoformat()
    last_year_total = sum(v for k, v in full_days.items() if k >= one_yr_ago)
    all_time_total = sum(full_days.values())
    active_days = sum(1 for v in full_days.values() if v > 0)

    data = {
        "username": USERNAME,
        "today": today.isoformat(),
        "since_year": SINCE_YEAR,
        "source": cal_source,
        "public_repos": public_repos,
        "dart_repos": dart_repos or 18,
        "stars": stars,
        "downloads": downloads,
        "active_days": active_days,
        "last_year": last_year_total,
        "all_time": all_time_total,
        "current_streak": cur_streak,
        "longest_streak": best_streak,
        "last_active": last_active,
        "days": full_days,
    }

    with open(STATE_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2)
    return data


# ─── Hand-Drawn Sketch Geometry Primitives ───────────────────────────────────
def _noise(step: int, seed: int) -> float:
    return (
        math.sin(step * 2.39996 + seed * 1.61803) * 0.65
        + math.cos(step * 4.12345 - seed * 0.87654) * 0.35
    )


def _line_noise(step: int, seed: int) -> float:
    return (
        math.sin(step * 2.51 + seed * 1.37) * 0.60
        + math.cos(step * 3.93 - seed * 0.91) * 0.40
    )


def wobbly_rect_path(
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    r: float = 16.0,
    seed: int = 1,
    amp: float = 1.6,
    inset: float = 0.8,
) -> str:
    max_r = max(0.0, min(w, h) * 0.45)
    rad = max(0.0, min(r, max_r))
    left, top = x + inset, y + inset
    right, bottom = x + w - inset, y + h - inset
    step = 1
    cmds: list[str] = []

    def edge(x0: float, y0: float, x1: float, y1: float, nx: float, ny: float) -> tuple[float, float]:
        nonlocal step
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        segs = max(2, min(14, round(length / 34.0)))
        px, py = x0, y0
        for i in range(1, segs + 1):
            t = i / segs
            tm = (i - 0.5) / segs
            e_env = math.sin(t * math.pi)
            m_env = math.sin(tm * math.pi)
            off_e = _noise(step, seed) * (0.35 if i == segs else 1.0) * amp * (0.35 + 0.65 * e_env)
            step += 1
            off_c = _noise(step, seed) * amp * (0.45 + 0.70 * m_env)
            step += 1
            tx = x0 + dx * t + nx * off_e
            ty = y0 + dy * t + ny * off_e
            cx = (px + tx) * 0.5 + nx * off_c
            cy = (py + ty) * 0.5 + ny * off_c
            cmds.append(f"Q {cx:.2f} {cy:.2f} {tx:.2f} {ty:.2f}")
            px, py = tx, ty
        return px, py

    sx = left + rad + _noise(step, seed) * (amp * 0.35); step += 1
    sy = top + _noise(step, seed) * (amp * 0.45); step += 1
    cmds.append(f"M {sx:.2f} {sy:.2f}")

    edge(sx, sy, right - rad, top, 0.0, -1.0)
    tr_cx = right + _noise(step, seed) * (amp * 0.7); step += 1
    tr_cy = top + _noise(step, seed) * (amp * 0.7); step += 1
    tr_ex = right + _noise(step, seed) * (amp * 0.45); step += 1
    tr_ey = top + rad + _noise(step, seed) * (amp * 0.35); step += 1
    cmds.append(f"Q {tr_cx:.2f} {tr_cy:.2f} {tr_ex:.2f} {tr_ey:.2f}")

    edge(tr_ex, tr_ey, right, bottom - rad, 1.0, 0.0)
    br_cx = right + _noise(step, seed) * (amp * 0.7); step += 1
    br_cy = bottom + _noise(step, seed) * (amp * 0.7); step += 1
    br_ex = right - rad + _noise(step, seed) * (amp * 0.35); step += 1
    br_ey = bottom + _noise(step, seed) * (amp * 0.45); step += 1
    cmds.append(f"Q {br_cx:.2f} {br_cy:.2f} {br_ex:.2f} {br_ey:.2f}")

    edge(br_ex, br_ey, left + rad, bottom, 0.0, 1.0)
    bl_cx = left + _noise(step, seed) * (amp * 0.7); step += 1
    bl_cy = bottom + _noise(step, seed) * (amp * 0.7); step += 1
    bl_ex = left + _noise(step, seed) * (amp * 0.45); step += 1
    bl_ey = bottom - rad + _noise(step, seed) * (amp * 0.35); step += 1
    cmds.append(f"Q {bl_cx:.2f} {bl_cy:.2f} {bl_ex:.2f} {bl_ey:.2f}")

    edge(bl_ex, bl_ey, left, top + rad, -1.0, 0.0)
    tl_cx = left + _noise(step, seed) * (amp * 0.7); step += 1
    tl_cy = top + _noise(step, seed) * (amp * 0.7); step += 1
    cmds.append(f"Q {tl_cx:.2f} {tl_cy:.2f} {sx + amp * 1.2:.2f} {sy:.2f}")
    return " ".join(cmds)


def zigzag_fill_path(x: float, y: float, w: float, h: float, seed: int, spacing: float = 11.5) -> str:
    slant = h * 0.52
    total_span = w + slant + spacing * 2
    strokes = max(4, min(85, math.ceil(total_span / spacing)))
    down = True
    step = 1
    cmds: list[str] = []
    for i in range(strokes):
        bx = x - slant + i * spacing
        tx = bx + slant + _noise(step, seed) * 1.8; step += 1
        ty = y - 2.0 + _noise(step, seed) * 1.5; step += 1
        ex_b = bx + _noise(step, seed) * 1.8; step += 1
        ey_b = y + h + 2.0 + _noise(step, seed) * 1.5; step += 1
        sx, sy = (tx, ty) if down else (ex_b, ey_b)
        ex, ey = (ex_b, ey_b) if down else (tx, ty)
        cx = (sx + ex) * 0.5 + _noise(step, seed) * 2.4; step += 1
        cy = (sy + ey) * 0.5 + _noise(step, seed) * 1.8; step += 1
        cmds.append(f"{'M' if i == 0 else 'L'} {sx:.2f} {sy:.2f}")
        cmds.append(f"Q {cx:.2f} {cy:.2f} {ex:.2f} {ey:.2f}")
        down = not down
    return " ".join(cmds)


def sketch_sticker(
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fill: str = CARD,
    r: float = 16.0,
    wobble: float = 1.4,
    seed: int = 1,
    sw: float = 2.1,
    shadow: float = 4.0,
    rot: float = 0.0,
    hatch: float = 0.14,
    animate_draw: bool = False,
    draw_dur: float = 1.1,
    draw_delay: float = 0.0,
    close_group: bool = True,
) -> str:
    out = ""
    if abs(rot) > 0.01:
        out += f'  <g transform="rotate({rot:.2f} {x + w / 2:.1f} {y + h / 2:.1f})">\n'
    else:
        out += "  <g>\n"

    if shadow > 0.1:
        ps = wobbly_rect_path(x + shadow, y + shadow, w, h, r=r, seed=seed + 11, amp=wobble * 0.85, inset=0.8)
        out += f'    <path d="{ps}" fill="{INK}"/>\n'

    p1 = wobbly_rect_path(x, y, w, h, r=r, seed=seed, amp=wobble, inset=0.8)
    p2 = wobbly_rect_path(x, y, w, h, r=r, seed=seed + 37, amp=wobble * 1.35, inset=1.9)
    out += f'    <path d="{p1}" fill="{fill}"/>\n'

    if hatch > 0.01:
        cid = f"hz_{seed}_{int(abs(x))}_{int(abs(y))}"
        zz = zigzag_fill_path(x, y, w, h, seed + 23, spacing=12.0)
        out += f'    <defs><clipPath id="{cid}"><path d="{p1}"/></clipPath></defs>\n'
        out += (
            f'    <g clip-path="url(#{cid})">'
            f'<path d="{zz}" fill="none" stroke="{INK}" stroke-opacity="{0.075 * hatch / 0.14:.3f}" '
            f'stroke-width="2.0" stroke-linecap="round"/></g>\n'
        )

    out += (
        f'    <path d="{p2}" fill="none" stroke="{INK}" stroke-opacity="0.30" '
        f'stroke-width="{sw * 0.62:.2f}" stroke-linecap="round" stroke-linejoin="round"/>\n'
    )
    perim = math.ceil(2.0 * (w + h) * 1.08)
    draw_attr = (
        f' class="draw" style="--len:{perim};--dur:{draw_dur:.2f}s;--delay:{draw_delay:.2f}s"'
        if animate_draw
        else ""
    )
    out += (
        f'    <path d="{p1}" fill="none" stroke="{INK}" stroke-opacity="0.94" '
        f'stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round"{draw_attr}/>\n'
    )
    if close_group:
        out += "  </g>\n"
    return out


def sketch_board_bg(w: int, h: int, seed: int = 3) -> str:
    pad = 6
    bw, bh = w - pad * 2, h - pad * 2
    p1 = wobbly_rect_path(pad, pad, bw, bh, r=22, seed=seed, amp=1.8, inset=0.8)
    p2 = wobbly_rect_path(pad, pad, bw, bh, r=22, seed=seed + 41, amp=2.3, inset=2.0)
    pid = f"dots_{seed}_{w}_{h}"
    cid = f"bclip_{seed}_{w}_{h}"
    perim = math.ceil(2.0 * (bw + bh) * 1.08)
    return (
        f'  <defs>\n'
        f'    <pattern id="{pid}" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="12" cy="12" r="1.25" fill="{INK}" opacity="0.105"/></pattern>\n'
        f'    <clipPath id="{cid}"><path d="{p1}"/></clipPath>\n'
        f'  </defs>\n'
        f'  <path d="{p1}" fill="{PAPER}"/>\n'
        f'  <rect x="{pad}" y="{pad}" width="{bw}" height="{bh}" fill="url(#{pid})" clip-path="url(#{cid})"/>\n'
        f'  <path d="{p2}" fill="none" stroke="{INK}" stroke-opacity="0.32" stroke-width="1.4" stroke-linecap="round"/>\n'
        f'  <path d="{p1}" fill="none" stroke="{INK}" stroke-opacity="0.92" stroke-width="2.3" '
        f'stroke-linecap="round" stroke-linejoin="round" class="draw" style="--len:{perim};--dur:1.25s;--delay:0s"/>\n'
    )


def sketch_line(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    sw: float = 1.8,
    wobble: float = 1.3,
    seed: int = 7,
    opacity: float = 0.80,
    path_cls: str = "",
    delay: float = 0.0,
) -> str:
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    if length <= 0:
        return ""
    nx, ny = -dy / length, dx / length
    segs = max(3, min(14, round(length / 30.0)))

    def _pass(pseed: int, amp: float, shift: float) -> str:
        px = x0 + nx * (shift + _line_noise(0, pseed) * amp * 0.4)
        py = y0 + ny * (shift + _line_noise(0, pseed) * amp * 0.4)
        cmds = [f"M {px:.2f} {py:.2f}"]
        for i in range(1, segs + 1):
            t = i / segs
            oe = _line_noise(i * 2, pseed) * amp
            oc = _line_noise(i * 2 + 1, pseed) * amp
            tx = x0 + dx * t + nx * (shift + oe)
            ty = y0 + dy * t + ny * (shift + oe)
            cx = (px + tx) * 0.5 + nx * oc
            cy = (py + ty) * 0.5 + ny * oc
            cmds.append(f"Q {cx:.2f} {cy:.2f} {tx:.2f} {ty:.2f}")
            px, py = tx, ty
        return " ".join(cmds)

    d_sec = _pass(seed + 19, wobble * 1.25, 1.0)
    d_pri = _pass(seed, wobble, 0.0)
    cls_attr = f' class="{path_cls}" style="--delay:{delay:.2f}s"' if path_cls else ""
    return (
        f'  <path d="{d_sec}" fill="none" stroke="{INK}" stroke-opacity="{opacity * 0.32:.2f}" stroke-width="{sw * 0.65:.2f}" stroke-linecap="round"/>\n'
        f'  <path d="{d_pri}" fill="none" stroke="{INK}" stroke-opacity="{opacity:.2f}" stroke-width="{sw:.2f}" stroke-linecap="round"{cls_attr}/>\n'
    )


def txt(
    x: float,
    y: float,
    s: str,
    *,
    size: float = 18,
    fill: str = INK,
    weight: int | str = 700,
    anchor: str = "start",
    spacing: float = 0.2,
    mono: bool = False,
) -> str:
    ff = MONO_FONT if mono else FONT
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'  <text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}" '
        f'font-weight="{weight}" font-family="{ff}" text-anchor="{anchor}"{sp}>{escape(s)}</text>\n'
    )


def fmt(n: int) -> str:
    return f"{n:,}"


def short_date(iso: str) -> str:
    if not iso:
        return ""
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b')}"


def long_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


def svg_open(w: int, h: int, label: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">\n'
        f"  <style>{FONT_CSS}\n{BASE_ANIM_CSS}</style>\n"
    )


# ─── 1. HERO CARD (960 x 264 — Spacious Zaza Layout in Fazal's Theme) ────────
def _draw_monogram_f(x: float, y: float, size: float) -> str:
    p_shad = wobbly_rect_path(x + 7.5, y + 7.5, size, size, r=24, seed=11, amp=1.4)
    p_acc = wobbly_rect_path(x + 3.8, y + 3.8, size, size, r=24, seed=17, amp=1.4)
    out = f'  <path d="{p_shad}" fill="{INK}"/>\n'
    out += f'  <path d="{p_acc}" fill="{WASH_CORAL}" stroke="{INK}" stroke-width="1.8"/>\n'
    out += f'  <g transform="translate({x + size / 2:.1f}, {y + size / 2:.1f})"><g class="float-slow">\n'
    out += sketch_sticker(-size / 2, -size / 2, size, size, fill=CARD, r=24, wobble=1.4, seed=5, sw=2.3, shadow=0, hatch=0.12)
    f_path = "M -23 -30 L 25 -30 L 20 -15 L -7 -15 L -7 -4 L 17 -4 L 13 10 L -7 10 L -7 31 L -23 31 Z"
    out += f'    <path d="{f_path}" transform="translate(2.8, 2.8)" fill="{WASH_AMBER}"/>\n'
    out += f'    <path d="{f_path}" fill="{INK}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>\n'
    # Twinkling 4-point sketch stars beside the monogram
    out += f'    <g transform="translate({-size / 2 - 11:.1f}, {-size / 2 + 8:.1f})"><path class="spark-twinkle" style="--delay:0s" d="M 0 -5.5 L 1.4 -1.4 L 5.5 0 L 1.4 1.4 L 0 5.5 L -1.4 1.4 L -5.5 0 L -1.4 -1.4 Z" fill="{WASH_AMBER}" stroke="{INK}" stroke-width="1.2"/></g>\n'
    out += f'    <g transform="translate({size / 2 + 10:.1f}, {-size / 2 + 16:.1f})"><path class="spark-twinkle" style="--delay:1.4s" d="M 0 -4.5 L 1.1 -1.1 L 4.5 0 L 1.1 1.1 L 0 4.5 L -1.1 1.1 L -4.5 0 L -1.1 -1.1 Z" fill="{WASH_CORAL}" stroke="{INK}" stroke-width="1.2"/></g>\n'
    out += "  </g></g>\n"
    return out


def _draw_pencil_nib(x: float, y: float) -> str:
    return (
        f'  <g transform="translate({x:.1f}, {y:.1f})"><g class="pencil-write">\n'
        f'    <path d="M -4.8 -25 L 4.8 -25 L 4.8 -7.5 L -4.8 -7.5 Z" fill="{WASH_AMBER}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>\n'
        f'    <line x1="-1.6" y1="-25" x2="-1.6" y2="-7.5" stroke="{INK}" stroke-opacity="0.45" stroke-width="1"/>\n'
        f'    <line x1="1.6" y1="-25" x2="1.6" y2="-7.5" stroke="{INK}" stroke-opacity="0.45" stroke-width="1"/>\n'
        f'    <path d="M -4.8 -7.5 L 4.8 -7.5 L 0 5 Z" fill="{PAPER_DEEP}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>\n'
        f'    <path d="M -2.1 0 L 2.1 0 L 0 5 Z" fill="{INK}"/>\n'
        f'  </g></g>\n'
    )


def render_hero() -> str:
    W, H = 960, 264
    s = svg_open(W, H, "Hi, I'm Fazal — Flutter Developer building and shipping mobile & web apps.")
    s += sketch_board_bg(W, H, seed=3)

    # Left: 3-layer 'F' monogram sticker with generous margin
    s += _draw_monogram_f(44, 52, 112)

    # Headline: "Hi, I'm [Fazal]" with exact measured spacing
    x0 = 190
    greet = "Hi, I'm"
    greet_size = 56
    greet_w = text_width(greet, greet_size, spacing=0.5)
    s += txt(x0, 108, greet, size=greet_size, fill=INK, weight=900, spacing=0.5)

    name_str = "Fazal"
    name_w = text_width(name_str, greet_size, spacing=0.6)
    hx = x0 + greet_w + 18
    hw = int(math.ceil(name_w + 34))
    hy, hh = 56, 66
    s += sketch_sticker(hx, hy, hw, hh, fill=WASH_CORAL, r=14, wobble=1.4, seed=29, sw=2.1, shadow=4.0, rot=-1.4, hatch=0.18)
    s += txt(hx + hw / 2, 108, name_str, size=greet_size, fill=INK, weight=900, anchor="middle", spacing=0.6)
    s += _draw_pencil_nib(hx + hw + 22, 102)

    # Clean 1-line Flutter Developer subtitle + animated wavy underline under "Flutter Developer"
    sub = "Flutter Developer building & shipping mobile and web apps."
    s += txt(x0, 155, sub, size=22, fill=INK_SEC, weight=700, spacing=0.2)

    fw = int(text_width("Flutter Developer", 22, spacing=0.2))
    wy = 164
    s += f'  <defs><clipPath id="hero_wave"><rect x="{x0}" y="{wy - 5}" width="{fw}" height="10"/></clipPath></defs>\n'
    wpts = " ".join(f"{'M' if i == 0 else 'L'} {x0 + i * 6} {wy + math.sin(i * math.pi / 2) * 2.0:.2f}" for i in range(42))
    s += f'  <g clip-path="url(#hero_wave)"><path class="wave-drift" d="{wpts}" fill="none" stroke="{INK}" stroke-opacity="0.58" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>\n'

    # Row of 4 spacious domain chips
    chips = [
        ("Flutter & Dart", WASH_BLUE),
        ("Cross-Platform Apps", WASH_AMBER),
        ("UI Libraries", WASH_PLUM),
        ("Offline-First", WASH_CORAL),
    ]
    cx = x0
    for i, (label, tint) in enumerate(chips):
        cw = pill_width(label, 16.5, h_pad=16, spacing=0.2)
        s += f'  <g class="float-soft" style="--delay:{i * 0.45:.2f}s">\n'
        s += sketch_sticker(cx, 182, cw, 36, fill=tint, r=11, wobble=1.1, seed=41 + i * 7, sw=1.8, shadow=3.0, hatch=0.10)
        s += txt(cx + cw / 2, 206, label, size=16.5, fill=INK, weight=800, anchor="middle", spacing=0.2)
        s += "  </g>\n"
        cx += cw + 14

    # Top-Right tilted sticker badge ("Portfolio ↗")
    b_txt = "Portfolio"
    bw = pill_width(b_txt, 19.5, h_pad=26, spacing=0.3) + 14
    bh = 44
    bx, by = W - bw - 34, 32
    s += f'  <g transform="translate({bx + bw / 2:.1f}, {by + bh / 2:.1f})"><g class="sticker-wiggle">\n'
    s += sketch_sticker(-bw / 2, -bh / 2, bw, bh, fill=WASH_CORAL, r=12, wobble=1.2, seed=77, sw=2.0, shadow=3.8, hatch=0.15)
    s += txt(-9, 7, b_txt, size=19.5, fill=INK, weight=900, anchor="middle", spacing=0.3)
    ax, ay = bw / 2 - 22, 0
    s += f'    <g class="arrow-nudge"><path d="M {ax - 4.5:.1f} {ay + 4.5:.1f} L {ax + 4.5:.1f} {ay - 4.5:.1f} M {ax - 1.5:.1f} {ay - 4.5:.1f} L {ax + 4.5:.1f} {ay - 4.5:.1f} L {ax + 4.5:.1f} {ay + 1.5:.1f}" fill="none" stroke="{INK}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></g>\n'
    s += "  </g></g>\n"

    return s + "</svg>\n"


# ─── 2. SOCIAL PILL BADGES (4 Spacious Single-Row Clickable Stickers) ────────
def render_social_badge(label: str, handle: str, fill: str, icon_kind: str, seed: int, delay: float) -> str:
    label_w = text_width(label, 18.5, spacing=0.2)
    handle_w = text_width(handle, 16.0, spacing=0.2) if handle else 0
    w = int(math.ceil(18 + 28 + label_w + (12 + handle_w if handle else 0) + 20))
    h = 48
    s = svg_open(w, h, f"{label} {handle}".strip())
    s += sketch_sticker(2, 3, w - 8, h - 9, fill=fill, r=12, wobble=1.1, seed=seed, sw=1.9, shadow=3.5, hatch=0.12)

    ix, iy = 16, 13
    s += f'  <g class="icon-bob" style="--delay:{delay:.2f}s">\n'
    if icon_kind == "globe":
        s += f'    <circle cx="{ix + 9}" cy="{iy + 9}" r="8.8" fill="{CARD}" stroke="{INK}" stroke-width="1.7"/>\n'
        s += f'    <ellipse cx="{ix + 9}" cy="{iy + 9}" rx="4.2" ry="8.8" fill="none" stroke="{INK}" stroke-width="1.3"/>\n'
        s += f'    <line x1="{ix + 0.5}" y1="{iy + 9}" x2="{ix + 17.5}" y2="{iy + 9}" stroke="{INK}" stroke-width="1.3"/>\n'
    elif icon_kind == "code":
        s += f'    <rect x="{ix}" y="{iy + 1}" width="21" height="16" rx="4.5" fill="{CARD}" stroke="{INK}" stroke-width="1.7"/>\n'
        s += txt(ix + 10.5, iy + 13, "</>", size=11, fill=INK, weight=900, anchor="middle", spacing=0)
    elif icon_kind == "linkedin":
        s += f'    <rect x="{ix + 1}" y="{iy + 0.5}" width="17.5" height="17.5" rx="4.5" fill="{CARD}" stroke="{INK}" stroke-width="1.7"/>\n'
        s += txt(ix + 9.8, iy + 14.5, "in", size=13.5, fill=INK, weight=900, anchor="middle", spacing=0)
    elif icon_kind == "instagram":
        s += f'    <rect x="{ix + 1}" y="{iy + 0.5}" width="17.5" height="17.5" rx="5" fill="{CARD}" stroke="{INK}" stroke-width="1.7"/>\n'
        s += f'    <circle cx="{ix + 9.8}" cy="{iy + 9.2}" r="4" fill="none" stroke="{INK}" stroke-width="1.5"/>\n'
        s += f'    <circle cx="{ix + 14.5}" cy="{iy + 4.5}" r="1.1" fill="{INK}"/>\n'
    s += "  </g>\n"

    tx = ix + 28
    s += txt(tx, 28.5, label, size=18.5, fill=INK, weight=900, spacing=0.2)
    if handle:
        s += txt(tx + label_w + 12, 28.0, handle, size=16.0, fill=INK_SEC, weight=700, spacing=0.2)

    return s + "</svg>\n"


# ─── 3. "On GitHub" BENTO STATS BOARD (960 x 368 — Spacious 4+3 Layout) ──────
def _draw_stat_icon(kind: str, x: float, y: float, size: float = 30, accent: str = WASH_CORAL) -> str:
    k = size / 24.0
    out = f'  <g transform="translate({x:.1f}, {y:.1f}) scale({k:.3f})" stroke="{INK}" stroke-width="{1.9 / k:.2f}" stroke-linecap="round" stroke-linejoin="round">\n'
    if kind == "calendar":
        out += f'    <rect x="3" y="5" width="18" height="16" rx="2.5" fill="{CARD}"/>\n'
        out += f'    <rect x="3" y="5" width="18" height="5" rx="2" fill="{accent}"/>\n'
        out += '    <path d="M3 10H21M8 3V7M16 3V7" fill="none"/>\n'
    elif kind == "flame":
        out += f'    <g transform="translate(12, 14)"><g class="flame-flicker"><path transform="translate(-12, -14)" d="M12 2.5C12.5 7 18 9 18 14.5A6 6 0 0 1 6 14.5C6 11.5 8 10 9 8C10 10 11 10.5 12 9.5C12.5 7 12 4.5 12 2.5Z" fill="{WASH_CORAL}"/></g></g>\n'
    elif kind == "trophy":
        out += f'    <g transform="translate(12, 12)"><g class="trophy-gleam"><g transform="translate(-12, -12)"><path d="M7 4H17V10A5 5 0 0 1 7 10Z" fill="{WASH_CORAL}"/><path d="M7 6H4V8A3 3 0 0 0 7 11M17 6H20V8A3 3 0 0 1 17 11M12 15V19M8 20.5H16" fill="none"/></g></g></g>\n'
    elif kind == "chart":
        out += f'    <g transform="translate(6, 20)"><g class="bar-pulse" style="--delay:0s"><path transform="translate(-6, -20)" d="M4 20V12H8V20Z" fill="{WASH_BLUE}"/></g></g>\n'
        out += f'    <g transform="translate(12, 20)"><g class="bar-pulse" style="--delay:0.4s"><path transform="translate(-12, -20)" d="M10 20V5H14V20Z" fill="{WASH_CORAL}"/></g></g>\n'
        out += f'    <g transform="translate(18, 20)"><g class="bar-pulse" style="--delay:0.8s"><path transform="translate(-18, -20)" d="M16 20V9H20V20Z" fill="{WASH_AMBER}"/></g></g>\n'
    elif kind == "folder":
        out += f'    <path d="M3 7A2 2 0 0 1 5 5H9L11 7.5H19A2 2 0 0 1 21 9.5V18A2 2 0 0 1 19 20H5A2 2 0 0 1 3 18Z" fill="{WASH_AMBER}"/>\n'
    elif kind == "star":
        out += f'    <g transform="translate(12, 12)"><g class="star-pulse"><path transform="translate(-12, -12)" d="M12 3L14.7 8.6L20.8 9.5L16.4 13.8L17.4 19.9L12 17L6.6 19.9L7.6 13.8L3.2 9.5L9.3 8.6Z" fill="{WASH_AMBER}"/></g></g>\n'
    elif kind == "bolt":
        out += f'    <path d="M13 2L4.5 13.5H11.5L10.5 22L19.5 10.5H12.5L13 2Z" fill="{WASH_AMBER}"/>\n'
    elif kind == "download":
        out += f'    <path d="M10 3H14V9H18L12 16L6 9H10Z" fill="{WASH_AMBER}"/>\n'
        out += f'    <path d="M4 18.5H20V21H4Z" fill="{CARD}"/>\n'
    out += "  </g>\n"
    return out


def render_github_board(data: dict) -> str:
    W, H = 960, 368
    cur = data["current_streak"]
    best = data["longest_streak"]

    if cur["days"] > 0 and cur.get("start"):
        cur_val = f"{cur['days']} day{'s' if cur['days'] != 1 else ''}"
        cur_lines = ["current streak,", f"since {short_date(cur['start'])}"]
    else:
        cur_val = f"{data['active_days']} days"
        cur_lines = ["active coding days,", f"since Oct {data['since_year']}"]

    best_val = f"{best['days']} day{'s' if best['days'] != 1 else ''}"

    top_cards = [
        (fmt(data["last_year"]), ["contributions in", "the last year"], WASH_BLUE, "calendar", -1.2),
        (cur_val, cur_lines, WASH_SAGE, "flame", 1.0),
        (best_val, ["longest streak", "ever"], WASH_AMBER, "trophy", -0.9),
        (fmt(data["all_time"]), ["contributions", f"since {data['since_year']}"], WASH_PLUM, "chart", 1.1),
    ]

    if data["downloads"] > 0:
        third_pill = (fmt(data["downloads"]), "release downloads", WASH_SAGE, "download")
    else:
        third_pill = (fmt(data.get("dart_repos", 18)), "Dart & Flutter repos", WASH_SAGE, "bolt")

    bot_pills = [
        (fmt(data["public_repos"]), "public repos", WASH_TEAL, "folder", 268, -0.7),
        (fmt(data["stars"]), "stars earned", WASH_CORAL, "star", 268, 0.6),
        (third_pill[0], third_pill[1], third_pill[2], third_pill[3], 312, -0.7),
    ]

    alt = (
        f"On GitHub: {fmt(data['last_year'])} contributions in the last year, "
        f"longest streak {best_val}, {fmt(data['all_time'])} contributions since {data['since_year']}, "
        f"{data['public_repos']} public repos, {data['stars']} stars earned."
    )
    s = svg_open(W, H, alt)
    s += sketch_board_bg(W, H, seed=13)

    # Header row with exact measured dot placement
    s += txt(36, 56, "On GitHub", size=36, fill=INK, weight=900, spacing=0.4)
    date_str = f"redrawn every night · {long_date(data['today'])}"
    dw = text_width(date_str, 17, spacing=0.2, bold_scale=1.08)
    dot_x = W - 36 - dw - 25
    s += (
        f'  <g transform="translate({dot_x:.1f}, 49.5)">'
        f'<circle class="dot-ring" cx="0" cy="0" r="5" fill="none" stroke="#23762E" stroke-width="1.3"/>'
        f'<circle class="dot-pulse" cx="0" cy="0" r="4.2" fill="#23762E" stroke="{INK}" stroke-width="1.1"/>'
        f'</g>\n'
    )
    s += txt(W - 36, 55, date_str, size=17, fill=INK_MUTED, weight=700, anchor="end", spacing=0.2)

    # 4 Spacious Tilted Bento Sticker Counters (width=206, gap=21.3 -> 4*206 + 3*21.3 = 888)
    for i, (val, lines, tint, ic, rot) in enumerate(top_cards):
        x = 36 + i * 227.3
        y, cw, ch = 82, 206, 148
        s += f'  <g class="bento-float" style="--delay:{i * 0.7:.2f}s">\n'
        s += sketch_sticker(x, y, cw, ch, fill=tint, r=18, wobble=1.4, seed=21 + i * 9, sw=2.1, shadow=4.2, rot=rot, hatch=0.15, close_group=False)
        s += _draw_stat_icon(ic, x + cw - 44, y + 13, 29)
        v_size = 40
        while v_size > 31 and text_width(val, v_size, 0.3) > cw - 36:
            v_size -= 1
        s += txt(x + 18, y + 76, val, size=v_size, fill=INK, weight=900, spacing=0.3)
        for li, line in enumerate(lines):
            s += txt(x + 18, y + 104 + li * 21, line, size=17, fill=INK_SEC, weight=700, spacing=0.2)
        s += "  </g>\n  </g>\n"

    # 3 Spacious Bottom Sticker Pills (268 + 20 + 268 + 20 + 312 = 888)
    px_positions = [36, 324, 612]
    for j, (val, label, tint, ic, pw, rot) in enumerate(bot_pills):
        px, py, ph = px_positions[j], 256, 72
        s += f'  <g class="float-soft" style="--delay:{j * 0.6:.2f}s">\n'
        s += sketch_sticker(px, py, pw, ph, fill=tint, r=16, wobble=1.3, seed=65 + j * 11, sw=2.0, shadow=3.8, rot=rot, hatch=0.12, close_group=False)
        s += _draw_stat_icon(ic, px + 16, py + 21, 30)
        vw = text_width(val, 35, spacing=0.3)
        s += txt(px + 58, py + 48, val, size=35, fill=INK, weight=900, spacing=0.3)
        s += txt(px + 58 + vw + 16, py + 45, label, size=17.5, fill=INK_SEC, weight=700, spacing=0.2)
        s += "  </g>\n  </g>\n"

    return s + "</svg>\n"


# ─── 4. 6-MONTH NUMBERED CONTRIBUTION HEATMAP (960 x 392) ────────────────────
def _sunday_of(d: date) -> date:
    return d - timedelta(days=(d.weekday() + 1) % 7)


def _level_of(cnt: int, top: int) -> int:
    if cnt <= 0 or top <= 0:
        return 0
    return min(4, max(1, math.ceil(4 * cnt / top)))


def render_graph_6m(data: dict) -> str:
    today = date.fromisoformat(data["today"])
    start = _sunday_of(today) - timedelta(weeks=25)
    days_map: dict[str, int] = data["days"]

    cells: list[tuple[date, int]] = []
    d_cur = start
    while d_cur <= today:
        cells.append((d_cur, int(days_map.get(d_cur.isoformat(), 0))))
        d_cur += timedelta(days=1)

    total_6m = sum(c for _, c in cells)
    top_cnt = max((c for _, c in cells), default=0)

    W, H = 960, 392
    word_label = "contribution" if total_6m == 1 else "contributions"
    s = svg_open(W, H, f"{fmt(total_6m)} {word_label} in the last 6 months")
    s += sketch_board_bg(W, H, seed=31)

    cx, cy, cw, ch = 30, 26, 900, 340
    s += sketch_sticker(cx, cy, cw, ch, fill=CARD, r=18, wobble=1.4, seed=37, sw=2.1, shadow=4.2, hatch=0.0)

    # Header with exact measured number width + clean 12px space
    num_str = fmt(total_6m)
    nw = text_width(num_str, 30, spacing=0.3)
    s += txt(cx + 24, cy + 42, num_str, size=30, fill=INK, weight=900, spacing=0.3)
    s += txt(cx + 24 + nw + 12, cy + 41, f"{word_label} in the last 6 months", size=20, fill=INK_SEC, weight=700, spacing=0.2)

    # Grid geometry: 26 columns x 7 rows (26 * 32.8 - 3.8 = 849px inside 900px card)
    gx, gy = cx + 25, cy + 80
    pitch_x, pitch_y = 32.8, 32.2
    cell_s = 29.0

    prev_month = None
    last_label_x = -99.0
    for col in range(26):
        mid_day = min(start + timedelta(days=col * 7 + 3), today)
        if mid_day.month != prev_month:
            lx = gx + col * pitch_x
            if lx > last_label_x + 32:
                s += txt(lx, gy - 10, mid_day.strftime("%b"), size=16.5, fill=INK_MUTED, weight=800)
                last_label_x = lx
                prev_month = mid_day.month

    rects_out: list[str] = []
    nums_out: list[str] = []
    for d_obj, cnt in cells:
        col = (d_obj - start).days // 7
        row = (d_obj.weekday() + 1) % 7
        rx = gx + col * pitch_x
        ry = gy + row * pitch_y
        lvl = _level_of(cnt, top_cnt)
        fill = HEAT_LEVELS[lvl]
        is_today = d_obj == today

        if is_today:
            cls_attr = ' class="today-pulse"'
            stroke_attr = f' stroke="{INK}" stroke-width="2.2"'
        elif cnt > 0:
            cls_attr = f' class="cell-glow" style="--delay:{col * 0.12:.2f}s"'
            stroke_attr = f' stroke="{INK}" stroke-opacity="0.55" stroke-width="1.25"'
        else:
            cls_attr = ""
            stroke_attr = f' stroke="{INK}" stroke-opacity="0.12" stroke-width="0.9"'

        rects_out.append(
            f'  <rect x="{rx:.1f}" y="{ry:.1f}" width="{cell_s}" height="{cell_s}" rx="6.5" fill="{fill}"{stroke_attr}{cls_attr}/>\n'
        )

        c_str = str(cnt) if cnt < 1000 else f"{cnt / 1000:.1f}k"
        f_size = 12.5 if len(c_str) <= 2 else 10.5
        ink_col = INK_ZERO if cnt == 0 else (CARD if lvl == 4 else INK)
        wt = 500 if cnt == 0 else 800
        nums_out.append(
            f'  <text x="{rx + cell_s / 2:.1f}" y="{ry + cell_s / 2 + f_size * 0.36:.1f}" '
            f'fill="{ink_col}" font-size="{f_size}" font-weight="{wt}" font-family="{MONO_FONT}" '
            f'text-anchor="middle">{c_str}</text>\n'
        )

    s += "".join(rects_out)
    s += "".join(nums_out)

    # Spacious Footer row
    fy = cy + ch - 16
    s += txt(gx, fy, "contributions per day", size=16.5, fill=INK_MUTED, weight=700)

    leg_right = cx + cw - 24
    more_w = text_width("More", 16, spacing=0.2)
    s += txt(leg_right, fy, "More", size=16, fill=INK_MUTED, weight=700, anchor="end")
    sw_start = leg_right - more_w - 12 - (5 * 19 - 4)
    for lv_i, col_hex in enumerate(HEAT_LEVELS):
        sx = sw_start + lv_i * 19
        st_op = "0.55" if lv_i > 0 else "0.22"
        s += (
            f'  <rect x="{sx:.1f}" y="{fy - 13:.1f}" width="15" height="15" rx="4" '
            f'fill="{col_hex}" stroke="{INK}" stroke-opacity="{st_op}" stroke-width="1.15"/>\n'
        )
    s += txt(sw_start - 10, fy, "Less", size=16, fill=INK_MUTED, weight=700, anchor="end")

    return s + "</svg>\n"


# ─── 5. SECTION STICKER HEADERS (960 x 68) ───────────────────────────────────
def render_section_label(title: str, chip: str, fill: str, seed: int) -> str:
    W, H = 960, 68
    s = svg_open(W, H, f"{title} — {chip}")
    tw = pill_width(title, 27, h_pad=22, spacing=0.4)
    s += sketch_sticker(8, 10, tw, 46, fill=fill, r=13, wobble=1.3, seed=seed, sw=2.1, shadow=3.8, rot=-1.2, hatch=0.16, close_group=False)
    s += txt(8 + tw / 2, 41, title, size=27, fill=INK, weight=900, anchor="middle", spacing=0.4)
    s += "  </g>\n"

    cw = pill_width(chip, 16, h_pad=16, spacing=0.2)
    cx = 8 + tw + 18
    s += f'  <g class="float-soft" style="--delay:0.4s">\n'
    s += sketch_sticker(cx, 18, cw, 32, fill=CARD, r=16, wobble=1.0, seed=seed + 13, sw=1.7, shadow=2.6, hatch=0.0)
    s += txt(cx + cw / 2, 39.5, chip, size=16, fill=INK_SEC, weight=800, anchor="middle", spacing=0.2)
    s += "  </g>\n"
    return s + "</svg>\n"


# ─── 6. PROJECTS ("What I Ship": CopyFlutter + CutCount & Darzi Dairy) ───────
def _draw_app_icon(x: float, y: float, size: float, kind: str, fill: str, seed: int) -> str:
    out = sketch_sticker(x, y, size, size, fill=fill, r=17, wobble=1.3, seed=seed, sw=2.0, shadow=3.4, hatch=0.16)
    cx, cy = x + size / 2, y + size / 2
    if kind == "copyflutter":
        out += '  <g class="card-back">\n'
        out += sketch_sticker(x + 12, y + 12, size - 30, size - 30, fill=CARD, r=7, wobble=0.9, seed=seed + 2, sw=1.5, shadow=0, hatch=0)
        out += "  </g>\n"
        out += '  <g class="card-front">\n'
        out += sketch_sticker(x + 18, y + 18, size - 30, size - 30, fill=CARD, r=7, wobble=0.9, seed=seed + 5, sw=1.7, shadow=0, hatch=0)
        out += txt(cx + 3, cy + 8, "< / >", size=14, fill=INK, weight=900, anchor="middle", spacing=0)
        out += "  </g>\n"
    elif kind == "cutcount":
        out += f'  <g transform="translate({cx:.1f}, {cy - 1:.1f})">\n'
        out += f'    <g class="snip-top"><circle cx="-8" cy="10" r="5.6" fill="{CARD}" stroke="{INK}" stroke-width="1.9"/><path d="M -4.2 5.2 L 10.5 -13.5" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/></g>\n'
        out += f'    <g class="snip-bot"><circle cx="8" cy="10" r="5.6" fill="{CARD}" stroke="{INK}" stroke-width="1.9"/><path d="M 4.2 5.2 L -10.5 -13.5" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/></g>\n'
        out += f'    <circle cx="0" cy="0" r="2.2" fill="{INK}"/>\n'
        out += "  </g>\n"
    elif kind == "darzidairy":
        out += sketch_sticker(x + 14, y + 10, size - 28, size - 20, fill=CARD, r=6, wobble=0.9, seed=seed + 4, sw=1.7, shadow=0, hatch=0)
        out += f'  <line class="stitch-run" x1="{x + 21}" y1="{y + 14}" x2="{x + 21}" y2="{y + size - 14}" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>\n'
        out += sketch_line(x + 27, cy - 6.5, x + size - 19, cy - 6.5, sw=1.7, wobble=0.8, seed=seed + 8, path_cls="ledger-write", delay=0.0)
        out += sketch_line(x + 27, cy + 1, x + size - 22, cy + 1, sw=1.7, wobble=0.8, seed=seed + 9, path_cls="ledger-write", delay=0.45)
        out += sketch_line(x + 27, cy + 8.5, x + size - 20, cy + 8.5, sw=1.7, wobble=0.8, seed=seed + 10, path_cls="ledger-write", delay=0.9)
    return out


def render_copyflutter_card() -> str:
    W, H = 960, 194
    s = svg_open(W, H, "CopyFlutter — Open-Source Flutter UI Component & Template Library")
    s += sketch_board_bg(W, H, seed=51)

    s += _draw_app_icon(32, 28, 68, "copyflutter", WASH_AMBER, 53)
    tx = 122
    s += txt(tx, 60, "CopyFlutter", size=36, fill=INK, weight=900, spacing=0.4)
    s += txt(tx, 89, "Open-Source Flutter UI Component & Template Library", size=19.5, fill=INK_SEC, weight=700, spacing=0.2)

    btn_txt = "Open Live App"
    bw = pill_width(btn_txt, 18, h_pad=24, spacing=0.2) + 18
    bh = 44
    bx, by = W - bw - 34, 34
    s += sketch_sticker(bx, by, bw, bh, fill=WASH_CORAL, r=12, wobble=1.2, seed=59, sw=1.9, shadow=3.5, hatch=0.14)
    s += txt(bx + (bw - 18) / 2, by + 28, btn_txt, size=18, fill=INK, weight=900, anchor="middle", spacing=0.2)
    ax, ay = bx + bw - 22, by + 22
    s += f'  <g class="arrow-nudge"><path d="M {ax - 4.5} {ay + 4.5} L {ax + 4.5} {ay - 4.5} M {ax - 1.5} {ay - 4.5} L {ax + 4.5} {ay - 4.5} L {ax + 4.5} {ay + 1.5}" fill="none" stroke="{INK}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></g>\n'

    s += sketch_line(32, 114, W - 32, 114, sw=1.6, wobble=1.2, seed=61, opacity=0.55)

    tags = [
        ("Flutter Web", WASH_BLUE),
        ("Dart", WASH_TEAL),
        ("Firebase", WASH_AMBER),
        ("GetX", WASH_PLUM),
        ("UI Components", WASH_SAGE),
    ]
    cx = 32
    for i, (lab, tint) in enumerate(tags):
        tw = pill_width(lab, 16, h_pad=16, spacing=0.2)
        s += f'  <g class="float-soft" style="--delay:{i * 0.4:.2f}s">\n'
        s += sketch_sticker(cx, 132, tw, 34, fill=tint, r=10, wobble=1.0, seed=71 + i * 5, sw=1.7, shadow=2.5, hatch=0.08)
        s += txt(cx + tw / 2, 154.5, lab, size=16, fill=INK, weight=800, anchor="middle", spacing=0.2)
        s += "  </g>\n"
        cx += tw + 12

    return s + "</svg>\n"


def render_small_project_card(
    *,
    title: str,
    subtitle: str,
    tags: list[tuple[str, str]],
    icon_kind: str,
    icon_tint: str,
    seed: int,
    arrow_delay: float,
) -> str:
    W, H = 560, 204
    s = svg_open(W, H, f"{title} — {subtitle}")
    s += sketch_board_bg(W, H, seed=seed)

    s += _draw_app_icon(28, 28, 64, icon_kind, icon_tint, seed + 5)
    tx = 112
    s += txt(tx, 58, title, size=34, fill=INK, weight=900, spacing=0.3)

    # Fit subtitle cleanly inside available width with generous right margin
    avail_w = W - tx - 28
    sub_size = 18.0
    while sub_size > 14.5 and text_width(subtitle, sub_size, 0.2) > avail_w:
        sub_size -= 0.5
    s += txt(tx, 87, subtitle, size=sub_size, fill=INK_SEC, weight=700, spacing=0.2)

    bx, by, bs = W - 64, 26, 36
    s += sketch_sticker(bx, by, bs, bs, fill=WASH_CORAL, r=10, wobble=1.1, seed=seed + 11, sw=1.8, shadow=3.0, hatch=0.12)
    ax, ay = bx + bs / 2, by + bs / 2
    s += f'  <g class="arrow-nudge" style="--delay:{arrow_delay:.2f}s"><path d="M {ax - 5} {ay + 5} L {ax + 5} {ay - 5} M {ax - 1.5} {ay - 5} L {ax + 5} {ay - 5} L {ax + 5} {ay + 1.5}" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>\n'

    s += sketch_line(28, 116, W - 28, 116, sw=1.6, wobble=1.1, seed=seed + 19, opacity=0.55)

    cx = 28
    for i, (lab, tint) in enumerate(tags):
        tw = pill_width(lab, 15.5, h_pad=14, spacing=0.2)
        s += f'  <g class="float-soft" style="--delay:{i * 0.4:.2f}s">\n'
        s += sketch_sticker(cx, 136, tw, 34, fill=tint, r=10, wobble=1.0, seed=seed + 31 + i * 5, sw=1.7, shadow=2.4, hatch=0.08)
        s += txt(cx + tw / 2, 158.5, lab, size=15.5, fill=INK, weight=800, anchor="middle", spacing=0.2)
        s += "  </g>\n"
        cx += tw + 10

    return s + "</svg>\n"


# ─── 7. TECH STACK BOARD (960 x 256 — Spacious 4 Sketchbook Columns) ─────────
def render_stack() -> str:
    W, H = 960, 256
    s = svg_open(
        W,
        H,
        "Tech Stack — Languages & Frameworks: Flutter, Dart, Python; State Management: Provider, Riverpod, GetX; Backend & DB: Firebase, Isar DB, Supabase, REST API; Tools: Antigravity, Android Studio, Git & GitHub, VS Code, Postman",
    )
    s += sketch_board_bg(W, H, seed=83)

    # Exact measured column widths summing to 900px inside 30px left/right margins
    groups = [
        (
            "LANGUAGES & FRAMEWORKS",
            268,
            [
                [("Flutter", WASH_BLUE)],
                [("Dart", WASH_TEAL)],
                [("Python", WASH_AMBER)],
            ],
        ),
        (
            "STATE MANAGEMENT",
            212,
            [
                [("Provider", WASH_SAGE)],
                [("Riverpod", CARD)],
                [("GetX", CARD)],
            ],
        ),
        (
            "BACKEND & DB",
            184,
            [
                [("Firebase", WASH_CORAL)],
                [("Isar DB", CARD)],
                [("Supabase", CARD)],
                [("REST API", CARD)],
            ],
        ),
        (
            "TOOLS",
            236,
            [
                [("Antigravity", WASH_PLUM)],
                [("Android Studio", WASH_SAGE)],
                [("Git & GitHub", CARD)],
                [("VS Code", CARD), ("Postman", CARD)],
            ],
        ),
    ]

    x_cur = 30.0
    for c, (heading, col_w, rows) in enumerate(groups):
        if c > 0:
            s += sketch_line(x_cur, 30, x_cur, H - 30, sw=1.5, wobble=1.0, seed=90 + c, opacity=0.35)

        tx = x_cur + 20
        d_delay = c * 0.75
        s += (
            f'  <g transform="translate({tx + 4:.1f}, 44.0)">'
            f'<circle class="dot-ring" style="--delay:{d_delay:.2f}s" cx="0" cy="0" r="4.2" fill="none" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle class="dot-pulse" style="--delay:{d_delay:.2f}s" cx="0" cy="0" r="3.4" fill="{INK}"/>'
            f'</g>\n'
        )
        s += txt(tx + 17, 49, heading, size=13.2, fill=INK_MUTED, weight=900, spacing=0.45)

        for r_i, row_items in enumerate(rows):
            ny = 68 + r_i * 41
            px = tx
            for i, (name, tint) in enumerate(row_items):
                nw = pill_width(name, 16, h_pad=14, spacing=0.2)
                f_delay = c * 0.65 + r_i * 0.25
                s += f'  <g class="float-soft" style="--delay:{f_delay:.2f}s">\n'
                s += sketch_sticker(
                    px, ny, nw, 32, fill=tint, r=10, wobble=1.0,
                    seed=101 + c * 19 + r_i * 7 + i * 3,
                    sw=1.7, shadow=2.5, hatch=0.12 if tint != CARD else 0.0,
                )
                s += txt(px + nw / 2, ny + 21.5, name, size=16, fill=INK, weight=800, anchor="middle", spacing=0.2)
                s += "  </g>\n"
                px += nw + 10

        x_cur += col_w

    return s + "</svg>\n"


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"Fetching live GitHub profile data for @{USERNAME}...")
    data = fetch_github_data()
    print(
        f"  source={data['source']} | last_year={data['last_year']} | "
        f"all_time={data['all_time']} | streak={data['current_streak']['days']}d "
        f"(best {data['longest_streak']['days']}d) | repos={data['public_repos']} | stars={data['stars']}"
    )

    for existing in os.listdir(OUT_DIR):
        if existing.endswith(".svg"):
            os.remove(os.path.join(OUT_DIR, existing))

    outputs = {
        "hero.svg": render_hero(),
        "badge-portfolio.svg": render_social_badge("Portfolio", "", WASH_CORAL, "globe", 11, 0.0),
        "badge-copyflutter.svg": render_social_badge("CopyFlutter", "", WASH_AMBER, "code", 23, 0.4),
        "badge-linkedin.svg": render_social_badge("LinkedIn", "@fazal-e-haq3", WASH_BLUE, "linkedin", 37, 0.8),
        "badge-instagram.svg": render_social_badge("Instagram", "@fazalehaq.dev", WASH_PLUM, "instagram", 49, 1.2),
        "github.svg": render_github_board(data),
        "graph-6m.svg": render_graph_6m(data),
        "label-projects.svg": render_section_label("What I Ship", "3 featured apps", WASH_AMBER, 61),
        "copy-flutter.svg": render_copyflutter_card(),
        "cut-count.svg": render_small_project_card(
            title="CutCount",
            subtitle="Offline-First Barber Shop & Revenue Tracker",
            tags=[("Flutter", WASH_BLUE), ("Dart", WASH_TEAL), ("Isar DB", WASH_AMBER), ("Provider", WASH_SAGE)],
            icon_kind="cutcount",
            icon_tint=WASH_SAGE,
            seed=131,
            arrow_delay=0.2,
        ),
        "darzi-dairy.svg": render_small_project_card(
            title="Darzi Dairy",
            subtitle="Offline-First Tailor Ledger & Order Book",
            tags=[("Flutter", WASH_BLUE), ("Dart", WASH_TEAL), ("Isar DB", WASH_AMBER), ("Bilingual EN/UR", WASH_PLUM)],
            icon_kind="darzidairy",
            icon_tint=WASH_PLUM,
            seed=157,
            arrow_delay=1.2,
        ),
        "label-stack.svg": render_section_label("Tech Stack", "Flutter · Dart · Python", WASH_BLUE, 73),
        "stack.svg": render_stack(),
    }

    for filename, content in outputs.items():
        path = os.path.join(OUT_DIR, filename)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print(f"  wrote {os.path.relpath(path, ROOT_DIR)}")


if __name__ == "__main__":
    main()
