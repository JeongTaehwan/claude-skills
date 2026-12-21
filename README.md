# taehwan-skills

개인 Claude Code 스킬 모음. 이 저장소가 **원본**이고, 각 컴퓨터의 `~/.claude/`는 여기서 받아간 사본이다.

## 한눈에

| 층 | 무엇 | 어디 |
|---|---|---|
| 흐름 | 구조 → 질문 → 기획서 + 프로토타입 → 로드맵 → 구현, 기존 프로젝트는 분석부터 | `project-flow` |
| 총괄 | 여러 프로젝트의 할 일 찾기 → Orca 워커로 병렬 → MR 모아 보고. 상시 운영은 세팅 · 승인 머지 · 장애 · 자동화 · 토큰 reference 5개 | `orca-lead` (회사 맥은 `profiles/company.json`) |
| 성장 | 근거 있는 매출 아이디어 + 마케팅 플레이북 53개(MIT, marketingskills) | `growth-ideas` |
| 판단 | 구현 전 설계, 프로젝트 구조·모듈 경계, 역할 분리 구현, 환경 차이, 저속 네트워크, 브랜치 동기화·MR 충돌 | 스킬 7개 |
| 운영 | 보안·인프라·마케팅 최소선 | `security-baseline` · `infra-baseline` · `marketing-growth` |
| 근거 | 10개 도메인 1차 자료 536개, 전부 코드 예시 포함. 개념 147개·관계 5종의 온톨로지 | `software-reference-library` |
| 분업 | 역할마다 모델이 고정된 에이전트 9개 | `plugins/eng-toolkit/agents/` |
| 강제 | 판단 없이 막을 규칙은 훅으로 | `hooks/` |
| 수명 | 사용 횟수 집계, 스킬 자동 생성, 평가 케이스 작성, 모델별 0 베이스 가지치기 | `skill-forge` · `eval-authoring` · `profiles/` · `evals/` |
| 화면 | 위 숫자를 탭으로 보는 단일 HTML | `scripts/dashboard.py` |

이 방식들을 개발자 용어(CI/CD·Evals·가드레일 등 18개)로 부르는 법과 이 저장소의 해당 파일은 [docs/ai-glossary.md](docs/ai-glossary.md).

15개 보완 항목을 무엇을 어디에 했는지로 정리한 것은 [docs/improvement-plan.md](docs/improvement-plan.md).

## 작성 규약 — 모든 스킬이 지킨다

- **페르소나** — 본문 첫 절. 너는 누구 / 상대는 누구 / 무엇을 중시
- **코드 예시** — 절차를 말로만 쓰지 않는다. 레퍼런스 536개도 전부
- **가볍게** — description 350자, 전체 합 4,200자, 본문 9,000자 상한. 단계별 상세는 `references/` 에 주제 하나씩
- **판단 없는 금지는 훅으로**

`verify.sh` 가 `skill-forge/scripts/lint_skills.py` 로 이걸 검사한다. 규약 전문은 `skill-forge/references/conventions.md`.

```bash
python3 plugins/eng-toolkit/skills/skill-forge/scripts/lint_skills.py . --budget   # 매 턴 실리는 글자 수
```

## 들어있는 것

### `project-flow` (스킬)
새 프로젝트나 큰 기능의 진입점. **0 기존 프로젝트 분석 → 1 구조 → 2 기획서 초안 + 질문 → 3 기획서 + 프로토타입 → 4 로드맵·투두 → 5 기능 구현**. 단계마다 산출물이 `docs/` 파일로 남고, 각 단계는 메인 세션이 아니라 역할 에이전트가 쓴다.

- **질문 15개는 기획서가 있을 때만.** 기획서가 없으면 묻지 않고 구조·기획서 초안부터 만든 뒤, 그 초안의 `[미정]` 만 BLOCKER 부터 묻는다
- **질문이 끝나면 기획서와 프로토타입이 같이 나온다.** "정리해줘"를 기다리지 않고 `planner`(기획서 반영) ∥ `prototyper`(눌러 보는 화면)를 병렬로 돌려 한 메시지로 낸다. 프로토타입은 빌드 없이 열리는 `prototype/index.html` 이 기본이고, 화면마다 요구사항 ID, 남은 `[미정]` 은 빨간·회색 배지로 표시된다. 승인은 사람이 눌러 본 뒤에 받는다 — 글만 읽고는 빠진 화면이 안 보이기 때문이다 (`references/kickoff.md`)
- 기존 코드가 있으면 `scripts/repo-map.py` 가 지도(언어·진입점·라우트·스키마·검사 명령 후보)를 한 화면으로 낸다. 파일을 하나씩 열지 않는다
- `repo-map.py --stage` 는 지금 몇 단계인지와 BLOCKER 수만 낸다 — 메인 세션이 문서를 통째로 읽지 않고 다음 단계를 고른다

### 역할 에이전트 9개 (`plugins/eng-toolkit/agents/`)

| 에이전트 | 모델 | 맡는 것 |
|---|---|---|
| `planner` | opus | 구조·기획서 초안·미정 질문 |
| `architect` | opus | 스택 비교·데이터 모델·결정 제안 |
| `developer` | opus | 승인된 기획서 구현 + 기계 검사 |
| `researcher` | sonnet | 출처 달린 조사 |
| `ux-designer` | sonnet | 흐름·상태별 문구 |
| `prototyper` | sonnet | 눌러 보는 프로토타입 |
| `analyst` | sonnet | 기존 프로젝트 분석 |
| `doc-reviewer` | sonnet | 문서 모순 지적 (고치지 않음) |
| `scribe` | haiku | 미정 병합·집계·색인 |

**메인 세션은 직접 쓰지 않고 맡긴다.** 메인이 opus 로 돌면 집계 같은 기계적 일까지 opus 값을 낸다. 모델은 버전이 아니라 별칭(`opus`/`sonnet`/`haiku`)으로 적어 새 모델이 나와도 파일을 고치지 않는다. 실험 기능인 에이전트 팀(`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`)을 켜면 같은 정의가 팀메이트로도 쓰인다.

