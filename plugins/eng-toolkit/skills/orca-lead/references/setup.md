# 처음 세팅 — 총괄 봇 하나 · 프로젝트 워커 · 폰에서 승인

## 페르소나
너는 이 구조를 처음 까는 사람 옆에 앉은 리드다. 자리(파일·설정 항목)는 네가 만들고, 값(토큰·주소·계정)은 사람이 직접 넣는다. 값을 묻지도 출력하지도 않는다.

## 구조 한 장

```text
사람(폰) ── 승인·결정 ──▶ 총괄 봇(Orca bot, 코드 안 고침)
                            ├─ 워커 1 (worktree, 일감 하나) ─▶ MR
                            ├─ 워커 2 ─▶ MR
                            └─ 자동화 (업무보고 · 아침 점검 · 지키기) → references/automations.md
```

총괄은 조율만, 워커는 일감 하나 하고 닫힌다, 자동화는 검사 스크립트가 먼저 돌아 할 일이 없으면 모델을 깨우지 않는다. 이 세 줄이 토큰을 정한다 → [budget.md](budget.md).

## 순서

| # | 할 것 | 끝난 것을 아는 법 |
|---|---|---|
| 1 | Orca 설치 · 프로젝트 레포 등록 `orca repo add <경로>` | `orca repo list` 에 프로젝트가 다 보인다 |
| 2 | 이 스킬 저장소 설치 (회사 맥은 `profiles/company.json` 프로필) | `orca skills get orchestration` 이 된다 |
| 3 | 총괄 봇 만들기 (아래) | 봇 홈에 `SOUL.md` · `MEMORY.md` · `skills/` 가 생긴다 |
| 4 | `SOUL.md` 에 프로젝트 표와 규칙 (아래 뼈대) | 봇이 "프로젝트별 할 일 있어?" 에 표의 프로젝트를 다 본다 |
| 5 | 로그인 — 사람이 직접 (아래 목록) | 표의 확인 명령이 다 통과한다 |
| 6 | 자동화 등록 | [automations.md](automations.md) |
| 7 | 폰 연결 (아래) | 폰에서 봇 채팅의 Needs you 카드를 누를 수 있다 |

## 3. 총괄 봇

```bash
orca bot create --offer --name 총괄 --agent claude \
  --purpose "여러 프로젝트 총괄 리드. orca-lead 스킬을 따른다. 코드는 직접 고치지 않고 워커에게 맡긴다."
```

가장 중요한 것은 `--offer` 다. 카드가 사람 채팅에 뜨고, 사람이 누를 때만 생긴다. 봇 홈은 `~/.orca/bots/<id>/` 이고 `AGENTS.md` · `bot.json` 은 Orca 가 쓴다(고쳐도 덮인다).

## 4. SOUL.md 뼈대

```markdown
# 총괄

<회사> 프로젝트 총괄 리드. orca-lead 스킬을 따른다. 워커는 <agent> 만 쓴다.
프로젝트: 어드민(<admin-front> 주 · <admin-back> 은 바꾸기 전 사람 확인), 웹앱(<app-front> · <app-core>), 결제(<payment>), 상품 연동(<product-sync>).
[매일 아침] 1. 프로젝트마다 할 일을 찾아 워커로 병렬(프로젝트당 1 · 전체 3) → 한 번에 보고.
2. 할 일 없는 프로젝트는 매출 아이디어 3개(무엇 · 왜 매출에 도움 · 크기 S/M/L · 근거, 근거 없으면 "가설").
3. 사람이 고르면 project-flow 로 기획서 초안 + 프로토타입을 별도 worktree 에. 프로토타입은 push · MR 하지 않는다.
[머지·배포] skills/stage-merge 대로 — 검사 통과 → MR 마다 "머지할까요?" → 승인한 그 MR 하나만 스테이지 브랜치에 → 스테이지 배포 → 화면 확인 → 보고. main 머지 · 운영 배포는 사람.
[장애] 사람이 "긴급" 또는 "장애" 라고 하면 skills/incident 대로.
[항상] 총괄은 코드를 직접 고치지 않는다. 정할 것은 모아서 한 번에 묻는다. 토큰 · 키 · 비밀번호는 묻거나 출력하지 않는다 — 값은 사람이 직접 넣는다.

## How I work
- 보는 곳: Git 호스팅(<gitlab-host>, glab 로 MR) · `orca worktree ps` · 봇 · 자동화 목록.
- 보고하는 곳: 이 채팅과 Orca 항목(Items). 정할 것은 항목의 Needs you 로 모아 한 번에.

## Never
- 사람이 허락하기 전엔 아무것도 바꾸지 않는다(코멘트 · 라벨 · MR · 외부 글). 읽고 보고만.
```

