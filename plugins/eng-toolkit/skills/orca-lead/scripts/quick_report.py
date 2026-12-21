#!/usr/bin/env python3
"""장애 모드 첫 보고의 기계적인 부분 — 최근 머지 · 운영 배포 · 지금 운영에 있는 커밋 · 롤백 순서 — 를
모델 없이 GitLab API(GET)로만 만든다. 모델이 한도(429)에 걸려도 사람이 바로 대응할 수 있게 하기 위한 것이다.

    ORCA_LEAD_PROJECTS=<projects.json> python3 quick_report.py [--hours 24] [--project <짧은 이름> ...]
    python3 quick_report.py --example-config        # 설정 파일의 모양을 출력

설정(회사 경로 · 호스트는 전부 여기서 온다. 코드에 박지 않는다):
    {"gitlab_host": "<gitlab-host>",               # 또는 환경 변수 GITLAB_HOST
     "projects": {"<짧은 이름>": {"path": "<group>/<project>", "stage": "<스테이지 브랜치>",
                                  "prod": "main" | null, "targets": ["deploy:production:<대상>", ...]}}}
    prod 가 null 이면 그 레포는 운영 배포 잡이 없어 운영 반영 여부를 판정할 수 없다(라이브러리 publish 만 하거나
    사람이 따로 배포하는 레포).

읽기만 한다. 출력은 폰에서 읽기 좋은 짧은 마크다운. 한 레포의 조회 실패는 그때까지 모은 줄 뒤에 "조회 실패"로 남기고
다음 레포로 간다. Python 3.9 이상(macOS 기본 python3 포함).
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import subprocess
import sys
import urllib.parse

PER_PAGE = 100
MAX_JOB_PAGES = 10
EXAMPLE = {
    "gitlab_host": "<gitlab-host>",
    "projects": {
        "admin-front": {"path": "<group>/admin-front", "stage": "develop", "prod": "main",
                        "targets": ["deploy:production:<site-a>", "deploy:production:<site-b>"]},
        "admin-back": {"path": "<group>/admin-back", "stage": "stage", "prod": "main",
                       "targets": ["deploy:production:<site-a>", "deploy:production:<site-b>"]},
        "app-core": {"path": "<group>/app-core", "stage": "stage", "prod": None, "targets": []},
        "payment": {"path": "<group>/payment", "stage": "qa", "prod": "main",
                    "targets": ["deploy:production:<site-a>"]},
    },
}


class ConfigError(RuntimeError):
    pass


class GitlabError(RuntimeError):
    pass


def load_config(path: str | None) -> dict:
    p = path or os.environ.get("ORCA_LEAD_PROJECTS")
    if not p:
        raise ConfigError("설정 파일이 없다 — --config <파일> 또는 ORCA_LEAD_PROJECTS=<파일>. 모양은 --example-config")
    cfg = json.loads(pathlib.Path(p).expanduser().read_text(encoding="utf-8"))
    host = cfg.get("gitlab_host") or os.environ.get("GITLAB_HOST")
    if not host:
        raise ConfigError("gitlab_host 가 설정에도 GITLAB_HOST 환경 변수에도 없다")
    projects = cfg.get("projects")
    if not isinstance(projects, dict) or not projects:
        raise ConfigError("projects 가 비어 있다")
    for name, c in projects.items():
        if not isinstance(c, dict):
            raise ConfigError(f"projects.{name} 은 객체여야 한다")
        for k in ("path", "stage", "prod", "targets"):
            if k not in c:
                raise ConfigError(f"projects.{name} 에 '{k}' 가 없다")
    return {"host": host, "projects": projects}


class Gitlab:
    def __init__(self, host: str):
        self.host = host

    def api(self, path: str):
        env = {**os.environ, "GITLAB_HOST": self.host}
        try:
            r = subprocess.run(["glab", "api", path], capture_output=True, text=True, timeout=60, env=env)
        except (OSError, subprocess.TimeoutExpired) as e:
            raise GitlabError(f"glab 실행 실패: {e}") from e
        if r.returncode != 0:
            raise GitlabError((r.stderr or r.stdout).strip()[:200])
        try:
            return json.loads(r.stdout)
        except json.JSONDecodeError as e:
            raise GitlabError(f"응답이 JSON 이 아님: {r.stdout[:120]!r}") from e

    def last_successful_deploys(self, enc: str, ref: str, targets: list[str]) -> dict[str, dict | None]:
        """운영 대상마다 가장 늦게 끝난 성공 배포 잡. --hours 창과 무관하게 지금 운영에 있는 커밋을 알기 위해서다."""
        latest: dict[str, dict | None] = {t: None for t in targets}
        for page in range(1, MAX_JOB_PAGES + 1):
            jobs = self.api(f"projects/{enc}/jobs?scope[]=success&per_page={PER_PAGE}&page={page}")
            for j in jobs:
                if j["name"] not in latest or j.get("ref") != ref or not j.get("finished_at"):
                    continue
                cur = latest[j["name"]]
                if cur is None or ts(j["finished_at"]) > ts(cur["finished_at"]):
                    latest[j["name"]] = j
            if all(latest.values()) or len(jobs) < PER_PAGE:
                break
        return latest

    def contains(self, enc: str, deployed_sha: str, mr_sha: str) -> bool:
        """deployed_sha 가 mr_sha 를 포함하면(merge-base 가 mr_sha 자신이면) True."""
        q = urllib.parse.urlencode([("refs[]", mr_sha), ("refs[]", deployed_sha)])
        return self.api(f"projects/{enc}/repository/merge_base?{q}")["id"] == mr_sha


def ts(value: str | None) -> datetime.datetime | None:
    if not value:
        return None
    return datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))


def local(value: str | None) -> str:
    t = ts(value)
    return t.astimezone().strftime("%m-%d %H:%M") if t else "-"


def is_prod_deploy(job: dict) -> bool:
    return job["name"].startswith("deploy") and "production" in job["name"]


def short(target: str) -> str:
    return target.split(":")[-1]


def prod_tag(gl: Gitlab, enc: str, m: dict, deploys: dict[str, dict | None] | None) -> str:
    if not deploys:
        return "판정 불가"
    sha = m.get("merge_commit_sha") or m.get("squash_commit_sha") or m.get("sha")
    if not sha:
        return "판정 불가"
    parts = []
    for name, j in sorted(deploys.items()):
        if j is None:
            parts.append(f"{short(name)} 판정 불가")
            continue
        try:
            deployed = j["pipeline"]["sha"] if "pipeline" in j else j["commit"]["id"]
            hit = gl.contains(enc, deployed, sha)
        except (GitlabError, KeyError):
            parts.append(f"{short(name)} 판정 실패")
            continue
        parts.append(f"{short(name)} {'반영' if hit else '미반영'}")
    return " / ".join(parts)


def report_project(gl: Gitlab, name: str, cfg: dict, since: datetime.datetime) -> list[str]:
    """한 레포의 보고 줄들. 중간에 실패해도 그때까지 모은 줄은 살리고 마지막에 "조회 실패" 를 붙인다 —
    장애 때는 반쪽 목록이 빈 목록보다 낫다."""
    out = [f"### {name}"]
    try:
        _report_project(gl, name, cfg, since, out)
    except (GitlabError, KeyError, ValueError, TypeError) as e:
        out.append(f"- 조회 실패: {type(e).__name__}: {e}")
    return out


def _report_project(gl: Gitlab, name: str, cfg: dict, since: datetime.datetime, out: list[str]) -> None:
    path, stage_branch, prod_ref = cfg["path"], cfg["stage"], cfg["prod"]
    enc = urllib.parse.quote(path, safe="")
    since_q = since.strftime("%Y-%m-%dT%H:%M:%SZ")

    merged = gl.api(f"projects/{enc}/merge_requests?state=merged&merged_after={since_q}"
                    f"&order_by=merged_at&sort=desc&per_page={PER_PAGE}")
    if len(merged) == PER_PAGE:
        out.append(f"- 주의: 머지 {PER_PAGE}건 넘음 — 일부만 표시")
    main_mrs = [m for m in merged if m["target_branch"] == prod_ref]
    stage_mrs = [m for m in merged if m["target_branch"] == stage_branch]

    deploys = None
    if prod_ref:
        deploys = gl.last_successful_deploys(enc, prod_ref, cfg["targets"])
        recent = gl.api(f"projects/{enc}/jobs?per_page={PER_PAGE}")
        oldest = ts(recent[-1].get("created_at")) if recent else None
        if len(recent) == PER_PAGE and oldest and oldest > since:
            out.append(f"- 주의: 최근 잡 {PER_PAGE}건이 창 안에 다 차서 더 이전 배포 이벤트는 빠졌을 수 있음")
        for j in recent:
            if not is_prod_deploy(j) or j.get("ref") != prod_ref:
                continue
            when = j.get("finished_at") or j.get("started_at") or j.get("created_at")
            if ts(when) and ts(when) < since:
                continue
            label = {"success": "**운영 배포 성공**", "failed": "**운영 배포 실패**", "running": "**운영 배포 중**"}.get(
                j["status"], f"운영 배포 잡 {j['status']}")
            out.append(f"- {label}: {j['name']} · 파이프라인 {j['pipeline']['id']} · sha {j['pipeline']['sha'][:8]} · {local(when)}")
        for nm, j in sorted(deploys.items()):
            if j is None:
                out.append(f"- 지금 운영({short(nm)}): 판정 불가 — 최근 성공 잡 {PER_PAGE * MAX_JOB_PAGES}건 안에 배포 없음")
            else:
                out.append(f"- 지금 운영({short(nm)}): sha {j['pipeline']['sha'][:8]} · {local(j['finished_at'])} 배포")
    else:
        out.append("- 운영 배포 잡 없음 — 운영 반영 여부는 판정 불가")

    if not (main_mrs or stage_mrs):
        out.append("- 머지 없음")
        return
    tags = {m["iid"]: prod_tag(gl, enc, m, deploys) for m in main_mrs}
    for m in main_mrs:
        who = (m.get("merged_by") or {}).get("username", "?")
        out.append(f"- {prod_ref} 머지 !{m['iid']} [{tags[m['iid']]}] {local(m['merged_at'])} ({who}) {m['title'][:60]}")
    for m in stage_mrs:
        out.append(f"- {stage_branch} 머지 !{m['iid']} {local(m['merged_at'])} {m['title'][:60]}")

    if main_mrs and prod_ref:
        out += ["", f"롤백 순서(사람이 실행 · 운영 이미지 태그가 하나뿐이면 되돌리기 = revert MR):",
                f"1. 의심 MR 화면 → Revert → 대상 {prod_ref} → MR 생성 → 머지. 후보:"]
        for m in main_mrs:
            out.append(f"   - [{tags[m['iid']]}] https://{gl.host}/{path}/-/merge_requests/{m['iid']}")
        out += [f"2. 새 {prod_ref} 파이프라인에서 build 끝나면 deploy:production* 수동 잡 ▶ (증상 난 운영 대상만)",
                "3. 운영 화면 확인",
                f"- 주의: {prod_ref} 에 같이 들어간 다른 머지도 함께 배포된다. 빼려면 그것도 Revert.",
                "- 주의: 운영 마이그레이션이 들어간 MR 이면 revert 만으로 안 된다(DB 는 사람 판단)."]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="quick_report.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="projects.json (없으면 ORCA_LEAD_PROJECTS)")
    ap.add_argument("--hours", type=int, default=24)
    ap.add_argument("--project", action="append", help="짧은 이름. 없으면 설정의 전부")
    ap.add_argument("--example-config", action="store_true")
    args = ap.parse_args(argv[1:])
    if args.example_config:
        print(json.dumps(EXAMPLE, ensure_ascii=False, indent=2))
        return 0
    try:
        cfg = load_config(args.config)
    except (ConfigError, OSError, json.JSONDecodeError) as e:
        print(f"설정 오류: {e}", file=sys.stderr)
        return 2
    names = args.project or list(cfg["projects"])
    unknown = [n for n in names if n not in cfg["projects"]]
    if unknown:
        print(f"설정에 없는 프로젝트: {', '.join(unknown)} (있는 것: {', '.join(cfg['projects'])})", file=sys.stderr)
        return 2

    gl = Gitlab(cfg["host"])
    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=args.hours)
    print(f"## 최근 {args.hours}시간 머지 · 운영 배포 (스크립트, {since.astimezone():%m-%d %H:%M} 이후)")
    for n in names:
        print("\n".join(report_project(gl, n, cfg["projects"][n], since)))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