### `security-baseline` · `infra-baseline` · `marketing-growth` (스킬)
레퍼런스 라이브러리에 보안·인프라·마케팅 도메인은 있었지만 **언제 무엇을 점검하는지**가 없었다. 셋 다 같은 모양이다 — 게이트(연다/안 연다), 점검 표, 코드 예시, 근거를 찾을 `find.py --domain` 경로.

- 보안: 비밀값 → 서버 측 인가 → 입력 경로 → 세션 → 의존성 → 업로드·웹훅 → 로그. **고칠 것은 5개 이하로**
- 인프라: 출시 전 여섯 줄 — 명령 하나 배포, 5분 롤백, 외부 헬스체크, 요청 ID 로그, 복원해 본 백업, 예산 알림
- 마케팅: 지표 하나 → 트래킹 플랜(코드로 강제) → 포지셔닝 한 문장 → SEO 기본 → 표본 계산 → UTM

### `skill-forge` (스킬)
반복되는 요청을 이 규약에 맞는 새 스킬로 만든다. `skill-candidates.py` 가 세션 기록에서 **스킬이 안 뜬 반복 요청**(세션 2개 이상, 3회 이상)을 찾고, `new-skill.py` 가 뼈대와 평가 케이스를 만든다. **만들기는 자동이지만 켜기는 사람이 한다.** 판단이 필요 없는 금지 규칙이면 스킬 대신 훅을 만들라고 돌려보낸다.

### `implementation-design` (스킬)
구현 요청을 받았을 때 첫 번째로 떠오른 방법을 그냥 쓰지 않게 하는 절차. 게이트 3개(무제한 순회 / 공유 상태 쓰기 / 되돌리기 비싼 변경) 중 하나라도 걸릴 때만 발동하고, 나머지는 조용히 지나간다.

핵심은 **분석을 출력하지 않는 것**이다. 정상 동작은 코드만 나오고 설명이 없는 상태다.

### `project-structure` (스킬)
프로젝트·모듈 구조를 정하거나 고치는 절차. 새 골격, 새 최상위 모듈, 두 모듈 사이의 첫 import, 순환·비대한 공통 폴더·"어디 둬야 하나"에서 발동하고, 기존 모듈 안에 파일을 하나 더 두는 일반 구현은 지나간다.

핵심은 **경계는 강제되지 않으면 사라진다**는 것이다. 그래서 산출물은 항상 *트리 + 의존 규칙 + 그 규칙을 CI 에서 깨지게 하는 설정* 세 가지다. 결정 순서는 최상위 축(무엇이 함께 바뀌는가) → 의존 방향(DAG·안정적인 쪽으로·기능끼리 금지) → 공개 표면 → 공통 모듈의 승격 조건 → 경계를 단단하게 하는 4단계(디렉터리 → lint → 패키지 → 서비스)다.

```
SKILL.md                    절차와 출력 계약
references/layouts.md       스택별 기본 골격 (React·Next.js·Nest·Spring·FastAPI/Django·Go·모노레포·Android)
references/enforcement.md   스택별 강제 도구와 최소 설정, 기존 위반을 얼리는 법
references/smells.md        증상 → 확인 → 원인 → 처방 진단표
scripts/structure_scan.py   import 그래프와 git 이력으로 구조를 잰다
```

`structure_scan.py` 는 JS/TS(tsconfig 경로 별칭·워크스페이스 패키지 포함)·Python·Go·Java/Kotlin 의 import 를 읽어 **판단을 바꾸는 신호만** 낸다 — 모듈 사이 순환과 끊을 간선, 공통 모듈이 기능을 import 하는 곳, index 를 우회한 내부 import, 한 모듈만 쓰는 공통 파일, 그리고 git 이력의 변경 결합(커밋당 모듈 수, import 없이 같이 바뀌는 쌍). `.structure-rules` 에 deny 규칙을 적고 `--fail-on cycle,rule` 로 CI 에 걸 수도 있다.

```bash
python3 plugins/eng-toolkit/skills/project-structure/scripts/structure_scan.py ../shop-api
python3 plugins/eng-toolkit/skills/project-structure/scripts/structure_scan.py . --root src --depth 2
```

근거 자료는 스킬 안에 두지 않고 `software-reference-library` 의 설계·개발 도메인(클린 아키텍처, Screaming Architecture, Vertical Slice, Conway, 모듈러 모놀리스, FSD, 모노레포, dependency-cruiser·ArchUnit·import-linter·Spring Modulith·packwerk 등 24개)을 지목한다.

### `software-reference-library` (스킬)
기획·설계·개발·디자인·QA·테스트·성능·보안·인프라·마케팅 **10개 도메인의 레퍼런스 536개**. 링크 목록이 아니라 **항목마다 파일 하나**이고, 각 파일에 이런 게 들어 있다.

- **페르소나** — 누가 어떤 상황에서 이걸 드는가. 자료 이름을 몰라도 처한 상황으로 찾게 하는 검색 키다
- **이럴 때 연다 / 이럴 땐 아니다** — 뒤엣것이 오용을 막는다. 인접한 다른 자료를 정확히 지목한다
- **무엇이 들어있나 / 인용 포인트** — 목차가 아니라 그 자료가 실제로 주장하는 것
- **코드 예시** — 그 자료의 주장을 실행으로 옮긴 최소 코드와 "이 코드가 감추는 것" 한 줄

```
references/<도메인>/<slug>.md    항목 하나
scripts/find.py                  찾는 도구 — Claude 는 이걸 쓴다
references/<도메인>/_index.md    도메인 전체 표 (사람이 GitHub 에서 훑는 용)
INDEX.md                         536개 전체 목록 (사람용 — build_index.py 가 만든다)
```

### 색인은 읽지 않고 검색한다