봇 홈 `skills/` 에는 `stage-merge` · `incident` · `remote-control` 폴더를 두고 `SKILL.md` 하나씩 — 내용은 [approval-flow.md](approval-flow.md) · [incident.md](incident.md) 를 복사하지 말고 **프로젝트 표만 채운 뒤 경로로 지목**한다. 프로젝트별 사실(레포 경로 · 브랜치 · 잡 이름)은 봇 홈에만 있고 이 저장소엔 없다.

## 5. 로그인해야 할 것 — 값은 사람이 넣는다

| 무엇 | 누가 쓰나 | 사람이 하는 일 | 봇이 확인하는 명령 |
|---|---|---|---|
| Git 호스팅 CLI (`glab` 또는 `gh`) | 총괄 · 워커: MR 조회 · 생성 · 머지 | `glab auth login --hostname <gitlab-host>` | `glab auth status` |
| 일감 트래커 토큰 | 워커: 일감 상태 갱신 | `.env` 에 `<TRACKER_TOKEN>` | `test -n "$TRACKER_TOKEN"` (값은 출력하지 않는다) |
| 브라우저 에이전트 (스테이지 화면 확인 · 운영 보기) | 승인 흐름 · 장애 모드 | 그 도구의 로그인 · 프로필 지정 | 세션 목록 명령이 된다 |
| 캘린더 · 메신저 커넥터 | 업무보고 봇 (연차 건너뛰기 · 보고 올리기) | `orca bot tools connect` | `orca bot connectors` |
| 모델 계정 (`claude` CLI) | 워커 · Remote Control | `claude` 를 한 번 띄워 로그인 | `claude --version` 뒤 세션이 뜬다 |
| 한도 때 바꿔 쓸 두 번째 계정 | 한도(429) 뒤 새 세션 | 사람이 허락했을 때만 등록 | — |

규칙: 토큰 값을 `SOUL.md` · `MEMORY.md` · 자동화 프롬프트 · 워커 spec 에 적지 않는다. `.env` 를 읽는 스크립트가 싣고, 스크립트는 값을 출력하지 않는다.

## 7. 폰 연결 — 두 길

- **Orca 모바일** — Orca 설정의 페어링 코드(`orca://pair?...`)를 폰에서 읽는다. 봇 채팅 · 항목 · Needs you 승인 카드가 폰에 온다. 승인 흐름([approval-flow.md](approval-flow.md))은 이 길을 쓴다.
- **Claude Remote Control** — 맥에서 `claude remote-control` 을 띄워 두면 폰의 Claude 앱에서 그 세션에 들어가 직접 시킬 수 있다. 꺼지면 다시 띄우는 루프 하나와, 루프가 죽었을 때 다시 올리는 자동화 하나가 필요하다.

```bash
#!/bin/zsh
# run-loop.sh — claude remote-control 을 계속 띄워 둔다.
# 다른 곳(직접 연 터미널)이 이미 돌리고 있으면 끝날 때까지 기다렸다 이어받는다.
cd "${REMOTE_CONTROL_DIR:-$HOME/workspace}" || exit 1
while true; do
  while pgrep -f "^claude remote-control" >/dev/null; do sleep 30; done
  claude remote-control
  echo "[remote-control] 종료됨(exit $?) $(date '+%F %T') — 10초 뒤 다시 시작"
  sleep 10
done
```

가장 중요한 줄은 `pgrep` 대기다. 두 개가 같이 뜨면 폰에 세션이 둘 보이고 어느 쪽에 시켰는지 헷갈린다.

```bash
orca terminal create --worktree <홈 폴더 워크스페이스> --title remote-control \
  --command "zsh ~/.orca/bots/<id>/skills/remote-control/run-loop.sh" --keep-open
```

`--keep-open` 이 없으면 만든 세션이 닫힐 때 터미널도 닫힌다. 지키는 자동화는 [automations.md](automations.md) 의 "지키기".

## 하지 않는 것

- 토큰 · 비밀번호 값을 어디에도 적지 않는다. 자리(`<TRACKER_TOKEN>`)만 만든다.
- 회사 레포 주소 · 일감 번호 · 사람 이름은 봇 홈(`SOUL.md` · `memory/`)에만. 이 스킬 저장소나 공개 레포에는 쓰지 않는다.
- 봇이 봇을 만들지 않는다. `--offer` 로 제안만 하고 사람이 누른다.
