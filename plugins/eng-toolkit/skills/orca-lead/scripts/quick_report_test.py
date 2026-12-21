#!/usr/bin/env python3
"""quick_report.py 의 판정 로직 — GitLab 없이 Gitlab.api 를 흉내 내서 검사한다. verify.sh 가 돌린다."""
from __future__ import annotations

import datetime
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quick_report as qr  # noqa: E402


class FakeGitlab(qr.Gitlab):
    def __init__(self, routes: dict):
        super().__init__("gitlab.example")
        self.routes = routes

    def api(self, path: str):
        for prefix, value in self.routes.items():
            if path.startswith(prefix):
                if isinstance(value, Exception):
                    raise value
                return value(path) if callable(value) else value
        raise qr.GitlabError(f"없는 경로 {path}")


def test(name: str, ok: bool) -> bool:
    print(f"  {'OK  ' if ok else 'FAIL'} {name}")
    return ok


def main() -> int:
    results = []
    enc = "g%2Fp"

    # 운영 반영 판정: merge-base 가 MR 의 sha 면 반영
    deploys = {"deploy:production:a": {"pipeline": {"sha": "deadbeef"}},
               "deploy:production:b": None}
    gl = FakeGitlab({f"projects/{enc}/repository/merge_base": lambda p: {"id": "mr1" if "mr1" in p else "x"}})
    results.append(test("반영 · 판정 불가를 대상별로 적는다",
                        qr.prod_tag(gl, enc, {"merge_commit_sha": "mr1"}, deploys) == "a 반영 / b 판정 불가"))
    results.append(test("sha 없는 MR 은 판정 불가", qr.prod_tag(gl, enc, {}, deploys) == "판정 불가"))

    # 성공 잡 페이지 넘기기: 1쪽에 없는 대상을 2쪽에서 찾고, 대상이 다 차면 멈춘다
    pages = {1: [{"name": "deploy:production:a", "ref": "main", "finished_at": "2026-01-01T00:00:00Z", "pipeline": {"sha": "1"}}] * qr.PER_PAGE,
             2: [{"name": "deploy:production:b", "ref": "main", "finished_at": "2026-01-02T00:00:00Z", "pipeline": {"sha": "2"}}],
             3: Exception("3쪽은 읽으면 안 된다")}
    calls = []

    def jobs(path):
        page = int(path.rsplit("page=", 1)[1]); calls.append(page)
        v = pages[page]
        if isinstance(v, Exception):
            raise v
        return v
    gl = FakeGitlab({f"projects/{enc}/jobs": jobs})
    got = gl.last_successful_deploys(enc, "main", ["deploy:production:a", "deploy:production:b"])
    results.append(test("성공 잡을 2쪽까지 넘겨 모든 대상을 찾고 멈춘다",
                        got["deploy:production:b"]["pipeline"]["sha"] == "2" and calls == [1, 2]))

    # 한 레포의 실패는 그때까지 모은 줄을 살리고 "조회 실패" 로 끝난다
    gl = FakeGitlab({f"projects/{enc}/merge_requests": [{"target_branch": "main", "iid": 7, "merged_at": "2026-01-01T00:00:00Z",
                                                        "title": "t", "merge_commit_sha": "s"}],
                     f"projects/{enc}/jobs": qr.GitlabError("401")})
    since = datetime.datetime(2025, 12, 31, tzinfo=datetime.timezone.utc)
    lines = qr.report_project(gl, "p", {"path": "g/p", "stage": "stage", "prod": "main", "targets": []}, since)
    results.append(test("조회 실패가 레포 줄에 남고 예외가 새지 않는다",
                        lines[0] == "### p" and lines[-1].startswith("- 조회 실패: GitlabError")))

    # 설정 검증: 키 빠짐 · 객체 아님 · 호스트 없음
    with tempfile.TemporaryDirectory() as d:
        cfg = os.path.join(d, "p.json")
        json.dump({"gitlab_host": "h", "projects": {"x": {"path": "g/x", "stage": "s", "prod": None}}}, open(cfg, "w"))
        try:
            qr.load_config(cfg); bad = False
        except qr.ConfigError as e:
            bad = "targets" in str(e)
        results.append(test("빠진 키를 이름으로 알려 준다", bad))
        json.dump({"gitlab_host": "h", "projects": {"x": "oops"}}, open(cfg, "w"))
        try:
            qr.load_config(cfg); bad = False
        except qr.ConfigError:
            bad = True
        results.append(test("객체가 아닌 항목은 설정 오류다", bad))
        env = {k: v for k, v in os.environ.items() if k != "GITLAB_HOST"}
        json.dump({"projects": {"x": {"path": "g/x", "stage": "s", "prod": None, "targets": []}}}, open(cfg, "w"))
        os.environ.pop("GITLAB_HOST", None)
        try:
            qr.load_config(cfg); bad = False
        except qr.ConfigError:
            bad = True
        os.environ.update(env)
        results.append(test("호스트가 어디에도 없으면 설정 오류다", bad))

    print("통과" if all(results) else "실패")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