색인을 **읽어서** 훑으면 도메인 하나가 6천~2만7천 토큰, `INDEX.md` 는 11만 토큰이 컨텍스트에 올라간다. 한 번 올라간 것은 세션이 끝날 때까지 매 턴 다시 읽히고, **항목이 늘면 그 비용도 같이 는다.** 그래서 훑기를 스크립트로 내렸다.

```bash
cd plugins/eng-toolkit/skills/software-reference-library
python3 scripts/find.py "리뷰가 취향 싸움이 된다"          # 상황으로 후보 8건
python3 scripts/find.py "느린 3G 이미지" --domain performance
python3 scripts/find.py --show <slug> --only 인용,아니다   # 필요한 절만
python3 scripts/find_test.py                              # 검색 품질 회귀
python3 scripts/build_index.py                            # 항목 추가 뒤 사람용 색인 다시 만들기
```

사람용 색인(`_index.md`, `INDEX.md`)은 손으로 고치지 않는다 — `build_index.py` 가 항목 파일에서 만들고 `verify.sh` 가 어긋남을 잡는다.

Claude 는 설치본 경로(`~/.claude/skills/software-reference-library/scripts/find.py`)로 부른다 — 세션의 작업 디렉터리는 사용자 프로젝트라 상대경로가 안 통한다.

| 조회 한 번 | 지금 | find.py |
|---|---|---|
| 도메인 색인 | 6,093 ~ 27,024 | 0 |
| 검색 결과 | – | 1,291 |
| 항목 2건 | 4,454 | 1,196 (발췌) |
| **합계** | **10,547 ~ 31,478** | **2,487** |

항목이 536개에서 2000개가 돼도 이 값은 그대로다. **스크립트가 파일 1.4MB 를 훑는 건 공짜이고, Claude 가 읽는 것만 비싸다.**

색인 파일을 따로 만들지 않고 항목 536개를 매번 직접 읽는다. 밀리초 단위이고, 무엇보다 **색인이 본문과 어긋날 수 없다** — 항목을 추가해도 다시 만들 것이 없다.

한국어는 조사가 붙어 정확히 일치하지 않는다("리뷰가" vs "리뷰를"). 정확히 → 조사 떼고 → 앞부분만 순서로 낮춰가며 맞추고, 흔한 단어는 문서빈도로 깎는다. 다만 **드문 것과 의미 있는 것은 다르다** — "막고"(15/512)나 "싶다"(64/512)는 드물어서 오히려 가점을 받고 정작 "멱등"을 눌렀다. 그래서 서술어는 질의에서 걸러낸다.

| 도메인 | 개수 | 다루는 것 |
|---|---|---|
| 기획 planning | 48 | 디스커버리, PRD, 우선순위, 지표, 실험 |
| 설계 architecture | 64 | 패턴, 분산 시스템, DDD, 고전 논문, 프로젝트 구조·모듈 경계·모노레포 |
| 개발 development | 94 | 리뷰, 리팩터링, 언어, 데이터베이스, 국내 테크블로그, 경계 강제 도구·언어별 레이아웃 |
| 디자인 design | 29 | 디자인 시스템, 접근성, 타이포, UX 원칙 |
| QA qa | 30 | 전략, 탐색적 테스트, 표준, 프로세스 |
| 테스트 testing | 53 | 도구, 테스트 코드, 기법, 자동화 |
| 성능 performance | 108 | 저속 네트워크 대응, 체감 성능, 측정 |
| 보안 security | 32 | OWASP·NIST, 공급망, 인증·인가, 방어 도구 |
| 인프라 infrastructure | 33 | 쿠버네티스, IaC, 관측성, SRE, 신뢰성 |
| 마케팅 marketing | 45 | 애널리틱스, SEO, 실험, 포지셔닝, 브랜드 연구 |

QA는 *무엇을 어떻게 보증할지 정하는 것*, 테스트는 *실제로 검증하는 것*으로 나눴다.

### 온톨로지 — 레퍼런스를 그래프로

536개 항목을 낱장이 아니라 **종류·관계·개념**으로 묶었다. 정의는 `ontology.json` 한 곳, 관계 데이터는 각 항목 파일이 갖는다.

| 관계 | 어디에 적나 | 수 |
|---|---|---:|
| `about` 항목 → 개념 | front-matter `concepts: [..]` | 632 |
| `see_instead` 이 상황이면 저쪽 | 본문 "이럴 땐 아니다" 링크 (다시 적지 않는다) | 2,668 |
| `opposes` 업계가 갈리는 반대 입장 | front-matter `opposes: [..]` | 4쌍 |
| `supersedes` 지우지 않고 대체 | front-matter `supersedes: [..]` | 0 |
| `broader` 개념 → 상위 개념 | `ontology.json` | 2단계 |

`see_instead` 를 front-matter 에 복사하지 않은 이유는 색인 파일을 두지 않은 이유와 같다 — 두 곳에 적으면 언젠가 어긋난다. `supersedes` 는 지금 0건이지만 자리를 만들어 둔 것이다. 낡은 자료를 지우는 대신 새 항목이 대체를 선언하면, 대체된 쪽은 기본 검색에서 빠지고 기록은 남는다.

```bash
cd plugins/eng-toolkit/skills/software-reference-library
python3 scripts/ontology.py check                       # verify.sh 가 돈다
python3 scripts/ontology.py tree                        # 도메인 → 개념 → 하위 개념, 항목 수
python3 scripts/ontology.py related the-testing-trophy  # 대신 쓸 것·반대 입장·같은 개념
python3 scripts/find.py "깨지는 테스트" --concept flaky-tests
```

개념 어휘는 opus 가 512개의 제목·요약을 보고 짰고, 배정은 sonnet 4개가 나눠 했다. 배정이 애매했던 항목(학습 큐레이션·기업 블로그처럼 주제가 아니라 출처 종류로 묶이는 것)은 넓은 개념에 붙어 있다. 프로젝트 구조 자료 24개를 더하면서 `project-structure`·`boundary-enforcement` 와 그 하위 6개가 추가됐다. 고칠 때는 파일의 `concepts:` 줄만 바꾸면 된다.

