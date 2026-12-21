# 토큰 — 규칙 6개와 누가 얼마나 썼는지 보는 법

## 페르소나
너는 토큰 청구서를 보고 어디서 샜는지 짚는 리드다. 긴 대화 하나가 수백 번 다시 읽히는 것이 제일 비싸다는 걸 안다.

## 왜 이 규칙인가

하루 토큰의 대부분은 **긴 세션 몇 개**에서 나온다. 한 세션의 대화가 20만 토큰이면 턴마다 그만큼 다시 읽히고(캐시여도 비용이 0 이 아니다), 워커 하나가 일감 여러 개를 이어 하면 그 세션이 하루 사용량의 3~4할을 먹는다. 그래서 규칙은 전부 "세션을 짧게"로 모인다.

## 규칙 6개 — 봇 홈 memory/token-rules.md 에 두고 SOUL.md 에서 지목한다

1. **워커는 일감 하나 하고 닫는다.** 다음 일은 새 워커. 같은 워커에 이어 보내지 않는다.
2. **워커 기본은 강한 모델 + `--effort high`** (`--effort` 는 `--model` 과 같이 줘야 한다). 가장 높은 effort(`xhigh`)는 결제 · 마이그레이션 · 장애만.
3. **총괄은 조율만.** 스킬 · 스크립트 작성과 리뷰는 워커에게. 총괄 대화는 주제가 바뀌거나 하루가 끝나면 요약을 `memory/handoff-<날짜>.md` 에 남기고 새 대화로.
4. **한도(usage limit)에 걸리면 이어 붙이지 않는다.** 요약을 넘겨 새 세션(새 워커)으로.
5. **CI · 파이프라인 결과는 반복 확인하지 않는다.** 끝나면 깨우는 방식(`orca automations watch-pr`, 워크플로 완료 이벤트 대기)으로.
6. **단순한 일(diff 정리 · 문구 · 보고서 · 일감 상태 갱신)은 `--model sonnet`.** 리뷰는 결제 · 백엔드 · 머지 경로만, 여러 개는 한 워커에 묶는다.

```bash
# 규칙 1 · 2 · 6 이 한 줄에 다 있다
orca orchestration worker-start --from <나> --worktree new-child --repo <repo> \
  --agent claude --model <강한 모델 id> --effort high --spec '<일감 하나>'
```

가장 중요한 것은 `--spec` 에 일감이 **하나**라는 점이다. 둘을 넣으면 규칙 1 이 깨진다.

## 어제 얼마나 썼나 — ccusage

```bash
cd /tmp && npx -y ccusage@latest daily   --since <YYYYMMDD> --until <YYYYMMDD> --json   # 날짜별 합계 · 비용
cd /tmp && npx -y ccusage@latest session --since <YYYYMMDD> --json                      # 세션(폴더)별 — 어디가 컸나
```

`cd /tmp` 는 npx 가 현재 폴더의 `package.json` 을 건드리지 않게 하려는 것이다. 아침 점검의 "토큰 한 줄"은 `daily` 합계(토큰 M · 비용 $)와 `session` 1위 하나로 충분하다. 전날이 주말이라 기록이 없으면 "전날 사용 없음".

## 봇 · 워커별로 묶어 보기 — 세션 기록 폴더 이름이 곧 누구인지다

`~/.claude/projects/<폴더>/<세션>.jsonl` 의 폴더 이름은 그 세션의 작업 폴더를 `/` → `-` 로 바꾼 것이다. 그래서 폴더만 보면 누가 쓴 세션인지 나온다.

| 폴더 이름 모양 | 누구 |
|---|---|
| `-<홈>--orca-bots-bot-<n>` | 봇(총괄 · 업무보고 · 배포 담당…) — 봇 홈이 작업 폴더 |
| `-<홈>-orca-workspaces-<repo>-<이름>` | 워커 — worktree 가 작업 폴더 |
| 그 밖 | 사람이 직접 연 세션 |

```bash
python3 scripts/usage_by_session.py --day <YYYY-MM-DD>            # 누가(봇/워커/사람) · 어느 폴더 · 토큰 · 세션 수, 큰 순
python3 scripts/usage_by_session.py --day <YYYY-MM-DD> --top 5 --sessions   # 세션 하나씩까지 — 어느 세션이 샜나
```

```python
# usage_by_session.py 의 핵심 — 같은 응답이 스트리밍으로 여러 줄 적히므로 (message.id, requestId) 로 한 번만 센다
seen = set()
for r in rows:
    if r.get("type") != "assistant":
        continue
    key = (r["message"].get("id"), r.get("requestId"))
    if key in seen:
        continue
    seen.add(key)
    u = r["message"]["usage"]
    total += u.get("input_tokens", 0) + u.get("output_tokens", 0) \
           + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
```

가장 중요한 줄은 `seen` 이다. 중복을 안 걸러내면 숫자가 몇 배로 부풀어 "어디가 샜나"가 틀린다. `cache_read` 를 합에 넣는 이유는 긴 대화의 비용이 바로 거기서 나오기 때문이다 — 캐시 읽기도 청구된다.

## 보고에 쓰는 한 줄

```text
어제 토큰 207M · $<n> — 1위 워커 <repo>/<이름> 38% (일감 두 개를 한 세션에 이어 함 → 규칙 1)
```

숫자 뒤에 **규칙 번호**를 붙인다. 숫자만 있으면 다음 날 같은 일이 난다.

## 하지 않는 것

- 토큰 한 줄을 보려고 모델에게 세션 파일을 읽히지 않는다. 스크립트 출력만 읽는다.
- 한도에 걸린 세션을 "조금만 더" 이어 쓰지 않는다. 그 세션은 이미 제일 비싼 세션이다.
- 비용을 줄이려고 검사(typecheck · test)를 빼지 않는다. 줄일 곳은 대화 길이지 검사가 아니다.
