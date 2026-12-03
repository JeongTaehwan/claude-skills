#!/usr/bin/env python3
"""문서에 적힌 경로와 개수가 저장소와 맞는지 검사한다. verify.sh 가 돌린다.

    python3 scripts/check_docs.py                  # 기본 대상 (DOCS)
    python3 scripts/check_docs.py docs/a.md ...    # 지정한 문서만

검사하는 것 두 가지 — 리뷰어가 grep 으로 손수 보던 일이다.
  1. 경로   백틱 안의 경로(`hooks/x.sh`, `scripts/*.py`)가 저장소 루트 기준으로 실제로 있다
  2. 개수   `<glob>` (N개 형태로 적은 숫자가 그 glob 에 걸리는 파일 수와 같다

일부러 없는 경로("아직 없음", "새로 만들 곳")는 ABSENT 에 이유와 함께 적는다.
"""
import glob
import os
import re
import sys

DOCS = ["docs/ai-glossary.md"]

# 문서가 "없다"·"만들 곳"이라고 적은 경로. 생기면 여기서 지운다.
ABSENT = {
    ".mcp.json": "MCP 는 아직 없다고 적은 곳",
    "scripts/*_test.py": "TDD 항목에서 새로 만들 곳",
    "reports/evals/": "scripts/skill-eval.py 가 돌 때 만드는 출력 폴더",
}

TICK = re.compile(r"`([^`\s]+)`")
COUNT = re.compile(r"`([^`\s]+)`\s*\((\d[\d,]*)개")
EXT = (".md", ".py", ".sh", ".json", ".jsonl", ".yml", ".yaml")


def is_path(tok):
    # `CI/CD`·`main/develop`·URL 을 경로로 오인하지 않는다. 확장자도 끝 `/` 도 없는
    # 토큰은 첫 세그먼트가 실제 디렉터리일 때만 경로로 본다.
    if tok.startswith("-") or "(" in tok or "://" in tok:
        return False
    if tok.endswith(EXT) or tok == "Dockerfile":
        return True
    if "/" not in tok:
        return False
    return tok.endswith("/") or os.path.isdir(tok.split("/", 1)[0])


def check(doc):
    bad = []
    for n, line in enumerate(open(doc, encoding="utf-8"), 1):
        for tok in TICK.findall(line):
            if is_path(tok) and tok not in ABSENT and not glob.glob(tok.rstrip("/") or tok):
                bad.append(f"FAIL {doc}:{n} 없는 경로 `{tok}`")
        for pat, num in COUNT.findall(line):
            got, want = len(glob.glob(pat)), int(num.replace(",", ""))
            if got != want:
                bad.append(f"FAIL {doc}:{n} `{pat}` 은 {got}개인데 문서는 {want}개")
    return bad


def main(argv):
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    bad = [b for d in (argv or DOCS) for b in check(d)]
    for b in bad:
        print(b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