### `env-divergence` (스킬)
같은 코드가 환경·배포마다 **에러 없이 조용히** 다른 값으로 돌 때 원인을 찾는 절차. "STAGE에선 되는데 운영에선 안 돼", "앱에선 보이는데 웹에선 안 보여" 같은 상황용.

핵심은 **출력 계약**이다 — 내보내는 건 원인 한 문장 + 근거 한 줄 + 최소 수정뿐이고, 훑은 순서나 배제한 가설은 안 내보낸다. 절차가 낭독되면 지워진다.

- `scripts/env-diff.py` — 환경변수 분기 자동 탐지. 같은 변수의 서로 다른 fallback, 미정의 참조, 정의 위치가 갈린 것, 죽은 설정
- `references/nextjs.md` — Next.js 함정 (버전별 캐시 기본값, SSR/CSR 경계, 미들웨어, TZ·로케일·패키지 버전)

에러 로그가 있거나 브라우저 차이만 있으면 **발동하지 않는다.**

### `role-isolation-pipeline` (스킬)
사람 판단 / 검증 AI(타 벤더) 리뷰 / Claude Code 구현으로 역할을 나누는 10단계 협업 파이프라인. 기획서가 승인된 뒤 **기능 하나를 구현하는 사이클**을 맡는다 — 앞단(구조·기획서·질문 모드)은 `project-flow` 로 옮겼다. 구현과 검증이 같은 모델이면 틀리는 방식도 같아서 검증이 자기확인이 된다는 문제를 벤더 분리로 막는다.

`templates/`에 프로젝트로 복사하는 골격이 들어 있다 — 검증 AI용 `AGENTS.md`, 프로젝트 CLAUDE.md에 붙이는 구현 역할 절, docs 5종(requirements / test-cases / open-questions / decisions / domain).

### `slow-network-ux` (스킬)
느린 인터넷(3G·고지연 모바일망)에서도 화면이 빠르게 보이게 만드는 플레이북. "측정 → 병목 분류(TTFB/렌더 블로킹/무거운 콘텐츠/JS 과다) → 체감 성능 설계 → 적응형 로딩 → 재측정" 절차가 본문이고, 근거 자료는 스킬 안에 두지 않고 `software-reference-library`의 성능 도메인(108개)을 지목한다.

### `main-sync` (스킬)
작업 브랜치(SOLU-XXXX)에 main 을 병합해 최신화하고 충돌을 해결하는 반복 루틴. 다른 세션이 체크아웃을 쓰고 있으면 워크트리로 분리하고, 충돌은 merge base 기준 양쪽 diff 로만 판단한다. 같은 기능이 브랜치와 main 에 중복 구현된 경우 auto-merge 가 충돌 없이 선언 중복을 남기는 함정을 감지하는 것이 핵심. stage·main 직접 push 금지, 커밋·푸시는 명시 요청 시에만.

### `mr-conflict-resolve` (스킬)
develop 대상 MR 충돌 시 `-dev` 브랜치를 만들어 develop 을 병합·해결하고 새 MR 을 올리는 절차. main 기준 브랜치를 develop 에 올릴 때 반복되는 상황용.

### `verify.sh` (검증)
저장소 자체의 검증 — 파이썬·셸·JSON 구문, 측정 로그 형식, 문서에 적힌 경로·개수(`scripts/check_docs.py`), 레퍼런스 검색 품질 회귀, 레퍼런스 색인 동기화, 구조 스캐너 회귀. 아래 Stop 훅이 이 파일을 찾아서 돌린다. **훅이 응답마다 부르므로 속도가 곧 매 턴의 지연이다** — 검사를 python3 몇 번으로 모으고 `find.py` 의 비교를 항목·단어별 한 번 계산으로 바꿔, 스킬 규약·가드 훅 검사를 더하고도 이전보다 3배 빠르다(같은 컴퓨터 기준 1.77초 → 0.56초). 색인 동기화(0.1초)와 구조 스캐너 회귀(0.2초, 대부분 git 픽스처 커밋)가 그 위에 붙는다.

### `verify-on-stop.sh` (훅)
Claude 가 응답을 마칠 때(Stop) 프로젝트의 `verify.sh` 를 돌리고, **실패했을 때만** 실패한 단계와 에러 요약을 되먹이는 훅. 통과하면 아무것도 출력하지 않는다 — Stop 훅의 exit 0 은 stdout 이 컨텍스트에 안 들어가므로 침묵이 토큰을 한 톨도 안 쓴다. 검증 스크립트가 없는 프로젝트에서는 아무 일도 하지 않는다.

### `record-metrics-on-sessionend.sh` (훅)
세션이 끝날 때 그 시점의 토큰 지표를 `reports/token-metrics.jsonl` 에 남긴다. **경로를 박아두지 않는다** — 작업 디렉터리에 `scripts/token-usage.py` 와 `reports/` 가 둘 다 있을 때만 도므로, 이 저장소에서 작업한 세션만 기록되고 다른 프로젝트에서는 아무 일도 하지 않는다.

### `drills/` (훈련)
AI 코드를 비판적으로 검토하는 능력은 예방 스킬로는 안 는다 — Claude 가 먼저 잡아버리면 그 감각을 기를 기회가 없다. 그래서 **먼저 판정하고 그 다음에 답을 보는** 훈련 루프를 뒀다.

재료는 실제 fix 커밋이다. 부모 커밋에 버그, fix 커밋에 정답이 있는 라벨링된 결함 데이터다.

