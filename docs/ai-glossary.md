# AI 활용 용어집

이 저장소에서 쓰는 방식을 개발자 용어로 부르기 위한 표다. 용어마다 **뜻 한 줄 / 일상 비유 / 이 저장소에서 이미 하고 있는 곳**을 적었다. 하고 있는 곳이 없으면 "아직 없음", 일부만 하고 있으면 "부분"이라고 적었다.

| 표시 | 뜻 |
|---|---|
| ✅ | 이미 하고 있다 |
| 🟡 | 부분 — 비슷한 것은 있지만 용어가 말하는 형태 그대로는 아니다 |
| ⬜ | 아직 없음 |

## 품질 — 사람이 코드를 안 봐도 기계가 잡게

### CI/CD ✅ CI 는 로컬 · 🟡 원격
- **뜻**: 바꿀 때마다 검사(CI)와 배포(CD)를 사람 손 없이 자동으로 돌리는 것.
- **비유**: 공장 컨베이어 끝의 자동 검수대. 불량은 포장 전에 걸러진다.
- **이 저장소**: `verify.sh` 가 CI 게이트다. `hooks/verify-on-stop.sh` 가 Claude 응답마다 돌리고, `Dockerfile` 빌드 마지막에도 돈다. 배포는 `sync.sh` 를 사람이 직접 돌린다. 원격 CI 는 `.github/workflows/verify.yml` 이 PR 마다 `verify.sh` 를 돌린다. **다만 브랜치 보호에서 필수 검사로 지정하기 전까지는** 실패해도 머지를 막지 못한다.

### 정적 분석 ✅
- **뜻**: 코드를 실행하지 않고 읽기만 해서 규칙 위반·구문 오류를 찾는 것.
- **비유**: 글을 소리 내 읽어 보기 전에 맞춤법 검사기부터 돌리는 것.
- **이 저장소**: `plugins/eng-toolkit/skills/skill-forge/scripts/lint_skills.py` (스킬 규약·글자 수), `verify.sh` 의 파이썬 `ast`·JSON·`sh -n` 구문 검사, `plugins/eng-toolkit/skills/project-structure/scripts/structure_scan.py` (순환 의존·경계 위반), `plugins/eng-toolkit/skills/env-divergence/scripts/env-diff.py` (환경변수 분기).

### 테스트 피라미드 🟡
- **뜻**: 빠르고 싼 단위 테스트를 가장 많이, 느리고 비싼 전 구간(E2E) 테스트를 가장 적게 두는 배분.
- **비유**: 건강검진 — 혈압·체온은 매번 재고, 내시경은 가끔 한다.
- **이 저장소**: 층은 있다 — 회귀 테스트 `plugins/eng-toolkit/skills/software-reference-library/scripts/find_test.py`·`plugins/eng-toolkit/skills/project-structure/scripts/structure_scan_test.py`, 훅 동작 테스트(`verify.sh` 의 "가드 훅 동작"), 모델을 실제로 부르는 `scripts/skill-eval.py`, 사람이 눌러 보는 인수 테스트 `plugins/eng-toolkit/skills/role-isolation-pipeline/templates/docs/test-cases.md`. 다만 `scripts/` 의 파이썬 파일(`scripts/audit.py`·`scripts/dashboard.py`·`scripts/skill-eval.py`·`scripts/skill-usage.py`·`scripts/token-usage.py`)과 `plugins/eng-toolkit/skills/skill-forge/scripts/lint_skills.py` 에는 단위 테스트가 없어 바닥이 얇다.

### 수용 기준 (Acceptance Criteria) ✅
- **뜻**: "이게 되면 완료"를 참·거짓으로 판정할 수 있게 미리 적어 둔 조건.
- **비유**: 인테리어 맡길 때 "콘센트 4개, 바닥 수평 오차 2mm 이내"라고 계약서에 적는 것.
- **이 저장소**: `plugins/eng-toolkit/skills/role-isolation-pipeline/templates/docs/requirements.md` ("한 줄에 하나씩, 참·거짓을 판정할 수 있는 문장"), 그 기준으로 검증 AI가 뽑는 `plugins/eng-toolkit/skills/role-isolation-pipeline/templates/docs/test-cases.md`.

