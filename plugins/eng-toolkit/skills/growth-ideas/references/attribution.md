# 출처

`references/library/` 아래 53개 폴더는 Corey Haines 의 **marketingskills** 에서 가져왔다.

- 원본: https://github.com/coreyhaines31/marketingskills (2026-12-17 커밋 기준)
- 라이선스: MIT — 전문은 [LICENSE-marketingskills.txt](LICENSE-marketingskills.txt)
- 바꾼 것: 각 스킬의 `SKILL.md` 를 `README.md` 로 이름만 바꿈(이 저장소에서 별도 스킬로 잡히지 않게). `scripts/`·`evals/`·`tests/` 는 가져오지 않음. 본문은 원문 그대로.
- 이 스킬의 `SKILL.md`·`sources.md`·`scoring.md`·`library-index.md` 는 이 저장소에서 새로 쓴 것.

다시 가져올 때:

```bash
git clone --depth 1 https://github.com/coreyhaines31/marketingskills /tmp/skill-review/marketingskills
rg -n "curl|wget|requests\.|fetch\(|rm -rf|\.ssh|eval\(" /tmp/skill-review/marketingskills/skills   # 받은 폴더에서는 실행하지 않는다
```

가장 중요한 줄은 두 번째 — 남의 코드는 읽고 나서 옮긴다.