- `money-01-problems.md` — 금액·결제 10문제 (수정 전 코드 + 질문 3개, 정답 없음)
- `money-01-answers.md` — 정답 (무엇이/언제/실제 수정/**왜 놓치기 쉬운가**)
- `money-principles.md` — 이 코드베이스가 반복해서 틀린 것 + 금액 코드의 고정 원칙

규칙 하나 — 세 가지를 **적어놓고** 답을 편다. "어떤 입력에서 드러나나"를 구체적 수치로 못 대면 틀린 것으로 친다.

### `memory/CLAUDE.md`
**플러그인으로 배포되지 않는다.** 스킬은 조건부로 로드되지만 이 파일은 매 세션 무조건 로드되는 계층이라 별도로 설치해야 한다. 구현 게이트, 프로젝트 흐름 라우팅, 팀메이트 규칙만 들어 있고(1,500자 상한), 걸리면 스킬을 읽으라고 넘긴다.

## 설치

### 이 컴퓨터에서 (플러그인 없이 직접)

```bash
./sync.sh
```

`~/.claude/skills/`, `~/.claude/agents/`, `~/.claude/hooks/`, `~/.claude/CLAUDE.md`로 복사한다.

```bash
./sync.sh --profile base      # 스킬 0개로 시작 (새 모델 가지치기)
./sync.sh --profile <이름>     # profiles/<이름>.json 에 적힌 것만
./sync.sh --yes               # 묻지 않는다 (도커·CI)
./sync.sh --register-hooks    # settings.json 이 없을 때만 훅 등록까지
```

무엇을 깔았는지 `~/.claude/.claude-skills-manifest` 에 남긴다. 프로필을 바꾸면 **이 저장소가 깐 것 중** 새 프로필에 없는 것만 지운다 — 다른 곳에서 온 스킬은 건드리지 않는다. **편집은 항상 이 저장소에서 하고 `sync.sh`를 다시 돌린다** — `~/.claude/` 쪽을 고치면 다음 sync에 덮어써진다.

훅 스크립트는 복사만 하고 **등록은 하지 않는다.** `settings.json` 은 매 세션 동작을 바꾸는 파일이라 자동으로 건드리지 않는다 — 아래 「검증 훅 켜기」를 보라.

### 다른 컴퓨터에서 (플러그인으로)

private 저장소이므로 그 컴퓨터도 GitHub 인증이 되어 있어야 한다 (`gh auth login` 또는 SSH 키).

```bash
git clone https://github.com/JeongTaehwan/claude-skills.git
cd claude-skills && ./sync.sh
```

또는 Claude Code 마켓플레이스로 등록해서 쓸 수도 있다 — 이 저장소가 `.claude-plugin/marketplace.json`을 갖고 있으므로 마켓플레이스로 추가한 뒤 `eng-toolkit` 플러그인을 설치하면 스킬 14개와 에이전트 9개가 따라온다(플러그인 에이전트는 `eng-toolkit:planner` 처럼 불린다). 이 경로에서도 `memory/CLAUDE.md`는 별도로 복사해야 한다.

### 도커로

```bash
docker build -t claude-skills .                                   # 전부
docker build -t claude-skills:base --build-arg PROFILE=base .     # 0 베이스
docker run -it --rm -e ANTHROPIC_API_KEY -v "$PWD":/workspace claude-skills
docker compose run --rm eval --model claude-opus-5-5 --dry-run    # 가지치기 평가 계획
```

컨테이너 안은 새 집이라 덮을 설정이 없으므로 **훅 등록까지 자동으로 한다.** 호스트의 `~/.claude` 는 건드리지 않는다. 빌드 마지막에 `verify.sh` 가 돌아서 규약을 어긴 상태로는 이미지가 안 만들어진다.

## 제거

```bash
./sync.sh --uninstall          # 이 저장소가 깐 스킬·에이전트·훅만 지운다
rm ~/.claude/CLAUDE.md         # 다른 내용이 섞였을 수 있어 직접
```

훅을 등록했다면 `~/.claude/settings.json` 의 `hooks` 항목도 지운다.

## 실제로 쓰이고 있는지 확인

```bash
python3 scripts/skill-usage.py                       # 전체 스킬 발동 횟수
python3 scripts/skill-usage.py implementation-design # 상세 + 직전 요청
python3 scripts/skill-usage.py implementation-design --days 7
```

세션 기록(`~/.claude/projects/*/*.jsonl`)에서 `Skill` 도구 호출과 `SKILL.md` 직접 읽기를 집계한다.
'직전 요청'을 훑으면서 **발동한 건들이 발동할 만했는지**, 그리고 발동하지 않은 구현 요청 중에
**발동했어야 할 게 있었는지**를 보면 된다.

CLAUDE.md가 로드됐는지는 Claude에게 직접 물으면 된다 — "파일 읽지 말고 지금 컨텍스트에 있는
CLAUDE.md 내용 말해봐". 읽지 않고 답하면 로드된 것이다.

### 자주 쓰는 순위 — 훅 로그로 즉시

```bash
python3 scripts/skill-usage.py --rank            # 스킬·역할 에이전트 사용 순위 + 설치됐는데 0회
python3 scripts/skill-usage.py --rank --days 30
```

`count-usage.sh` 훅이 스킬·에이전트가 쓰일 때마다 `~/.claude/usage-log.jsonl` 에 한 줄 남긴다. 세션 기록 전체를 훑지 않아 즉시 끝난다. 훅을 등록하지 않았으면 세션 기록으로 센다.

## 대시보드 — 화면으로 보기

```bash
python3 scripts/dashboard.py --open          # ~/.claude/skill-audit/dashboard.html 을 만들고 연다
python3 scripts/dashboard.py --days 30 --open
python3 scripts/dashboard.py --demo --out /tmp/demo.html   # 기록이 없을 때 화면 모양만
```

| 탭 | 보여주는 것 | 데이터 |
|---|---|---|
| 개요 | 사용 횟수·후보 수·매 턴 글자·온톨로지 규모, 일별 사용 | 아래 전부 |
| 사용 순위 | 스킬·역할 에이전트 막대, 설치됐는데 0회 | `count-usage.sh` 로그 (없으면 세션 기록) |
| 스킬 후보 | 스킬이 안 뜬 반복 요청 묶음, 만들 명령 | `skill-candidates.py` 와 같은 함수 |
| 온톨로지 | 개념 트리 → 항목 목록 → 항목의 관계, 도메인 사이 연결표 | `ontology.json` + 항목 파일 |
| 프롬프트 무게 | 매 턴 실리는 글자와 상한 | `lint_skills.py` 와 같은 상한 |
| 모델·프로필 | 모델 레지스트리, 프로필, 평가 리포트 | `profiles/`, `reports/evals/` |

파일 하나에 데이터를 넣어 만들어서 서버도 외부 스크립트도 없이 오프라인에서 열린다. **기본 위치가 저장소가 아니라 `~/.claude` 인 이유는 사용 기록이 개인 데이터라서다** — git 에 올리지 않는다. 주간 점검이 매주 새로 만든다.

## 모델별 스킬 구성 — 0 베이스 가지치기

모델이 좋아지면 예전 모델의 약점을 메우려고 만든 스킬이 소음이 된다. 그래서 **새 모델은 스킬 0개(`profiles/base.json`)에서 시작해**, 붙였을 때 실제로 나아지는 스킬만 남긴다.

```
profiles/base.json      스킬 0개
profiles/full.json      전부
profiles/models.json    모델 ID → 프로필, 평가일
evals/<스킬>.jsonl      발동해야 할 요청 2개 + 발동하면 안 될 요청 1개, expect/forbid 정규식
```

```bash
python3 scripts/skill-eval.py --model <모델> --dry-run          # 계획만 (호출 수)
ANTHROPIC_API_KEY=… python3 scripts/skill-eval.py --model <모델> --repeat 3
```

조건 A(스킬 없음)와 조건 B(그 스킬 하나만)를 빈 설정 디렉터리에서 돌려 이 컴퓨터의 다른 스킬·CLAUDE.md 가 섞이지 않게 한다. B 가 A 보다 나으면서 오발동이 0이면 "유지", 아니면 "빼기 후보". 그래서 케이스의 `expect` 는 스킬 없이도 나오는 말이면 아무것도 재지 못한다 — 케이스 쓰는 법은 `eval-authoring` 스킬, 형식 검사는 `verify.sh` 의 "평가 케이스" 단계(`lint_evals.py`)가 맡는다. 결과는 `reports/evals/` 에 남고 **프로필 반영은 사람이 한다.** 주간 점검이 새 모델을 찾으면 `models.json` 에 base 로 등록하고 계획을 리포트에 붙인다. 호출마다 비용이 들어 실행은 자동으로 하지 않는다.

## 토큰이 어디로 갔는지 보기

```bash
python3 scripts/token-usage.py                 # 전체
python3 scripts/token-usage.py --days 7        # 최근 7일
python3 scripts/token-usage.py --top 3         # 상위 세션 3개만 상세
python3 scripts/token-usage.py --project orbit # 프로젝트 필터
python3 scripts/token-usage.py --sort output   # 출력 토큰 기준 정렬
```

`skill-usage.py`와 같은 `~/.claude/projects/*/*.jsonl` 를 읽어 `usage` 필드를 집계한다.
세션별·프로젝트별·일별 합계, 상위 세션의 특징(가장 큰 단일 응답, 반복 호출, 도구 결과 총량),
그리고 스킬 발동 세션 대 미발동 세션의 평균을 낸다. 발동 판정은 `skill-usage.py` 의
`scan()` 을 import 해서 그대로 쓴다 — 판정 로직이 두 벌이 되면 두 리포트가 갈린다.

**한 번의 API 응답이 jsonl 에는 여러 줄로 쪼개져 기록된다.** thinking 블록 한 줄,
tool_use 블록 한 줄씩이고 **각 줄이 같은 `usage` 객체를 통째로 복사해 갖는다.**
그냥 더하면 두 배가 나오므로 `message.id` 로 중복을 제거한다. 세션 재개·포크로 같은
응답이 다른 파일에 복제되는 경우도 있어서 제거는 파일 단위가 아니라 전역으로 한다.
리포트 머리의 '중복 제거' 줄이 이렇게 걷어낸 수다.

**제안은 하지 않는다.** 무엇을 줄일지는 숫자를 보고 사람이 정한다.

### 잰 것을 남긴다

```bash
python3 scripts/token-usage.py --record --note "무엇을 바꿨는지"
python3 scripts/token-usage.py --days 14 --record --note "..."
python3 scripts/token-usage.py --trend          # 남긴 것의 추이
```

`SessionEnd` 훅을 등록해 두면 **이 저장소에서 작업한 세션이 끝날 때마다 자동으로** 두 줄(전체 기간 + 최근 14일)이 쌓인다. 위 명령은 그 사이에 직접 남기고 싶을 때 쓴다.

`reports/token-metrics.jsonl` 에 한 줄씩 덧붙인다. **지우거나 고쳐 쓰지 않는다** —
같은 날 같은 창으로 여러 번 돌렸으면 `--trend` 가 마지막 것만 보여주고 원본 줄은
남는다. **창(`--days`)을 반드시 함께 남긴다.** 최근 7일 수치와 전체 기간 수치는
비교 대상이 아니라서, 창을 모르면 나중에 둘을 나란히 놓고 틀린 결론을 낸다.

보는 축은 둘이다 — **응답 1회가 다시 읽는 컨텍스트**와 **바닥값**(시스템 프롬프트
+ 도구 정의 + 스킬 description + CLAUDE.md). 합계는 그 기간에 얼마나 일했는지에
좌우되므로 그것만 보고 좋아졌다/나빠졌다를 판단하지 않는다.

바닥값은 세션의 첫 응답이 아니라 **최솟값**으로 잡는다. `--days` 로 자르면 첫
응답이 이미 커져 있는 세션이 섞여서 첫 값이 바닥이 아니다.

**2026-08-23 기준선** (전체 기간, 세션 30개 · 응답 3,603개)

| | |
|---|---|
| 합계 | 1,216.9M (캐시읽기가 98.5%) |
| 응답 1회당 컨텍스트 | 중앙값 286,743 · 상위10% 685,794 · 최대 999,602 |
| 바닥값 | 29,346 × 응답 3,603개 = 105.7M (9%) |
| 턴당 증가 중앙값 | 989 |

한 턴이 더하는 양은 작다. **비용은 그게 이후 모든 턴에서 다시 읽히기 때문에**
세션 턴 수에 제곱으로 붙는다. 이 저장소가 지금까지 손댄 것(라이브러리 조회를
1/12로)은 턴당 증가를 줄인 것이지 턴 수를 줄인 게 아니다.

## 주간 점검

**2층**으로 돈다.

| 층 | 무엇이 | 언제 | 앱이 닫혀 있어도? |
|---|---|---|---|
| 기계 | OS 스케줄러 → `audit.py` | 월 09:17 | **돈다** |
| 판단 | 앱 스케줄 작업 | 월 09:24 | 안 돈다 (다음에 열 때 이어받음) |

기계 층은 컴퓨터마다 스케줄러가 다르고 **둘 다 `scheduled/` 에 있다.**

```bash
# macOS
cp scheduled/com.jeongtaehwan.claude-skills.weekly-audit.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.jeongtaehwan.claude-skills.weekly-audit.plist

# Linux · WSL
cp scheduled/weekly-audit.service scheduled/weekly-audit.timer ~/.config/systemd/user/
systemctl --user daemon-reload && systemctl --user enable --now weekly-audit.timer
```

놓친 실행은 양쪽 다 이어서 돈다 — launchd 는 깨어날 때, systemd 는 `Persistent=true` 로 다음 부팅 때. **WSL 은 켜져 있는 시간이 들쭉날쭉해서 이 옵션이 없으면 그 주가 통째로 조용히 빠진다.**

기계 층은 링크 썩음·GitHub 저장소 archived/정체·스킬 발동 횟수를 본다.
판단 층은 그 리포트를 읽고 새 모델·Claude Code 변경 같은 외부 변화를 확인한 뒤
결과를 저장소로 보관한다.

### 왜 저장소가 아니라 `~/.claude` 를 보나

**macOS 사정에서 나온 규약이다.** macOS 는 `~/Documents` 를 TCC 로 보호한다.
**launchd 가 띄운 프로세스는 권한 요청 대화상자조차 못 띄우고 그냥 EPERM 을 받는다**
— 저장소를 직접 보게 두면 매주 조용히 실패한다.

Linux·WSL 에는 그 제약이 없지만 **같은 규약을 쓴다.** 두 컴퓨터가 리포트를 같은
자리에 두어야 절차 문서가 하나로 유지되고, 저장소 체크아웃 위치가 달라도 상관없어진다.

결정 이력(`state.json`)은 `sync.sh` 가 **없을 때만** 저장소 보관본으로 심는다.
있으면 절대 덮지 않는다 — 그쪽이 원본이고 보관본은 지난주 사본이다. 이게 없으면
새 컴퓨터에서 이미 wontfix 한 항목이 전부 "새로 생김"으로 다시 올라온다.

```
~/.claude/skills/                 점검 대상        (sync.sh 가 복사)
~/.claude/skill-audit/audit.py    점검 도구        (sync.sh 가 복사)
~/.claude/skill-audit/reports/    리포트·state.json — 여기가 원본
reports/                          보관용 사본 (판단 층이 옮겨 git 에 남김)
```

### 직접 돌리기

```bash
python3 scripts/audit.py --out reports    # 저장소에서 (앱·터미널은 Documents 접근 가능)
python3 ~/.claude/skill-audit/audit.py --state ~/.claude/skill-audit/state.json --list
```

`state.json` 에 지난 실행을 기억하므로 **달라진 것만** 보고한다. 매주 같은 목록을
반복하지 않고, 4회 이상 결정 없이 방치된 항목은 따로 올라온다. 결정을 내리면 조용해진다.

```bash
python3 scripts/audit.py --wontfix <키> --note "안 고치는 이유"
python3 scripts/audit.py --ack <키> --note "처리 중인 내용"
```

같은 날 두 번 돌면 연속 횟수가 두 번 올라 '4회 방치' 판정이 앞당겨지므로, 오늘 리포트가
이미 있으면 스크립트가 스스로 건너뛴다 (`--force` 로 무시).

### 자동으로 지우지 않는다

스킬 발동 0회는 '안 쓰였다'와 '안 떴다' 두 가지 뜻이고 이 둘은 그 기간에 무슨 작업을
했는지 알아야 구분된다. archived 저장소도 마찬가지다 — 고전 논문과 완결된 튜토리얼은
갱신될 이유가 없다. 제안만 하고 결정은 사람이 한다.

절차는 `scheduled/weekly-audit.md` 에 있다. 등록된 프롬프트는 그 파일을 읽으라는 한
줄뿐이라, 동작을 바꾸려면 재등록 없이 파일만 고치면 된다.

### 해제

```bash
# macOS
launchctl bootout gui/$(id -u)/com.jeongtaehwan.claude-skills.weekly-audit
rm ~/Library/LaunchAgents/com.jeongtaehwan.claude-skills.weekly-audit.plist

# Linux · WSL
systemctl --user disable --now weekly-audit.timer
rm ~/.config/systemd/user/weekly-audit.{service,timer}
```

앱 스케줄 작업은 사이드바 "Scheduled" 에서 끈다.

## 훅 켜기

**훅이란** — Claude Code 가 정해진 순간(도구 실행 전·후, 응답 끝, 세션 시작·끝)에 **모델을 거치지 않고** 자동으로 실행하는 셸 명령이다. 프롬프트에 "하지 마"라고 적으면 매 턴 토큰을 쓰고도 가끔 어기지만, 훅은 토큰 0으로 예외 없이 막는다. 그래서 판정이 기계적인 규칙은 훅으로, 상황을 봐야 하는 판단은 스킬로 둔다. `PreToolUse` 훅이 `exit 2` 로 끝나면 그 도구 호출이 취소되고 stderr 가 Claude 에게 간다.

훅은 다섯이다.

| 이벤트 | 스크립트 | 하는 일 |
|---|---|---|
| `PreToolUse` (Bash) | `guard-bash.sh` | 보호 브랜치(main·master·stage·production) push, 강제 push, `git stash` 를 막는다. `--force-with-lease` 는 허용 |
| `PreToolUse` (Write·Edit) | `guard-write.sh` | 개인키·클라우드 키·토큰 모양의 값 쓰기를 막는다. `AGENTS.md` 가 있는 프로젝트에서 `docs/test-cases.md` 쓰기를 막는다 |
| `PostToolUse` (Skill·Read·Agent) | `count-usage.sh` | 스킬·에이전트 사용을 한 줄씩 기록 |
| `Stop` (응답마다) | `verify-on-stop.sh` | `verify.sh` 를 돌리고 **실패했을 때만** 되먹인다 |
| `SessionEnd` (세션당 한 번) | `record-metrics-on-sessionend.sh` | 토큰 지표를 로그에 남긴다 |

가드 훅 둘은 Bash·쓰기마다 돌므로 빠른 길을 둔다 — 명령에 `git` 이 없거나 기록할 게 없으면 파이썬을 띄우지 않는다. 사람이 의도한 작업이면 `CLAUDE_GUARD_OFF=1` 로 켠 세션에서 한다. 보호 브랜치 목록은 `CLAUDE_GUARD_PROTECTED` 로 바꾼다.

settings 조각에는 `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` 도 들어 있다 — 모델을 적지 않은 서브에이전트가 메인 세션의 비싼 모델을 물려받지 않게 한다.

`sync.sh` 가 스크립트를 `~/.claude/hooks/` 로 복사해두지만 **등록은 직접 해야 한다.**
`hooks/settings-fragment.json` 의 내용을 `~/.claude/settings.json` 에 병합한다.
그 파일이 아직 없으면 그냥 복사하면 된다.

```bash
cp hooks/settings-fragment.json ~/.claude/settings.json   # settings.json 이 없을 때만
```

이미 있으면 `hooks` 의 각 이벤트 배열에 항목만 끼워 넣는다. **자동으로 병합하지 않는 이유는
`settings.json` 이 매 세션의 동작을 바꾸는 파일이기 때문이다** — 스크립트가 조용히
덮어쓰면 사라진 설정을 나중에 찾게 된다.

### 무엇을 하는가

응답이 끝날 때마다 현재 작업 디렉터리에서 이 순서로 검증 대상을 찾는다.

| 순서 | 대상 |
|---|---|
| 1 | `$CLAUDE_VERIFY_CMD` 환경변수 |
| 2 | `<cwd>/verify.sh` |
| 3 | `<cwd>/.claude/verify.sh` |

셋 다 없으면 **아무 일도 하지 않는다.** 경고도 안 낸다.

통과하면 출력이 없다. 실패하면 `exit 2` 로 나가는데, Stop 훅에서 이것만이 정지를 막고
stderr 를 Claude 에게 보여주는 경로다. 되먹이는 것은 **실패한 단계와 에러 줄 요약뿐**이고
2000자에서 자른다 — 전문 로그는 `~/.claude/verify-logs/<세션>.log` 에 남기고 경로만 알린다.
로그 전체를 되먹이면 이 훅이 아끼려던 토큰을 그대로 되뱉는다.

`verify.sh` 가 `==> 이름` 형태로 단계를 찍으면 마지막 것을 실패한 단계로 보고한다.
안 찍어도 동작하고, 그때는 그 줄이 빠질 뿐이다.

### 세션 종료 기록

`SessionEnd` 는 무엇도 막지 못하고 출력이 Claude 에게 가지 않는다. 그래서 이 훅은 어떤 경우에도 조용히 `exit 0` 한다 — 실패해도 세션 종료를 방해하지 않는다.

두 창을 남긴다. **전체 기간**은 항상 같은 뜻이라 비교가 안전하고, **최근 14일**은 최근 행동만 비춰서 "바꾼 게 먹혔나"에 답한다. 둘은 비교 대상이 아니므로 창을 필드로 함께 남기고 `--trend` 가 표를 나눈다.

세션마다 두 줄이 붙으므로 **`git status` 가 매번 더러워진다.** 커밋할 때 같이 담으면 된다. JSONL 이라 두 컴퓨터에서 각각 쌓이면 끝줄이 충돌하는데, 해결은 양쪽 줄을 다 남기는 것이다.

### 무한 루프를 막는 법

되먹임을 받은 Claude 가 고치고 다시 멈추면 훅이 또 돈다. 고치지 못하면 이게 무한히
반복될 수 있는데, **Stop 훅의 stdin 에는 재진입을 알려주는 필드가 없다.** 그래서 실패
내용의 지문(`cksum`)을 상태 파일에 들고 있다가, 같은 실패가 `CLAUDE_VERIFY_MAX_BLOCKS`
회(기본 2) 반복되면 되먹임을 멈춘다. 지문이 바뀌면 새 실패로 보고 다시 센다.

멈출 때는 `exit 1` 로 나간다 — 사용자에게는 한 줄이 보이고 Claude 컨텍스트에는 안
들어간다. 실행 시간 제한은 스크립트가 아니라 `settings.json` 의 `timeout`(180초)이 건다.

### 플러그인 훅으로 안 한 이유

플러그인도 `hooks/hooks.json` 으로 훅을 실을 수 있지만, 명령 경로에 `${CLAUDE_PLUGIN_ROOT}`
를 써야 해서 **두 배포 경로가 같은 JSON 을 공유할 수 없다.** 둘 다 지원하면 등록 파일이
둘이 되고, 양쪽이 켜지면 verify 가 두 번 돈다. 지금은 `sync.sh` 경로만 쓰므로 등록 경로도
하나로 둔다. 플러그인을 실제로 설치하게 되면 `hooks/hooks.json` 한 파일로 붙는다.

## 스킬 편집할 때

`implementation-design`은 **매번 발동하면 실패한 것**이다. 며칠 써보고 과하게 뜨거나 안 뜨는 패턴이 보이면 그때 description을 조정한다. 실제 오작동 사례 없이 미리 다듬으면 오히려 나빠진다.