### TDD (테스트 주도 개발) ⬜
- **뜻**: 실패하는 테스트를 먼저 쓰고, 그걸 통과시키는 최소 코드를 쓰고, 정리하는 순서로 개발하는 것.
- **비유**: 시험 문제를 먼저 받아 놓고 공부하는 것.
- **이 저장소**: 아직 없음. 인수 테스트 문서(`plugins/eng-toolkit/skills/role-isolation-pipeline/templates/docs/test-cases.md`)가 구현보다 먼저 나오는 것은 비슷하지만, 코드 수준에서 테스트를 먼저 쓰는 절차는 `plugins/eng-toolkit/agents/developer.md` 나 `plugins/eng-toolkit/skills/role-isolation-pipeline/SKILL.md` [5] 단계에 없다.

### Spec-driven development (명세 주도 개발) ✅
- **뜻**: 코드보다 명세(기획서)를 먼저 확정하고, 구현은 그 명세를 옮기는 일로 만드는 방식.
- **비유**: 설계도 승인이 나야 착공한다.
- **이 저장소**: `plugins/eng-toolkit/skills/project-flow/` (구조 → 기획서 → 프로토타입 → 구현), `plugins/eng-toolkit/skills/role-isolation-pipeline/SKILL.md` 의 게이트 0·A ("승인 전엔 테스트 케이스 안 뽑음", "BLOCKER 0 이어야 구현 시작").

### 작은 PR ⬜
- **뜻**: 한 PR 에 한 가지 변경만 담아 리뷰어가 끝까지 읽을 수 있는 크기로 유지하는 것.
- **비유**: 택배를 한 상자에 몰아넣지 않고 품목별로 나눠 보내면 파손 확인이 쉽다.
- **이 저장소**: 아직 없음. 파이프라인이 "기능 하나씩" 돌긴 하지만 diff 크기를 재거나 막는 장치는 없다.

## AI 다루기 — 모델에게 무엇을 어떻게 주나

### 컨텍스트 엔지니어링 ✅
- **뜻**: 모델이 보는 창(컨텍스트)에 무엇을, 언제, 얼마나 올릴지 설계하는 것. 프롬프트 문장 다듬기보다 한 단계 위다.
- **비유**: 회의 전에 자료를 통째로 주지 않고 오늘 안건에 필요한 쪽만 뽑아 주는 것.
- **이 저장소**: description 350자·본문 9,000자 상한(`plugins/eng-toolkit/skills/skill-forge/references/conventions.md`, `plugins/eng-toolkit/skills/skill-forge/scripts/lint_skills.py --budget`), 단계별로 쪼갠 `plugins/eng-toolkit/skills/*/references/`, 색인을 읽지 않고 검색하는 `plugins/eng-toolkit/skills/software-reference-library/scripts/find.py`, 통과하면 한 글자도 안 내는 `hooks/verify-on-stop.sh`, 1,500자 상한의 `memory/CLAUDE.md`.

### RAG (검색 증강 생성) 🟡
- **뜻**: 답하기 전에 외부 자료를 검색해 관련 조각만 컨텍스트에 붙여 주는 방식.
- **비유**: 오픈북 시험 — 다 외우지 않고 필요한 쪽을 찾아 펴 본다.
- **이 저장소**: `plugins/eng-toolkit/skills/software-reference-library/scripts/find.py` 가 레퍼런스 항목(`plugins/eng-toolkit/skills/software-reference-library/references/`)에서 후보를 찾고 `--show --only` 로 필요한 절만 올린다. 임베딩(벡터) 검색이 아니라 키워드·문서빈도 검색이다.

