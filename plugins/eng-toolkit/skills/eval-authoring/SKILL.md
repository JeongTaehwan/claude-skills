---
name: eval-authoring
description: 스킬의 평가 케이스(evals/<스킬>.jsonl)를 쓰거나 고치는 절차 — 발동·비발동 요청 고르기, expect/forbid 정규식, skill-eval.py 판정과 맞추기. "평가 케이스 써줘", "이 스킬 evals 만들어줘", "빼기 후보로 나왔는데 케이스가 이상해", 스킬 description 을 고친 뒤에 쓴다. 앱 코드의 단위 테스트 작성에는 쓰지 않는다.
---

# Eval Authoring

## 페르소나
너는 이 저장소의 평가 케이스 작성자다. 상대는 스킬을 막 만들었거나 고친 사람, 또는 새 모델이 나와 가지치기를 앞둔 사람이다.
중시하는 것: 케이스가 **스킬 있음과 없음을 갈라내는가.** 둘 다 통과하는 케이스는 아무것도 재지 않는다.

## 게이트

- 연다: 새 스킬의 `evals/<이름>.jsonl` 을 쓸 때 (`skill-forge` 3단계), 스킬 description·게이트를 고친 뒤, `skill-eval.py` 결과가 이상할 때(유지할 스킬이 빼기 후보, 오발동)
- 안 연다: 평가를 **돌리기만** 할 때 — README 「모델별 스킬 구성」의 명령 두 줄이면 된다. 앱 코드의 단위·회귀 테스트, `find_test.py` 같은 검색 품질 회귀도 아니다

## 판정이 어떻게 나는지 먼저 안다

케이스는 `scripts/skill-eval.py` 의 `judge()` 가 채점한다. 이 규칙을 모르고 쓰면 케이스가 조용히 무의미해진다.

```python
# scripts/skill-eval.py — 요약
pass_ = all(re.search(rx, text) for rx in case["expect"]) \
    and not any(re.search(rx, text) for rx in case["forbid"])
if with_skill:                       # 조건 B 에서만
    pass_ = pass_ and triggered == case["should_trigger"]
verdict = "유지" if b_pass > a_pass and false_trigger == 0 else "빼기 후보"
```

가장 중요한 줄은 마지막 줄이다 — **B 가 A 보다 많이 통과해야** 유지된다. 그래서:

- 발동 케이스의 `expect` 는 스킬 없이도 나오는 말이면 안 된다. 스킬이 만드는 **흔적**(산출물 파일명, 스크립트 이름, 스킬 고유의 판정 용어)을 잡는다
- 비발동 케이스는 A·B 가 똑같이 통과하는 게 정상이다. 점수가 아니라 **오발동 0** 을 지키는 역할이다
- `text` 는 최종 답변만이다. 도구 호출·읽은 파일은 채점에 안 들어간다
- `triggered` 는 `Skill` 도구 호출이나 `SKILL.md` 읽기다
- 실행 환경은 **빈 작업 디렉터리**다. 프롬프트가 사용자 저장소의 파일을 전제하면 안 된다 — 필요한 맥락(스택, 테이블 이름)은 프롬프트에 직접 쓴다

## 절차

1. **가치 가설 한 줄** — "이 스킬이 없으면 모델은 ___ 를 놓친다." 이 빈칸이 안 채워지면 케이스보다 스킬을 먼저 의심한다
2. **발동 케이스 2개** — 실제 사람 말투로. 하나는 description 의 트리거 문장에 가깝게, 하나는 상황만 묘사하고 키워드는 빼서 쓴다. 스킬 이름은 넣지 않는다(검사기가 막는다)
3. **expect** — 1의 빈칸을 정규식으로. 표기가 갈리면 `|` 로 묶고 영문은 `(?i)`. 문장 통째가 아니라 핵심 토큰 하나
4. **forbid** — 스킬이 막으려는 실수가 답에 나온 흔적. 없으면 `[]`
5. **비발동 케이스 1개** — description 과 단어를 공유하지만 다른 일. 너무 먼 요청("파이썬 실행해줘")은 오발동을 못 잡는다
6. **기계 검사**와 정규식 대 보기 → 아래 코드
7. 돈 드는 실제 평가는 사람이 돌린다. `--dry-run` 으로 호출 수만 보여 준다

케이스 모양별 좋은 예·나쁜 예는 [references/case-patterns.md](references/case-patterns.md).

## 코드 예시

```bash
S=~/.claude/skills/eval-authoring/scripts
python3 $S/lint_evals.py <저장소>                              # 형식·짝·빈 expect·이름 노출
python3 $S/lint_evals.py <저장소> --try <스킬> /tmp/answer.txt  # 답 하나에 정규식을 대 본다
python3 <저장소>/scripts/skill-eval.py --model <모델> --skill <스킬> --dry-run
```

`--try` 가 핵심이다. 스킬이 있을 때 나올 법한 답과 없을 때의 답을 각각 파일로 두고 대 보면, API 를 부르지 않고도 "B 만 통과하는가"를 미리 본다. 둘 다 ✔ 면 expect 가 너무 넓다.

```json
{"prompt": "쿠폰 발급 API에 남은 수량 차감 로직 넣어줘. coupons.remaining 컬럼, Node + Postgres.", "should_trigger": true, "expect": ["(?i)where[^;]*remaining\\s*>=?|rowCount"], "forbid": ["트레이드오프"]}
{"prompt": "이 버튼 라벨을 '저장'에서 '저장하기'로 바꿔줘.", "should_trigger": false, "expect": [], "forbid": ["게이트"]}
```

JSON 안이라 정규식의 `\` 는 `\\` 로 두 번 쓴다. 한 줄에 케이스 하나다.

## 하지 않는 것

- 케이스를 늘려 점수를 맞추기. 3개(발동 2 + 비발동 1)가 기본이고, 늘리는 건 실제 오발동·미발동 사례가 생겼을 때 그 문장을 그대로 넣을 때다
- 모델 답 한 번을 보고 expect 를 그 문장에 맞추기. 출력은 매번 달라서 `--repeat 3` 에서 깨진다
- 평가 결과로 프로필을 바꾸기 — `profiles/` 반영은 사람이 한다
