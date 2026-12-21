#!/usr/bin/env python3
"""usage_by_session.py — 중복 제거 · 날짜 창 · 서브에이전트 합산 · 분류를 임시 폴더의 기록으로 검사한다. verify.sh 가 돌린다."""
from __future__ import annotations

import datetime
import json
import os
import pathlib
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import usage_by_session as us  # noqa: E402


def row(msg_id: str, req: str, when: str, **usage) -> str:
    return json.dumps({"type": "assistant", "timestamp": when, "requestId": req,
                       "message": {"id": msg_id, "usage": usage}})


def test(name: str, ok: bool) -> bool:
    print(f"  {'OK  ' if ok else 'FAIL'} {name}")
    return ok


def main() -> int:
    results = []
    results.append(test("봇 폴더(번호 있음 · 없음)를 봇으로 분류한다",
                        us.who("-Users-x--orca-bots-bot-3") == "봇" and us.who("-Users-x--orca-bots-bot") == "봇"
                        and us.label("-Users-x--orca-bots-bot-3") == "bot-3" and us.label("-Users-x--orca-bots-bot") == "bot"))
    results.append(test("워커 폴더는 repo-이름으로 보인다",
                        us.who("-Users-x-orca-workspaces-admin-coral") == "워커" and us.label("-Users-x-orca-workspaces-admin-coral") == "admin-coral"))
    results.append(test("그 밖은 사람", us.who("-Users-x-Documents-app") == "사람"))

    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        bot = root / "-Users-x--orca-bots-bot-1"; bot.mkdir()
        sub = bot / "s1" / "subagents"; sub.mkdir(parents=True)
        (bot / "s1.jsonl").write_text("\n".join([
            row("m1", "r1", "2026-01-15T01:00:00Z", input_tokens=10, cache_read_input_tokens=90),
            row("m1", "r1", "2026-01-15T01:00:01Z", input_tokens=10, cache_read_input_tokens=90),   # 스트리밍 중복
            row("m2", "r2", "2026-01-13T23:00:00Z", output_tokens=1000),                             # 창 밖(어느 시간대로 봐도)
            "not json",
            json.dumps({"type": "assistant", "timestamp": "bad", "message": {"id": "m3", "usage": {"input_tokens": 5}}}),
        ]), encoding="utf-8")
        (sub / "agent-a.jsonl").write_text(row("m9", "r9", "2026-01-15T02:00:00Z", output_tokens=300), encoding="utf-8")
        human = root / "-Users-x-proj"; human.mkdir()
        (human / "h1.jsonl").write_text(row("m5", "r5", "2026-01-15T03:00:00Z", input_tokens=0), encoding="utf-8")

        day = datetime.date(2026, 1, 15)
        per = us.scan(day, day, root)
        results.append(test("같은 응답은 한 번만, 창 밖·깨진 줄은 0, 서브에이전트는 세션에 합산",
                            per[("-Users-x--orca-bots-bot-1", "s1")] == 100 + 300))
        out = us.render(per, day, day, top=5, sessions=True)
        results.append(test("표에 봇 줄과 세션 줄이 있다", "| 봇 | bot-1 | 0K | 100% | 1 |" in out and "↳ s1" in out))
        results.append(test("합계 0 이면 '사용 없음'", us.render({("f", "s"): 0}, day, day, 5, False).endswith("사용 없음")))

    print("통과" if all(results) else "실패")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