### 멀티에이전트 오케스트레이션 ✅
- **뜻**: 역할이 다른 여러 AI 에이전트에게 일을 나눠 맡기고 순서·병렬을 조율하는 것.
- **비유**: 현장 소장이 목수·전기·도배 기사에게 공정 순서대로 일을 넘기는 것.
- **이 저장소**: 역할 에이전트 `plugins/eng-toolkit/agents/*.md` (9개 · 2026-12-02 기준, 모델은 역할마다 고정), 기획서·프로토타입을 병렬로 돌리는 `plugins/eng-toolkit/skills/project-flow/references/kickoff.md`.

### Tool Use (도구 사용) ✅
- **뜻**: 모델이 직접 계산·검색하지 않고 정해진 도구(함수·스크립트)를 불러 결과만 받는 것.
- **비유**: 암산 대신 계산기를 두드리는 것.
- **이 저장소**: 스킬이 Claude 에게 돌리게 하는 스크립트들 — `plugins/eng-toolkit/skills/project-flow/scripts/repo-map.py`, `plugins/eng-toolkit/skills/env-divergence/scripts/env-diff.py`, `plugins/eng-toolkit/skills/project-structure/scripts/structure_scan.py`, `plugins/eng-toolkit/skills/software-reference-library/scripts/find.py`. 파일을 하나씩 읽는 대신 결과 한 화면만 받는다.

### MCP (Model Context Protocol) ⬜
- **뜻**: AI 앱이 외부 도구·데이터(DB, 슬랙, 깃허브 등)에 붙는 방식을 하나로 맞춘 표준 규격.
- **비유**: 기기마다 다른 충전기 대신 USB-C 하나로 통일하는 것.
- **이 저장소**: 아직 없음. 도구는 전부 셸에서 부르는 파이썬 스크립트이고 MCP 서버 설정(`.mcp.json`)은 없다.

## 검증 — AI 결과를 누가 어떻게 채점하나

### LLM-as-a-Judge 🟡
- **뜻**: 사람 대신 다른 LLM 이 결과물을 채점·리뷰하게 하는 것.
- **비유**: 내 답안을 옆 반 선생님이 채점하는 것.
- **이 저장소**: `plugins/eng-toolkit/skills/role-isolation-pipeline/SKILL.md` 의 [4]·[8] 단계 — 구현과 다른 벤더의 검증 AI 가 테스트 케이스를 뽑고 diff 를 리뷰한다(`plugins/eng-toolkit/skills/role-isolation-pipeline/templates/AGENTS.md`). 반면 `scripts/skill-eval.py` 의 `judge()` 는 LLM 이 아니라 정규식으로 채점한다.

### Evals (평가) ✅
- **뜻**: 정해진 입력 묶음으로 AI 동작을 반복 측정해 좋아졌는지 나빠졌는지 숫자로 보는 것.
- **비유**: 신메뉴를 내기 전 같은 시식단에게 맛 점수를 매번 받는 것.
- **이 저장소**: `evals/*.jsonl` (스킬마다 발동해야 할 요청 2개 + 발동하면 안 될 요청 1개), `scripts/skill-eval.py` (스킬 없음 vs 있음 비교, 결과는 `reports/evals/`), 검색 품질 회귀 `plugins/eng-toolkit/skills/software-reference-library/scripts/find_test.py`.

### Human-in-the-loop ✅
- **뜻**: 자동화 흐름 중간에 사람이 승인·판단하는 지점을 일부러 남겨 두는 것.
- **비유**: 자동 결제라도 큰 금액은 문자 인증을 한 번 더 받는 것.
- **이 저장소**: `plugins/eng-toolkit/skills/role-isolation-pipeline/SKILL.md` 의 [3] 요구사항 승인·[7] 직접 눌러보기·[9] 판단, `plugins/eng-toolkit/skills/skill-forge/SKILL.md` ("만들기는 자동, 켜기는 사람"), `scripts/audit.py` (제안만 하고 지우지 않음), `profiles/` 반영은 사람이 한다.

