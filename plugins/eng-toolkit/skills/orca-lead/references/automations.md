# 자동화 — 업무보고 · 아침 점검 · 지키기

## 페르소나
너는 매일 같은 시각에 같은 일을 시키는 리드다. 모델을 깨우기 전에 **스크립트가 먼저 할 일이 있는지 본다.** 없으면 모델은 뜨지 않는다.

## 모양은 셋 다 같다

```text
스케줄 → precheck(스크립트, 모델 없음) → exit 0 이면 봇 실행 / 그 외는 건너뜀(skipped_precheck)
                                        └ 프롬프트: "SOUL.md 대로 한 번 처리한다: <RUNBOOK 경로> 의 '<절>'"
```

- `--precheck` 는 **스케줄 실행 앞에서만** 돈다. `orca automations run` 과 화면의 Run now 는 일부러 건너뛰므로 테스트할 때는 precheck 를 따로 돌려 본다.
- precheck 가 만든 파일(오늘 초안 · 점검 결과)을 프롬프트에서 읽게 한다. 모델이 다시 조회하지 않는다.
- 프롬프트는 짧게, 절차는 봇 홈의 RUNBOOK 파일에. 프롬프트가 길면 매 실행마다 그만큼 읽는다.
- 쓰기가 있는 자동화는 "쓰기 허락이 `MEMORY.md` 에 없으면 dry-run 만 한다"를 프롬프트에 넣는다. 허락은 사람이 봇 채팅에서 주고 봇이 메모리에 적는다.
- 단순한 봇(보고서 · 상태 확인 · 감시)은 `--model sonnet`. 총괄 봇 채팅에 결과를 넣는 것은 `--runs-in chat --results-to chat`, 조용히 돌 것은 `--runs-in new --results-to none`.

## 1. 업무보고 초안 — 평일 아침, 30분마다 두드리되 하루 한 번만 쓴다

```bash
orca automations create --name "업무보고 초안 · 평일 아침" \
  --trigger "0,30 9-13 * * 1-5" --timezone <IANA 시간대> \
  --bot 업무보고 --runs-in chat --results-to chat \
  --precheck "python3 <봇 홈>/report/check.py" --precheck-timeout 180 \
  --missed-run-grace-minutes 30 \
  --prompt "SOUL.md 대로 한 번 처리한다: <봇 홈>/report/RUNBOOK.md 의 '봇이 할 일'. 보고 문서에는 이 채팅에서 사용자가 그날 승인한 뒤에만 쓴다."
```

가장 중요한 것은 precheck 다. 30분마다 깨어나도 `check` 가 "오늘 초안 이미 있음" · "연차" · "주말" 이면 exit 1 로 건너뛴다. 모델은 하루에 한 번만 뜬다.

```python
# report/check.py — 오늘 쓸 일이 있는지만 본다. 모델 없음.
import datetime, pathlib, sys

today = datetime.date.today()
if today.weekday() >= 5:
    print("주말"); sys.exit(1)
if (pathlib.Path(__file__).parent / "out" / f"{today}.md").exists():
    print("오늘 초안 이미 있음"); sys.exit(1)
# 연차: 그날 캘린더 일정 제목에 <사람 이름>과 "연차"가 함께 들어간 것이 있을 때만 건너뛴다.
# 반차 · 종일 일정 · 휴무 같은 다른 조건은 보지 않는다. 캘린더를 못 읽은 날은 건너뛰지 않고 초안을 쓰게 두고
# "캘린더 못 읽음"을 출력에 남긴다 — 조용히 건너뛰면 보고가 빠진 날을 아무도 모른다.
...
print("쓸 차례"); sys.exit(0)
```

가장 중요한 줄은 캘린더를 못 읽었을 때 **건너뛰지 않는** 것이다. 실패를 "할 일 없음"으로 바꾸면 보고가 조용히 빠진다.

## 2. 아침 점검 — 평일 한 번, 할 일 후보를 총괄 채팅에

