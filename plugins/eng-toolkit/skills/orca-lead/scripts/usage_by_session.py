#!/usr/bin/env python3
"""세션 기록(~/.claude/projects/<폴더>/<세션>.jsonl)으로 봇 · 워커 · 사람별 토큰 사용량을 묶어 본다. 모델 없음.

    python3 usage_by_session.py --day 2026-01-15              # 누가 · 어느 폴더 · 토큰 · 세션 수, 큰 순
    python3 usage_by_session.py --day 2026-01-15 --sessions   # 세션 하나씩까지 — 어느 세션이 샜나
    python3 usage_by_session.py --since 2026-01-10 --until 2026-01-16 --top 5

서브에이전트 기록(<폴더>/<세션>/subagents/agent-*.jsonl)도 그 세션에 합산한다 — 워커가 리뷰·탐색 서브에이전트를
띄우면 토큰 대부분이 거기에 있다.

폴더 이름이 곧 누구인지다 — 작업 폴더의 '/' 를 '-' 로 바꾼 것이라서:
    봇:   <홈>/.orca/bots/bot[-<n>]        → 폴더 이름에 "-orca-bots-bot"
    워커: <홈>/orca/workspaces/<repo>/<이름> → 폴더 이름에 "-orca-workspaces-"
    그 밖은 사람이 직접 연 세션.
경로는 환경 변수로 바꿀 수 있다: CLAUDE_PROJECTS_DIR(기본 ~/.claude/projects), ORCA_BOTS_MARK, ORCA_WORKSPACES_MARK.

같은 응답이 스트리밍으로 여러 줄 적히므로 (message.id, requestId) 로 한 번만 센다. ccusage 와 같은 방식이다.
합계에는 cache_read 를 넣는다 — 긴 대화의 비용이 바로 거기서 나온다. Python 3.9 이상.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import pathlib
import sys

PROJECTS_DIR = pathlib.Path(os.environ.get("CLAUDE_PROJECTS_DIR", "~/.claude/projects")).expanduser()
BOTS_MARK = os.environ.get("ORCA_BOTS_MARK", "-orca-bots-bot")
WORKSPACES_MARK = os.environ.get("ORCA_WORKSPACES_MARK", "-orca-workspaces-")
FIELDS = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")


def who(folder: str) -> str:
    if BOTS_MARK in folder:
        return "봇"
    if WORKSPACES_MARK in folder:
        return "워커"
    return "사람"


def label(folder: str) -> str:
    """폴더 이름에서 사람이 알아볼 꼬리만 — 봇은 bot-<n>, 워커는 <repo>-<이름>."""
    if BOTS_MARK in folder:
        return "bot" + folder.split(BOTS_MARK, 1)[1]
    if WORKSPACES_MARK in folder:
        return folder.split(WORKSPACES_MARK, 1)[1]
    return folder.rsplit("-", 1)[-1] or folder


def day_of(timestamp: str) -> datetime.date | None:
    try:
        return datetime.datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone().date()
    except ValueError:
        return None


def session_files(root: pathlib.Path):
    """(폴더, 세션, 파일). 세션 본체와 그 세션의 서브에이전트 기록을 같은 세션으로 돌려준다."""
    for path in root.glob("*/*.jsonl"):
        yield path.parent.name, path.stem, path
    for path in root.glob("*/*/subagents/*.jsonl"):
        session_dir = path.parent.parent
        yield session_dir.parent.name, session_dir.name, path


def scan(since: datetime.date, until: datetime.date, root: pathlib.Path = None):
    """(폴더, 세션) → 토큰 합. 파일 수정 시각이 창보다 오래된 파일은 열지 않는다."""
    root = root or PROJECTS_DIR
    per_session: dict[tuple[str, str], int] = collections.Counter()
    seen: set[tuple[str, str]] = set()
    cutoff = datetime.datetime.combine(since, datetime.time.min).timestamp()
    for folder, session, path in session_files(root):
        try:
            if path.stat().st_mtime < cutoff:
                continue
            with path.open(encoding="utf-8", errors="replace") as f:
                for line in f:
                    tokens = count_line(line, since, until, seen)
                    if tokens:
                        per_session[(folder, session)] += tokens
        except OSError as e:
            # 살아 있는 세션이 파일을 돌리는 중일 수 있다 — 그 파일만 빼고 센다. 조용히 빼지는 않는다
            print(f"건너뜀 {path.name}: {e}", file=sys.stderr)
    return per_session


def count_line(line: str, since: datetime.date, until: datetime.date, seen: set) -> int:
    """assistant 응답 한 줄의 토큰. 창 밖 · 중복 · 파싱 실패는 0."""
    if '"assistant"' not in line:   # json 을 다 풀기 전에 싸게 거른다 — 공백 유무에 기대지 않는다
        return 0
    try:
        r = json.loads(line)
    except json.JSONDecodeError:
        return 0
    if r.get("type") != "assistant" or "timestamp" not in r:
        return 0
    day = day_of(r["timestamp"])
    if day is None or not (since <= day <= until):
        return 0
    msg = r.get("message") or {}
    key = (msg.get("id") or r.get("uuid"), r.get("requestId") or "")
    if key in seen:
        return 0
    seen.add(key)
    u = msg.get("usage") or {}
    return sum(u.get(k, 0) or 0 for k in FIELDS)


def fmt(n: int) -> str:
    return f"{n / 1_000_000:.1f}M" if n >= 1_000_000 else f"{n / 1_000:.0f}K"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="usage_by_session.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--day", help="YYYY-MM-DD 하루. --since/--until 보다 우선")
    ap.add_argument("--since", help="YYYY-MM-DD")
    ap.add_argument("--until", help="YYYY-MM-DD (포함)")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--sessions", action="store_true", help="폴더 아래 세션 하나씩도 보인다")
    args = ap.parse_args(argv[1:])

    if args.day:
        since = until = datetime.date.fromisoformat(args.day)
    else:
        until = datetime.date.fromisoformat(args.until) if args.until else datetime.date.today()
        since = datetime.date.fromisoformat(args.since) if args.since else until
    if not PROJECTS_DIR.is_dir():
        print(f"세션 기록 폴더가 없다: {PROJECTS_DIR}", file=sys.stderr)
        return 2

    per_session = scan(since, until)
    print(render(per_session, since, until, args.top, args.sessions))
    return 0


def render(per_session: dict, since: datetime.date, until: datetime.date, top: int, sessions: bool) -> str:
    span = f"{since}" if since == until else f"{since}~{until}"
    total = sum(per_session.values())
    if total == 0:
        return f"{span} 사용 없음"
    per_folder: dict[str, int] = collections.Counter()
    sessions_in: dict[str, int] = collections.Counter()
    for (folder, _), n in per_session.items():
        per_folder[folder] += n
        sessions_in[folder] += 1
    by_who: dict[str, int] = collections.Counter()
    for folder, n in per_folder.items():
        by_who[who(folder)] += n

    lines = [f"## 토큰 {span} — 합계 {fmt(total)} · "
             + " · ".join(f"{w} {fmt(n)} ({n * 100 // total}%)" for w, n in by_who.most_common()),
             "", "| 누구 | 폴더 | 토큰 | 비율 | 세션 |", "|---|---|---:|---:|---:|"]
    for folder, n in per_folder.most_common(top):
        lines.append(f"| {who(folder)} | {label(folder)} | {fmt(n)} | {n * 100 // total}% | {sessions_in[folder]} |")
        if sessions:
            rows = sorted(((s, v) for (f, s), v in per_session.items() if f == folder), key=lambda x: -x[1])
            lines += [f"|  | ↳ {s[:8]} | {fmt(v)} | {v * 100 // total}% | |" for s, v in rows[:top]]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
