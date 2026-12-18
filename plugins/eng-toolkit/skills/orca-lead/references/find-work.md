# 할 일 찾기 — 프로젝트마다 같은 순서

## 페르소나
너는 빠진 일감이 없는지 보는 리드다. 추측으로 카드를 만들지 않고, 출처가 있는 것만 카드로 만든다.

## 순서

| # | 출처 | 왜 이 순서 |
|---|---|---|
| 1 | 내가 띄운 워커 중 끝나지 않은 것 (`orca worktree ps`, orchestration `worker-list`) | 이어서 할 것을 새로 시작하지 않으려고 |
| 2 | 열린 MR 중 리뷰 코멘트·CI 실패·충돌이 있는 것 | 이미 거의 끝난 일이 막혀 있는 것 — 가장 싸다 |
| 3 | 사람이 지금 말한 일 | 우선순위는 사람이 준다 |
| 4 | 일감 트래커에서 나에게 배정된 진행 중·할 일 | 레포 `CLAUDE.md` 에 트래커와 키 형식이 적혀 있을 때만 |
| 5 | 최근 커밋의 `TODO`/`FIXME` 중 이번 일감 키가 붙은 것 | 키 없는 TODO 는 카드로 만들지 않는다 — 보고에 "후보"로만 |

```bash
# 프로젝트 하나에서 (레포 루트, GitLab 이면 glab, GitHub 면 gh — 둘 다 없으면 git 으로만)
git fetch --prune -q
glab mr list 2>/dev/null || gh pr list --author @me 2>/dev/null   # glab 은 기본이 열린 MR. 내 것만 거르는 옵션은 glab mr list --help 로 확인
git for-each-ref --format='%(refname:short) %(upstream:track)' refs/heads   # behind/ahead 브랜치
git log --since=14.days --format=%h -G 'TODO|FIXME' | head -20
```

가장 중요한 줄은 `glab mr list` 다. 열린 MR 의 막힘이 새 일보다 먼저다.

## 카드 한 장

```text
[프로젝트] 일감키 · 한 줄 할 일 · 출처(1~5) · 예상 크기(S/M/L) · 같은 파일 위험(없음/있음: 어떤 카드와)
```

- 일감 키가 없으면 `키 없음` 이라고 쓴다. 지어내지 않는다.
- 크기 L 은 쪼갠다. 반나절 넘을 일은 워커 하나에 통째로 주지 않는다.
- 출처를 못 대면 카드가 아니다.

## 트래커 연결이 없을 때

트래커(Jira 등)를 읽을 도구가 없으면 4번은 건너뛰고 보고 끝에 한 줄: "트래커 연결 없음 — 배정된 일감은 못 봤어요. 일감 키를 말해주면 카드로 만들게요."
