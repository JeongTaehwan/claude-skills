#!/usr/bin/env python3
"""evals/<스킬>.jsonl 을 API 호출 없이 검사한다. verify.sh 가 돌린다.

    python3 lint_evals.py <저장소>                          # 형식 검사
    python3 lint_evals.py <저장소> --try <스킬> <답.txt>     # 답 하나에 정규식을 대 본다

형식 검사가 보는 것 — scripts/skill-eval.py 가 조용히 틀린 판정을 내게 만드는 것들이다.
  - 줄마다 JSON 이고 prompt(str)·should_trigger(bool)·expect(list)·forbid(list) 가 있다
  - expect·forbid 정규식이 컴파일된다 (깨진 정규식은 평가 도중에야 터진다)
  - 발동 케이스와 비발동 케이스가 각각 1개 이상 있다
  - 발동 케이스의 expect 가 비어 있지 않다 — 비면 스킬 없음(A)과 있음(B)이 똑같이
    통과해서 "B > A" 판정에 아무 신호도 주지 못한다
  - prompt 에 스킬 이름이 그대로 들어 있지 않다 — 이름을 부르면 발동은 당연하다
  - 스킬 폴더와 평가 파일이 짝이 맞는다
"""

import argparse
import glob
import json
import os
import re
import sys

KEYS = {"prompt": str, "should_trigger": bool, "expect": list, "forbid": list}


def load(path):
    cases, bad = [], []
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        if not line.strip():
            continue
        try:
            c = json.loads(line)
        except ValueError as e:
            bad.append(f"{n}줄 JSON 아님: {e}")
            continue
        for k, t in KEYS.items():
            if not isinstance(c.get(k), t):
                bad.append(f"{n}줄 '{k}' 가 없거나 {t.__name__} 이 아님")
        cases.append((n, c))
    return cases, bad


def lint_file(path, skill):
    cases, bad = load(path)
    trig = [c for _, c in cases if c.get("should_trigger") is True]
    quiet = [c for _, c in cases if c.get("should_trigger") is False]
    if not trig:
        bad.append("발동 케이스(should_trigger: true)가 없다")
    if not quiet:
        bad.append("비발동 케이스(should_trigger: false)가 없다 — 오발동을 못 잡는다")
    for n, c in cases:
        for k in ("expect", "forbid"):
            for rx in c.get(k) or []:
                try:
                    re.compile(rx)
                except (re.error, TypeError) as e:
                    bad.append(f"{n}줄 {k} 정규식 깨짐 {rx!r}: {e}")
        if c.get("should_trigger") is True and not c.get("expect"):
            bad.append(f"{n}줄 발동 케이스인데 expect 가 비었다 — A/B 를 가르지 못한다")
        if skill in str(c.get("prompt", "")):
            bad.append(f"{n}줄 prompt 에 스킬 이름 '{skill}' 이 들어 있다")
    return bad


def lint(repo):
    skills = {os.path.basename(os.path.dirname(p))
              for p in glob.glob(os.path.join(repo, "plugins", "*", "skills", "*", "SKILL.md"))}
    files = {os.path.splitext(os.path.basename(p))[0]: p
             for p in glob.glob(os.path.join(repo, "evals", "*.jsonl"))}
    out = [f"FAIL evals/{s}.jsonl 없음 — 스킬 {s} 는 가지치기 근거가 없다" for s in sorted(skills - set(files))]
    out += [f"FAIL evals/{s}.jsonl 의 스킬 폴더가 없다" for s in sorted(set(files) - skills)]
    for s in sorted(files):
        out += [f"FAIL evals/{s}.jsonl {b}" for b in lint_file(files[s], s)]
    return out


def try_answer(repo, skill, answer_path):
    text = open(answer_path, encoding="utf-8").read()
    cases, bad = load(os.path.join(repo, "evals", f"{skill}.jsonl"))
    for b in bad:
        print("FAIL", b)
    for n, c in cases:
        miss = [rx for rx in c.get("expect", []) if not re.search(rx, text)]
        hit = [rx for rx in c.get("forbid", []) if re.search(rx, text)]
        mark = "✔" if not miss and not hit else "✘"
        print(f"{mark} {n}줄 {c.get('prompt', '')[:40]}")
        for rx in miss:
            print(f"    expect 불일치 {rx}")
        for rx in hit:
            print(f"    forbid 일치   {rx}")
    return 1 if bad else 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--try", nargs=2, metavar=("스킬", "답파일"), dest="try_")
    a = ap.parse_args(argv)
    if a.try_:
        return try_answer(a.repo, *a.try_)
    bad = lint(a.repo)
    for b in bad:
        print(b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
