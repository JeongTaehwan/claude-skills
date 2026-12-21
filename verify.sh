#!/bin/sh
# 이 저장소의 검증. verify-on-stop.sh 훅이 이 파일을 찾아서 돌린다.
# 직접 돌려도 된다:  ./verify.sh
#
# '==> 이름' 줄이 단계 표시다. 훅이 실패했을 때 마지막 것을 실패 단계로 보고한다.
#
# 훅이 **응답마다** 이걸 부르므로 속도가 곧 매 턴의 지연이다. python3 기동만
# 50ms 라 파일마다 새로 띄우면 그것만으로 0.5초가 된다. 검사를 한 번에 모은다.
set -e
cd "$(dirname "$0")"

echo "==> 구문 (python · json)"
python3 - <<'PY' || exit 1
import ast, glob, json, sys

bad = []
for pat in ("scripts/*.py", "plugins/eng-toolkit/skills/*/scripts/*.py"):
    for f in sorted(glob.glob(pat)):
        try:
            ast.parse(open(f, encoding="utf-8").read())
        except SyntaxError as e:
            bad.append(f"FAIL 구문 오류 {f}:{e.lineno} {e.msg}")

for pat in (".claude-plugin/marketplace.json", "plugins/*/.claude-plugin/plugin.json",
            "hooks/*.json", "profiles/*.json"):
    for f in sorted(glob.glob(pat)):
        try:
            json.load(open(f, encoding="utf-8"))
        except ValueError as e:
            bad.append(f"FAIL 잘못된 JSON {f}: {e}")

for line in bad:
    print(line)
sys.exit(1 if bad else 0)
PY

echo "==> 스킬 규약 (페르소나 · 코드 예시 · 프롬프트 무게)"
python3 plugins/eng-toolkit/skills/skill-forge/scripts/lint_skills.py . || exit 1

echo "==> 평가 케이스 (evals/*.jsonl)"
python3 plugins/eng-toolkit/skills/eval-authoring/scripts/lint_evals.py . || exit 1

echo "==> 셸 구문"
for f in sync.sh verify.sh hooks/*.sh; do
  [ -e "$f" ] || continue
  sh -n "$f" || { echo "FAIL 구문 오류: $f"; exit 1; }
done

echo "==> 측정 기록 로그"
python3 - <<'PY' || exit 1
import json, os, sys
p = "reports/token-metrics.jsonl"
if not os.path.exists(p):
    sys.exit(0)
bad = 0
for i, line in enumerate(open(p, encoding="utf-8"), 1):
    line = line.strip()
    if not line:
        continue
    try:
        r = json.loads(line)
    except ValueError as e:
        print(f"FAIL {i}줄: {e}"); bad += 1; continue
    for k in ("v", "recorded", "days", "tokens"):
        if k not in r:
            print(f"FAIL {i}줄: '{k}' 없음"); bad += 1
sys.exit(1 if bad else 0)
PY

echo "==> 문서 경로 · 개수"
python3 scripts/check_docs.py || exit 1

echo "==> 가드 훅 동작"
g() { printf '%s' "$2" | CLAUDE_GUARD_OFF=0 sh "hooks/$1" >/dev/null 2>&1 && echo 0 || echo $?; }
[ "$(g guard-bash.sh '{"tool_input":{"command":"git push origin main"},"cwd":"/"}')" = 2 ] || { echo "FAIL guard-bash: main push 를 못 막음"; exit 1; }
[ "$(g guard-bash.sh '{"tool_input":{"command":"git push -u origin feature/x"},"cwd":"/"}')" = 0 ] || { echo "FAIL guard-bash: 피처 브랜치 push 를 막음"; exit 1; }
[ "$(g guard-write.sh '{"tool_input":{"file_path":"/x/a.ts","content":"k=AKIA'"ABCDEFGHIJKLMNOP"'"}}')" = 2 ] || { echo "FAIL guard-write: 키를 못 막음"; exit 1; }
[ "$(g guard-write.sh '{"tool_input":{"file_path":"/x/a.ts","content":"k=process.env.K"}}')" = 0 ] || { echo "FAIL guard-write: 정상 쓰기를 막음"; exit 1; }

echo "==> 레퍼런스 온톨로지"
(cd plugins/eng-toolkit/skills/software-reference-library && python3 scripts/ontology.py check >/dev/null) \
  || { (cd plugins/eng-toolkit/skills/software-reference-library && python3 scripts/ontology.py check | grep FAIL | head -20); exit 1; }

echo "==> 레퍼런스 검색 품질"
(cd plugins/eng-toolkit/skills/software-reference-library && python3 scripts/find_test.py) \
  || { echo "FAIL find_test.py"; exit 1; }

echo "==> 레퍼런스 색인 동기화"
(cd plugins/eng-toolkit/skills/software-reference-library && python3 scripts/build_index.py --check) \
  || { echo "FAIL build_index.py --check"; exit 1; }

echo "==> 구조 스캐너"
python3 plugins/eng-toolkit/skills/project-structure/scripts/structure_scan_test.py \
  || { echo "FAIL structure_scan_test.py"; exit 1; }

echo "==> orca-lead 스크립트"
python3 plugins/eng-toolkit/skills/orca-lead/scripts/quick_report_test.py >/dev/null \
  || { python3 plugins/eng-toolkit/skills/orca-lead/scripts/quick_report_test.py | grep FAIL; exit 1; }
python3 plugins/eng-toolkit/skills/orca-lead/scripts/usage_by_session_test.py >/dev/null \
  || { python3 plugins/eng-toolkit/skills/orca-lead/scripts/usage_by_session_test.py | grep FAIL; exit 1; }

echo "==> 통과"