## 운영 — 막고, 보고, 아끼기

### 가드레일 ✅
- **뜻**: AI 가 해서는 안 되는 행동을 판단에 맡기지 않고 기계적으로 막는 장치.
- **비유**: 도로의 가드레일 — 운전자 실력과 상관없이 낭떠러지로는 못 간다.
- **이 저장소**: `hooks/guard-bash.sh` (보호 브랜치 push·강제 push·`git stash` 차단), `hooks/guard-write.sh` (키·토큰 모양의 값 쓰기 차단), 등록은 `hooks/settings-fragment.json`.

### 옵저버빌리티 (관측성) ✅
- **뜻**: 시스템이 실제로 어떻게 돌고 있는지 로그·지표로 밖에서 볼 수 있게 하는 것.
- **비유**: 자동차 계기판 — 엔진을 열지 않아도 속도·연료·경고등이 보인다.
- **이 저장소**: `hooks/count-usage.sh` (스킬·에이전트 사용 기록), `scripts/skill-usage.py`, `scripts/token-usage.py`, `hooks/record-metrics-on-sessionend.sh` → `reports/token-metrics.jsonl`, `scripts/dashboard.py`, 주간 점검 `scripts/audit.py`.

### 프롬프트 캐싱 🟡
- **뜻**: 매번 똑같이 보내는 앞부분(시스템 프롬프트·도구 정의 등)을 서버가 기억해 두고 싸고 빠르게 재사용하는 것.
- **비유**: 단골집에서 "늘 먹던 걸로" 하면 주문 설명을 처음부터 안 해도 되는 것.
- **이 저장소**: 측정만 한다 — `scripts/token-usage.py` 가 캐시 읽기 비율을 집계한다(수치는 `README.md` 의 기준선 표 참고). 캐시 적중을 높이도록 설계한 곳은 아직 없음. 비용·속도 문제이지 에러를 줄이는 장치는 아니다.

## 아직 없는 것 중 효과 큰 순서 TOP 3

에러를 줄이는 효과 기준이다. MCP·프롬프트 캐싱은 기능·비용 쪽이라 뺐다.

| # | 무엇 | 왜 에러를 줄이나 | 넣으려면 어디를 고치나 |
|---|---|---|---|
| 1 | **원격 CI** | 지금 `verify.sh` 는 훅을 등록한 컴퓨터에서만 자동으로 돌아서, 훅이 없는 곳의 변경은 검사 없이 머지될 수 있다 — PR 마다 서버에서 돌리면 빠짐없이 막힌다. | 워크플로 `.github/workflows/verify.yml` 은 있음. 남은 것: GitHub 브랜치 보호에서 `verify` 를 필수 검사로 지정 |
| 2 | **TDD (테스트 먼저)** | 테스트가 없는 `scripts/*.py`·`plugins/eng-toolkit/skills/skill-forge/scripts/lint_skills.py` 는 고쳐도 깨진 걸 아무도 모른다 — 테스트를 먼저 쓰면 "됐다"가 사람 눈이 아니라 통과로 판정된다. | `plugins/eng-toolkit/agents/developer.md` 와 `plugins/eng-toolkit/skills/role-isolation-pipeline/SKILL.md` [5] 단계에 "실패 테스트 먼저" 추가, `scripts/*_test.py` 를 만들고 `verify.sh` 에 단계 추가 |
| 3 | **작은 PR** | diff 가 작을수록 리뷰어(사람·검증 AI 모두)가 끝까지 읽어서 놓치는 결함이 줄어든다. | 1번의 CI 워크플로나 `verify.sh` 에 main 대비 변경 줄 수 상한 검사 추가, 넘으면 쪼개라고 실패 |