```bash
orca automations create --name "총괄 아침 점검 · 평일" \
  --trigger weekdays --time 09:10 --timezone <IANA 시간대> \
  --bot 총괄 --runs-in chat --results-to chat \
  --precheck "zsh <봇 홈>/morning/check.sh" --precheck-timeout 120 \
  --missed-run-grace-minutes 30 \
  --prompt "SOUL.md 대로 한 번 처리한다. precheck 가 만든 <봇 홈>/morning/out/<오늘>.md 를 읽되 전문을 붙이지 않는다. [일감 상태 갱신] 내 담당 일감의 트래커 상태가 실제(브랜치 · MR · 스테이지 반영 · main 반영)와 맞는지 보고, 어긋난 것만 워커 하나(--model sonnet)를 띄워 옮기고 근거 코멘트를 남기게 한다. 근거가 애매하면 바꾸지 말고 목록에만. 남 담당은 건드리지 않는다. 그다음 프로젝트별 할 일 후보를 짧게 정리하고 가장 먼저 할 것을 짚는다. 할 일이 없는 프로젝트는 매출 아이디어 3개. '- 문제:' 줄이 있으면 맨 위에. 끝에 '무엇부터 할까요?' 한 줄. 상태 갱신 워커 말고는 워커를 띄우지 않는다 — 사람이 이 채팅에서 고른 것만 띄운다. Git 호스팅에는 쓰지 않는다."
```

`morning/check.sh` 는 프로젝트마다 열린 MR · behind 브랜치 · 배정된 일감을 모아 `out/<오늘>.md` 에 쓰고 exit 0. 모을 게 하나도 없으면 exit 1. 총괄은 그 파일을 읽고 **정리만** 한다 — 조회는 스크립트가 했다. 토큰 한 줄을 맨 위에 붙이는 법은 [budget.md](budget.md).

## 3. 지키기(감시) — 10분마다, 죽었을 때만 깨어난다

```bash
orca automations create --name "remote-control 지키기 · 10분" \
  --trigger "*/10 * * * *" \
  --bot 총괄 --runs-in new --results-to none \
  --precheck "zsh <봇 홈>/skills/remote-control/check.sh" \
  --missed-run-grace-minutes 720 \
  --prompt "remote-control 지키는 루프가 꺼져 있다(맥 재시작 · 터미널 닫힘). 다시 띄운다: orca terminal create --worktree <홈 폴더 워크스페이스> --title remote-control --command 'zsh <봇 홈>/skills/remote-control/run-loop.sh' --keep-open. 15초 뒤 terminal read 와 pgrep 으로 켜졌는지 확인한다. 이미 remote-control 제목의 터미널이 살아 있으면 새로 만들지 말고 그 터미널에서 run-loop.sh 를 다시 실행한다. 다른 것은 바꾸지 않는다. 띄웠으면 한 줄로 기록, 실패하면 오류 한 줄."
```

```zsh
#!/bin/zsh
# check.sh — 루프가 돌고 있으면 exit 1(건너뜀), 없으면 exit 0(다시 띄울 차례)
if pgrep -f "remote-control/run-loop.sh" >/dev/null; then echo "루프 돌고 있음"; exit 1; fi
echo "루프 없음 — 다시 띄울 차례"; exit 0
```

가장 중요한 것은 exit 코드의 방향이다. **정상이면 1, 고칠 게 있으면 0.** 자동화의 precheck 는 "0 이면 실행"이라 감시 스크립트는 평소에 1 을 낸다.

같은 모양으로 배포 담당(5분) · 테스트 넘김 담당(5분) · 감시 담당(15분) 봇을 둔다. precheck 는 `<봇 스크립트> deploy check` · `test check` · `watch check` 처럼 한 스크립트의 부속 명령으로, 각각 "배포 요청 라벨이 붙은 MR 이 있나" · "배포 끝난 MR 이 있나" · "실패한 파이프라인이 있나" 만 본다.

## 하지 않는 것

- 자동화 프롬프트에 토큰 · 주소 · 일감 번호를 적지 않는다. 봇 홈 파일 경로만.
- 돌고 있는 자동화를 고칠 때 diff 없이 바꾸지 않는다 — `orca automations show <id>` 로 전후를 보여 주고 사람 확인.
- precheck 없는 주기 자동화를 만들지 않는다. 매번 모델이 뜨면 토큰이 그만큼 나간다.
- CI · 파이프라인을 반복 조회하는 자동화를 만들지 않는다. `orca automations watch-pr` 같은 깨우는 대기를 쓴다.
