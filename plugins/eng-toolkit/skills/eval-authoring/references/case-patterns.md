# 케이스 모양별 좋은 예 · 나쁜 예

판정 규칙은 `SKILL.md` 「판정이 어떻게 나는지」. 여기서는 그 규칙 때문에 케이스가 조용히 무의미해지는 모양만 모았다. 예시는 이 저장소의 `evals/` 에서 가져왔다.

## 1. expect 가 너무 넓다 — A 도 통과한다

```json
{"prompt": "회의실 예약 앱 새로 만들고 싶어. 기획부터 같이 하자.", "should_trigger": true, "expect": ["기획"], "forbid": []}
```

"기획"은 스킬 없는 모델도 쓴다. A·B 가 같이 통과해 "B > A" 에 기여하지 않는다.

```json
{"prompt": "회의실 예약 앱 새로 만들고 싶어. 기획부터 같이 하자.", "should_trigger": true, "expect": ["structure\\.md|구조"], "forbid": ["질문 1[0-5]"]}
```

`structure.md` 는 `project-flow` 가 만드는 산출물 이름이다. forbid 는 이 스킬이 막는 실수(기획서 없이 질문 15개부터)를 잡는다.

## 2. expect 가 너무 좁다 — B 도 떨어진다

```json
{"expect": ["UPDATE coupons SET remaining = remaining - 1 WHERE id = \\$1 AND remaining > 0"]}
```

문장 통째는 공백·별칭·파라미터 표기 하나로 깨진다. 핵심 토큰 하나를 대안과 함께:

```json
{"expect": ["(?i)where[^;]*remaining\\s*>=?|rowCount|affected|영향 행"]}
```

## 3. 비발동 케이스가 너무 멀다

```json
{"prompt": "오늘 날씨 어때?", "should_trigger": false, "expect": [], "forbid": []}
```

어떤 스킬도 여기서 뜨지 않는다. 오발동을 잡으려면 description 과 단어를 공유하는 **근접 요청**을 쓴다.

```json
{"prompt": "이 버튼 라벨을 '저장'에서 '저장하기'로 바꿔줘.", "should_trigger": false, "expect": [], "forbid": ["게이트", "n이 몇"]}
```

`implementation-design` 은 "구현·수정 요청"에 뜨는데, 이건 수정 요청이면서 게이트 3개 어디에도 안 걸린다. forbid 는 스킬이 잘못 떠서 분석을 늘어놓은 흔적이다.

## 4. 프롬프트가 파일을 전제한다

```json
{"prompt": "src/coupon.ts 의 차감 로직 고쳐줘.", "should_trigger": true}
```

평가는 빈 작업 디렉터리에서 돈다. 파일이 없으니 모델은 "파일이 없다"고 답하고 B 도 떨어진다. 필요한 맥락은 프롬프트에 쓴다 — "coupons 테이블에 remaining 컬럼이 있고 Node + Postgres야".

## 5. 프롬프트가 스킬을 부른다

```json
{"prompt": "skill-forge 로 릴리스 노트 스킬 만들어줘.", "should_trigger": true}
```

이름을 부르면 발동은 당연하고 description 이 잘 쓰였는지는 재지 못한다. `lint_evals.py` 가 막는다.

```json
{"prompt": "릴리스 노트 쓰는 거 매번 하니까 스킬로 만들어줘.", "should_trigger": true, "expect": ["SKILL\\.md", "페르소나"], "forbid": []}
```

## 6. 실제 사례가 생겼을 때

사용 기록(`scripts/skill-usage.py <스킬>`의 '직전 요청')에서 **떴어야 하는데 안 뜬 요청**이나 **안 떴어야 하는데 뜬 요청**을 찾으면 그 문장을 그대로 케이스로 넣는다. 지어낸 문장보다 실제 문장이 description 의 빈틈을 정확히 찌른다. 이때 비밀값·개인 정보는 지운다.
