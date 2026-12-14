# 오픈소스 스킬 찾기 — 만들기 전에

새로 쓰는 비용보다 찾는 비용이 훨씬 싸다. 순서대로 보고, 맞는 게 나오면 멈춘다.

## 찾는 순서

| 순서 | 어디 | 어떻게 |
|---|---|---|
| 1 | 내 저장소 `claude-skills` | 스킬 이름·description·references 를 grep. 절 하나로 넣을 수 있으면 새 스킬 대신 그 스킬에 references 파일 하나 |
| 2 | Anthropic 공식 스킬 (`anthropics/skills`) | 파일 형식(docx·pdf·xlsx·pptx)·디자인·MCP 빌더 같은 범용 작업은 대부분 여기 있다 |
| 3 | 공개 레포·모음 | `gh search repos "claude skill <주제>" --sort stars`, `gh search code "name: <키워드>" --filename SKILL.md` |
| 4 | 다른 에이전트용 스킬 (Codex 등) | 원칙·스크립트만 가져오고 실행 경로·도구 이름은 Claude Code 기준으로 다시 쓴다 |

## 판정표

| 판정 | 조건 | 할 일 |
|---|---|---|
| 채택 | 목적이 그대로 맞고 라이선스 OK | 그대로 가져와 description 만 이 저장소 규약(350자, 상황 문장)에 맞춤 |
| 변형 | 절차는 맞는데 환경·말투·규약이 다름 | 페르소나·게이트·코드 예시를 규약대로 다시 쓰고 원문 고지 |
| 새로 | 맞는 게 없거나 라이선스 불명 | 직접 쓴다. 참고만 한 곳은 attribution 에 "참고"로 남긴다 |

## 가져오기 전 점검 (남의 코드는 읽고 나서)

```bash
D=/tmp/skill-review/<이름>; mkdir -p $D && cd $D && gh repo clone <owner/repo> . -- --depth 1
rg -n "curl|wget|requests\.|fetch\(|rm -rf|unlink|\.ssh|token|secret|eval\(" .   # 네트워크·삭제·자격 증명
rg -n "license" -i LICENSE* README* | head
```

가장 중요한 줄은 첫 `rg` — 스크립트가 밖으로 무엇을 보내거나 지우는지 실행 전에 안다. 받은 폴더에서는 아무것도 실행하지 않고(`python -I`), 필요한 파일만 내 스킬 폴더로 옮긴다.

## 기준

- 최근 1년 안에 갱신됐는가, 스타·이슈가 살아 있는가
- description 이 상황 문장인가("~할 때 쓴다"), 강조어 나열인가 — 후자면 다시 쓴다
- 본문이 9,000자를 넘으면 references 로 쪼갠다
