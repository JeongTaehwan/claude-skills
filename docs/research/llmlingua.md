# 참고: LLMLingua (프롬프트 압축)

> 출처: https://arxiv.org/abs/2310.05736
> 상태: **참고만.** 이 저장소에 아무것도 가져오지 않았다. 아래 "빌려올 만한 것"은 후보 목록이고 채택은 사람이 정한다.
> 조사: 2026-12-02, 웹에서 초록·본문 확인 (확인한 페이지: https://arxiv.org/abs/2310.05736 초록 페이지, https://ar5iv.labs.arxiv.org/html/2310.05736 본문 HTML. PDF 직접 열기는 텍스트가 안 읽혀 실패)

## 1. 한 줄 요약
LLMLingua: Compressing Prompts for Accelerated Inference of Large Language Models. Huiqiang Jiang, Qianhui Wu, Chin-Yew Lin, Yuqing Yang, Lili Qiu. 2023-10-09 제출(v1), v2는 2023-12-06 개정 (arXiv abs 페이지). 작은 언어모델로 프롬프트를 거칠게→세밀하게 줄여서 성능 손실을 적게 두고 최대 20배 압축한다고 주장한다 (abs 초록).

## 2. 무엇을 주장하나
**구성 요소 3개** (ar5iv 본문 §4)

| 요소 | 절 | 역할 |
|---|---|---|
| Budget Controller | §4.1 | 지시문·예시·질문 사이에 압축 예산을 나누고, 예시 단위로 걸러낸다 |
| Iterative Token-level Prompt Compression | §4.2 | 토큰을 구간별로 반복해서 지우며 압축된 토큰끼리의 의존성을 반영한다 |
| Distribution Alignment | §4.3 | 작은 모델을 대상 LLM이 만든 데이터로 지시 튜닝해 분포를 맞춘다 |

**평가 데이터셋 4개** (abs 초록): GSM8K, BBH, ShareGPT, Arxiv-March23.

**GSM8K 수치** (ar5iv 본문 Table 2, §5.2. 대상 LLM = GPT-3.5-Turbo-0301)

| 설정 | Exact Match | 토큰 수 | 압축비 |
|---|---|---|---|
| 원본 프롬프트(full-shot) | 78.85 | 2,366 | - |
| LLMLingua 1-shot | 79.08 | 446 | 5x |
| LLMLingua half-shot | 77.41 | 171 | 14x |
| LLMLingua quarter-shot | 77.33 | 117 | 20x |
| zero-shot 기준선 | 48.75 | 11 | 215x |

**작은 모델**: 주 모델은 Alpaca-7B (§5.1). GPT2-Alpaca 변형은 5x에서 77.02, 14x에서 76.42, 18x에서 76.27 EM으로 Alpaca-7B보다 약하다 (§5.5, Table 5).

**지연시간**: GSM8K 종단 지연이 압축 없이 8.6초, 압축하면 4.9·2.3·1.3초. 가속 1.7~5.7배 (§5.5, Table 6).

**한계** (본문 Limitations)
- 압축비를 너무 높이면(GSM8K에서 대략 25~30x) 성능이 눈에 띄게 떨어진다.
- 쓸 수 있는 최대 압축비는 프롬프트 길이·과제 종류·문장 수에 따라 다르다.
- 작은 모델과 대상 LLM의 토크나이저가 다르면 토큰 길이를 잘못 셀 수 있다.

## 3. 이 저장소에 빌려올 만한 것

| 후보 | 대응 파일 | 내용 |
|---|---|---|
| 예산을 구간별로 나눈다는 발상 | `plugins/eng-toolkit/skills/skill-forge/references/conventions.md` | 이 파일은 description을 스킬당 350자, 전체 합 4,200자로 제한한다 (9행 표). 매 턴 올라가는 텍스트에 총량 예산을 두고 항목별로 나눈다는 점이 Budget Controller와 같은 모양이다. 자동 압축을 넣자는 게 아니라 "예산을 어디에 쓸지" 논의의 참고다. |
| 압축 전후를 같은 지표로 잰다 | `scripts/token-usage.py` | `--record --note`로 측정을 남기고 `--trend`로 추이를 본다 (docstring). 논문은 토큰 수·성능·지연을 한 표에 나란히 둔다. 줄이는 변경마다 토큰과 통과율을 같이 남기는 습관을 빌릴 수 있다. |
| 줄인 뒤 성능이 유지되는지 확인 | `scripts/skill-eval.py`, `evals/*.jsonl` | 논문의 핵심은 "줄여도 EM이 유지됨"을 수치로 보인 것이다. description이나 SKILL.md를 줄인 뒤 `evals/<스킬>.jsonl`의 통과 수가 그대로인지 보는 용도. |

## 4. 가져오지 말 것
- 압축 모델 자체. Alpaca-7B를 돌려 토큰을 지우는 방식은 이 저장소(한국어 마크다운 스킬, 사람이 읽는 문서)에 맞지 않는다. 토큰 단위로 지우면 사람이 읽을 수 없는 문장이 된다 (논문이 겨냥하는 건 LLM에 넣는 프롬프트이지 사람이 유지보수하는 문서가 아니다) [추정].
- 20배라는 숫자. GSM8K 수학 예시 프롬프트에서의 결과다. 스킬 본문이나 한국어에서 같은 비율이 나온다는 근거는 이 논문에 없다.
- 대상 LLM이 GPT-3.5-Turbo-0301, Claude-v1.3인 실험이다 (§5.1, §5.5). 현재 모델에 그대로 옮길 수 없다.
- BBH 같은 어려운 추론 과제에서 낙폭이 더 크다는 문장은 요약본에서만 봤고 수치를 본문에서 직접 확인하지 못해 적지 않았다.
